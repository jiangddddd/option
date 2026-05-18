"""Opportunity scanning endpoints."""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app import models
from app.database import get_db
from app.services.strategy_engine import calculate_dte, detect_unusual_options

router = APIRouter(prefix="/api/opportunities", tags=["opportunities"])


def _option_dict(opt: models.OptionContract, current_price: float, iv_rank: float | None = None) -> dict:
    mid_price = round((opt.bid + opt.ask) / 2, 2)
    return {
        "id": opt.id,
        "symbol": opt.symbol,
        "expiration_date": opt.expiration_date,
        "strike": opt.strike,
        "option_type": opt.option_type,
        "bid": opt.bid,
        "ask": opt.ask,
        "mid_price": mid_price,
        "last_price": opt.last_price,
        "delta": opt.delta,
        "gamma": opt.gamma,
        "theta": opt.theta,
        "vega": opt.vega,
        "iv": opt.iv,
        "iv_rank": iv_rank or 0,
        "open_interest": opt.open_interest or 0,
        "volume": opt.volume or 0,
        "current_price": current_price,
    }


def _stored_opportunity(opp: models.OptionOpportunity) -> dict:
    return {
        "id": opp.id,
        "symbol": opp.symbol,
        "current_price": opp.current_price,
        "expiration_date": opp.expiration_date,
        "strike": opp.strike,
        "option_type": opp.option_type,
        "bid": None,
        "ask": None,
        "mid_price": opp.premium,
        "delta": opp.delta,
        "theta": None,
        "iv": None,
        "open_interest": None,
        "volume": None,
        "premium_income": opp.premium_income,
        "max_contracts": opp.max_contracts,
        "cash_required": opp.cash_required,
        "breakeven_price": opp.breakeven_price,
        "annualized_yield": opp.annualized_yield,
        "called_away_return": opp.called_away_return,
        "assignment_risk": opp.assignment_risk,
        "risk_level": opp.risk_level,
        "ai_explanation": opp.ai_explanation,
        "opportunity_type": opp.opportunity_type,
    }


@router.get("/covered-calls")
def get_covered_calls(db: Session = Depends(get_db)):
    rows = db.query(models.OptionOpportunity).filter(
        models.OptionOpportunity.user_id == 1,
        models.OptionOpportunity.opportunity_type == "covered_call",
    ).order_by(models.OptionOpportunity.annualized_yield.desc()).all()
    return [_stored_opportunity(row) for row in rows]


@router.get("/cash-secured-puts")
def get_cash_secured_puts(db: Session = Depends(get_db)):
    rows = db.query(models.OptionOpportunity).filter(
        models.OptionOpportunity.user_id == 1,
        models.OptionOpportunity.opportunity_type == "cash_secured_put",
    ).order_by(models.OptionOpportunity.annualized_yield.desc()).all()
    return [_stored_opportunity(row) for row in rows]


@router.get("/earnings")
def get_earnings(db: Session = Depends(get_db)):
    rows = db.query(models.EarningsCalendar).all()
    alerts = []
    for row in rows:
        days = calculate_dte(row.earnings_date)
        if days > 30:
            continue
        price_level = row.option_price_level or "合理"
        notes = []
        if (row.implied_move or 0) > (row.historical_earnings_move or 0) * 1.3:
            price_level = "偏贵"
            notes.append("期权定价偏贵")
        if (row.iv_rank or 0) > 70:
            notes.append("财报前 IV 偏高，注意 IV Crush")
        if days <= 7:
            notes.append("距离财报不足 7 天，高关注")
        risk_note = "；".join(notes) or row.risk_note or "财报前波动率变化值得跟踪。"
        alerts.append({
            "symbol": row.symbol,
            "company_name": row.company_name,
            "earnings_date": row.earnings_date,
            "days_to_earnings": days,
            "current_iv": row.current_iv,
            "historical_earnings_move": row.historical_earnings_move,
            "implied_move": row.implied_move,
            "iv_rank": row.iv_rank,
            "option_price_level": price_level,
            "risk_note": risk_note,
            "ai_explanation": (
                f"【财报提醒】\n{row.symbol} 即将发布财报，期权隐含波动率已明显抬升。\n\n"
                f"【隐含波动】\n当前市场定价隐含财报波动约为 {row.implied_move}%。\n\n"
                f"【历史对比】\n过去财报平均波动约为 {row.historical_earnings_move}%。\n\n"
                "【风险提示】\n财报后可能出现 IV Crush，裸买 Call 或 Put 风险较高。"
            ),
        })
    return sorted(alerts, key=lambda item: item["days_to_earnings"])


@router.get("/unusual-options")
def get_unusual_options(db: Session = Depends(get_db)):
    quotes = {q.symbol: q for q in db.query(models.StockQuote).all()}
    chain = [
        _option_dict(opt, quotes.get(opt.symbol).current_price if quotes.get(opt.symbol) else 0)
        for opt in db.query(models.OptionContract).all()
    ]
    return detect_unusual_options(chain)
