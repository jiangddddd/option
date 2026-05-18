"""Watchlist router."""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app import models, schemas

router = APIRouter(prefix="/api/watchlist", tags=["watchlist"])


@router.get("")
def get_watchlist(db: Session = Depends(get_db)):
    """Get user's watchlist."""
    items = db.query(models.Watchlist).filter(models.Watchlist.user_id == 1).all()
    results = []
    for item in items:
        quote = db.query(models.StockQuote).filter(models.StockQuote.symbol == item.symbol).first()
        earnings = db.query(models.EarningsCalendar).filter(models.EarningsCalendar.symbol == item.symbol).first()
        cc = db.query(models.OptionOpportunity).filter(
            models.OptionOpportunity.symbol == item.symbol,
            models.OptionOpportunity.opportunity_type == "covered_call",
        ).count()
        csp = db.query(models.OptionOpportunity).filter(
            models.OptionOpportunity.symbol == item.symbol,
            models.OptionOpportunity.opportunity_type == "cash_secured_put",
        ).count()
        results.append({
            "id": item.id,
            "user_id": item.user_id,
            "symbol": item.symbol,
            "created_at": item.created_at,
            "quote": quote,
            "has_covered_call": cc > 0,
            "has_cash_secured_put": csp > 0,
            "has_earnings_iv": earnings is not None,
            "has_unusual_options": (quote.option_activity_score if quote else 0) and quote.option_activity_score > 70,
            "has_expiration_alert": False,
        })
    return results


@router.post("", response_model=schemas.WatchlistOut)
def add_watchlist(item: schemas.WatchlistCreate, db: Session = Depends(get_db)):
    """Add a symbol to watchlist."""
    existing = db.query(models.Watchlist).filter(
        models.Watchlist.user_id == 1,
        models.Watchlist.symbol == item.symbol.upper()
    ).first()
    if existing:
        raise HTTPException(status_code=400, detail="Symbol already in watchlist")
    db_item = models.Watchlist(user_id=1, symbol=item.symbol.upper())
    db.add(db_item)
    db.commit()
    db.refresh(db_item)
    return db_item


@router.delete("/{symbol}")
def delete_watchlist(symbol: str, db: Session = Depends(get_db)):
    """Remove a symbol from watchlist."""
    item = db.query(models.Watchlist).filter(
        models.Watchlist.user_id == 1,
        models.Watchlist.symbol == symbol.upper()
    ).first()
    if not item:
        raise HTTPException(status_code=404, detail="Symbol not found")
    db.delete(item)
    db.commit()
    return {"message": "Deleted"}
