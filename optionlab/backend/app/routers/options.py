"""Option chain endpoints."""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app import models
from app.database import get_db

router = APIRouter(prefix="/api/options", tags=["options"])


@router.get("/chain/{symbol}")
def get_option_chain(symbol: str, db: Session = Depends(get_db)):
    quote = db.query(models.StockQuote).filter(models.StockQuote.symbol == symbol.upper()).first()
    rows = db.query(models.OptionContract).filter(
        models.OptionContract.symbol == symbol.upper()
    ).order_by(models.OptionContract.expiration_date, models.OptionContract.option_type, models.OptionContract.strike).all()
    return {
        "symbol": symbol.upper(),
        "quote": quote,
        "contracts": [
            {
                "id": row.id,
                "symbol": row.symbol,
                "expiration_date": row.expiration_date,
                "strike": row.strike,
                "option_type": row.option_type,
                "bid": row.bid,
                "ask": row.ask,
                "mid_price": round((row.bid + row.ask) / 2, 2),
                "last_price": row.last_price,
                "delta": row.delta,
                "gamma": row.gamma,
                "theta": row.theta,
                "vega": row.vega,
                "iv": row.iv,
                "open_interest": row.open_interest,
                "volume": row.volume,
            }
            for row in rows
        ],
    }
