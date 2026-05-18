"""Portfolio router."""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app import models, schemas

router = APIRouter(prefix="/api/portfolio", tags=["portfolio"])


MARGIN_DEBT = 32500.0


@router.get("")
def get_portfolio(db: Session = Depends(get_db)):
    """Get user portfolio positions."""
    positions = db.query(models.PortfolioPosition).filter(models.PortfolioPosition.user_id == 1).all()
    total_value = sum(p.shares * p.current_price for p in positions)
    total_pnl = sum(p.shares * (p.current_price - p.cost_basis) for p in positions)
    concentration_notes = []
    for p in positions:
        weight = (p.shares * p.current_price / total_value * 100) if total_value else 0
        if weight > 25:
            concentration_notes.append(f"{p.symbol} 单票仓位 {weight:.1f}%，存在集中度风险。")
    enriched = []
    for p in positions:
        opp = db.query(models.OptionOpportunity).filter(
            models.OptionOpportunity.symbol == p.symbol,
            models.OptionOpportunity.opportunity_type == "covered_call",
        ).order_by(models.OptionOpportunity.annualized_yield.desc()).first()
        row = {
            "id": p.id,
            "user_id": p.user_id,
            "symbol": p.symbol,
            "shares": p.shares,
            "cost_basis": p.cost_basis,
            "current_price": p.current_price,
            "enable_covered_call": p.enable_covered_call,
            "target_sell_price": p.target_sell_price,
            "created_at": p.created_at,
            "updated_at": p.updated_at,
            "market_value": round(p.shares * p.current_price, 2),
            "pnl": round(p.shares * (p.current_price - p.cost_basis), 2),
            "weight": round((p.shares * p.current_price / total_value * 100) if total_value else 0, 2),
            "covered_call_contracts": p.shares // 100 if p.enable_covered_call else 0,
            "covered_call_opportunity": opp,
        }
        enriched.append(row)
    return {
        "positions": enriched,
        "total_value": round(total_value, 2),
        "total_pnl": round(total_pnl, 2),
        "margin_debt": MARGIN_DEBT,
        "concentration_notes": concentration_notes,
    }


@router.post("", response_model=schemas.PortfolioOut)
def add_or_update_portfolio(item: schemas.PortfolioCreate, db: Session = Depends(get_db)):
    """Add or update a portfolio position."""
    existing = db.query(models.PortfolioPosition).filter(
        models.PortfolioPosition.user_id == 1,
        models.PortfolioPosition.symbol == item.symbol.upper()
    ).first()
    if existing:
        existing.shares = item.shares
        existing.cost_basis = item.cost_basis
        existing.current_price = item.current_price
        existing.enable_covered_call = item.enable_covered_call
        existing.target_sell_price = item.target_sell_price
        db.commit()
        db.refresh(existing)
        return existing
    db_item = models.PortfolioPosition(
        user_id=1,
        symbol=item.symbol.upper(),
        shares=item.shares,
        cost_basis=item.cost_basis,
        current_price=item.current_price,
        enable_covered_call=item.enable_covered_call,
        target_sell_price=item.target_sell_price,
    )
    db.add(db_item)
    db.commit()
    db.refresh(db_item)
    return db_item
