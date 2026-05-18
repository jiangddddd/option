"""Dashboard summary router."""
from datetime import datetime
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.database import get_db
from app import models, schemas
from app.services.strategy_engine import calculate_dte, detect_unusual_options

router = APIRouter(prefix="/api/dashboard", tags=["dashboard"])


MARGIN_DEBT = 32500.0


@router.get("/summary", response_model=schemas.DashboardSummary)
def get_dashboard_summary(db: Session = Depends(get_db)):
    """Return dashboard summary stats."""
    user_id = 1
    cc_count = db.query(models.OptionOpportunity).filter(
        models.OptionOpportunity.user_id == user_id,
        models.OptionOpportunity.opportunity_type == "covered_call"
    ).count()
    csp_count = db.query(models.OptionOpportunity).filter(
        models.OptionOpportunity.user_id == user_id,
        models.OptionOpportunity.opportunity_type == "cash_secured_put"
    ).count()
    earnings_count = sum(
        1 for item in db.query(models.EarningsCalendar).all() if calculate_dte(item.earnings_date) <= 30
    )
    chain_rows = db.query(models.OptionContract).all()
    quotes = {q.symbol: q for q in db.query(models.StockQuote).all()}
    chain = []
    for opt in chain_rows:
        quote = quotes.get(opt.symbol)
        mid_price = round((opt.bid + opt.ask) / 2, 2)
        chain.append({
            "symbol": opt.symbol,
            "expiration_date": opt.expiration_date,
            "strike": opt.strike,
            "option_type": opt.option_type,
            "mid_price": mid_price,
            "open_interest": opt.open_interest or 0,
            "volume": opt.volume or 0,
            "current_price": quote.current_price if quote else 0,
        })
    unusual_count = len(detect_unusual_options(chain))
    # Expiry reminders from option_positions
    expiry_count = 0
    positions = db.query(models.OptionPosition).filter(models.OptionPosition.user_id == user_id).all()
    for pos in positions:
        if calculate_dte(pos.expiration_date) <= 7:
            expiry_count += 1
    # Portfolio value
    portfolio = db.query(models.PortfolioPosition).filter(models.PortfolioPosition.user_id == user_id).all()
    total_value = sum(p.shares * p.current_price for p in portfolio)
    total_pnl = sum(p.shares * (p.current_price - p.cost_basis) for p in portfolio)
    watchlist_rows = db.query(models.Watchlist).filter(models.Watchlist.user_id == user_id).all()
    watchlist = []
    for item in watchlist_rows:
        quote = quotes.get(item.symbol)
        earnings = db.query(models.EarningsCalendar).filter(models.EarningsCalendar.symbol == item.symbol).first()
        if quote:
            watchlist.append({
                "symbol": item.symbol,
                "current_price": quote.current_price,
                "change_percent": quote.change_percent,
                "iv_rank": quote.iv_rank,
                "earnings_date": earnings.earnings_date.isoformat() if earnings else None,
                "option_activity": quote.option_activity_score,
                "risk_level": quote.risk_level,
            })
    featured = db.query(models.OptionOpportunity).filter(models.OptionOpportunity.user_id == user_id).order_by(
        models.OptionOpportunity.annualized_yield.desc()
    ).limit(6).all()
    reminders = []
    for pos in positions:
        dte = calculate_dte(pos.expiration_date)
        if dte <= 7:
            reminders.append({
                "symbol": pos.symbol,
                "reminder_type": "到期提醒",
                "message": f"{pos.symbol} {pos.option_type} 距到期还有 {dte} 天。",
                "suggestion": "可选动作：继续持有、买回止盈、滚到下个月或等待观察。",
            })
        if pos.side == "SELL" and pos.option_type == "CALL" and (pos.delta or 0) > 0.45:
            reminders.append({
                "symbol": pos.symbol,
                "reminder_type": "被行权风险",
                "message": "卖出 Call Delta 已高于 0.45，被行权概率上升。",
                "suggestion": "可选动作：降低风险、滚仓或等待观察。",
            })
        if pos.side == "SELL" and pos.option_type == "PUT" and (pos.delta or 0) < -0.45:
            reminders.append({
                "symbol": pos.symbol,
                "reminder_type": "被指派风险",
                "message": "卖出 Put Delta 已低于 -0.45，被指派概率上升。",
                "suggestion": "可选动作：降低风险、滚仓或准备现金接货。",
            })
    return schemas.DashboardSummary(
        covered_call_count=cc_count,
        cash_secured_put_count=csp_count,
        earnings_alert_count=earnings_count,
        unusual_options_count=unusual_count,
        expiry_reminder_count=expiry_count,
        total_portfolio_value=round(total_value, 2),
        total_pnl=round(total_pnl, 2),
        margin_debt=MARGIN_DEBT,
        watchlist=watchlist,
        featured_opportunities=[{
            "id": opp.id,
            "symbol": opp.symbol,
            "opportunity_type": opp.opportunity_type,
            "expiration_date": opp.expiration_date.isoformat(),
            "strike": opp.strike,
            "premium": opp.premium,
            "delta": opp.delta,
            "annualized_yield": opp.annualized_yield,
            "risk_level": opp.risk_level,
            "ai_explanation": opp.ai_explanation,
        } for opp in featured],
        risk_reminders=reminders,
    )
