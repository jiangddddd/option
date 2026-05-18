"""Strategy detail router."""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app import models
from app.services.strategy_engine import (
    calculate_covered_call_payoff,
    calculate_cash_secured_put_payoff,
)

router = APIRouter(prefix="/api/strategy", tags=["strategy"])


@router.get("/{strategy_id}")
def get_strategy_detail(strategy_id: int, db: Session = Depends(get_db)):
    opp = db.query(models.OptionOpportunity).filter(
        models.OptionOpportunity.id == strategy_id,
        models.OptionOpportunity.user_id == 1
    ).first()
    if not opp:
        raise HTTPException(status_code=404, detail="Strategy not found")
    quote = db.query(models.StockQuote).filter(models.StockQuote.symbol == opp.symbol).first()
    current_price = quote.current_price if quote else 0
    if opp.opportunity_type == "covered_call":
        contracts = opp.max_contracts or 1
        cost_basis = current_price * 0.95
        payoff = calculate_covered_call_payoff(
            current_price=current_price,
            cost_basis=cost_basis,
            strike=opp.strike,
            premium=opp.premium,
            contracts=contracts,
        )
        breakeven = round(cost_basis - opp.premium, 2)
        max_profit = round((opp.strike - cost_basis + opp.premium) * 100 * contracts, 2)
        max_risk = "持股下跌风险，理论上接近持股成本扣除权利金"
    else:
        contracts = 1
        payoff = calculate_cash_secured_put_payoff(
            strike=opp.strike,
            premium=opp.premium,
            contracts=contracts,
        )
        breakeven = round(opp.strike - opp.premium, 2)
        max_profit = round(opp.premium * 100 * contracts, 2)
        max_risk = f"若标的跌至 0，最大风险约为 ${(opp.strike - opp.premium) * 100 * contracts:,.0f}"
    return {
        "id": opp.id,
        "symbol": opp.symbol,
        "opportunity_type": opp.opportunity_type,
        "expiration_date": opp.expiration_date,
        "strike": opp.strike,
        "option_type": opp.option_type,
        "premium": opp.premium,
        "delta": opp.delta,
        "annualized_yield": opp.annualized_yield,
        "risk_level": opp.risk_level,
        "ai_explanation": opp.ai_explanation,
        "current_price": current_price,
        "payoff_data": payoff,
        "breakeven_price": breakeven,
        "max_profit": max_profit,
        "max_risk": max_risk,
    }
