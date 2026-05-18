"""Seed realistic mock data for the OptionLab MVP."""
from datetime import datetime, timedelta
import random

from app import models
from app.database import Base, SessionLocal, engine
from app.services.strategy_engine import (
    calculate_mid_price,
    scan_cash_secured_put_opportunities,
    scan_covered_call_opportunities,
)

random.seed(42)

WATCHLIST = ["IREN", "CRCL", "GLXY", "NVDA", "TSLA", "SOFI", "PLTR", "MSTR", "QQQ", "SPY"]
PORTFOLIO = {
    "IREN": (809, 7.8, 10.6),
    "CRCL": (714, 82.0, 91.4),
    "GLXY": (694, 16.5, 18.2),
    "CIFR": (200, 4.2, 5.1),
    "BMNR": (150, 11.8, 10.9),
    "ORCL": (40, 128.0, 142.5),
    "NBIS": (20, 28.0, 34.2),
    "AAOI": (60, 18.4, 21.7),
    "ARM": (30, 92.0, 118.4),
}
EXTRA_QUOTES = ["CIFR", "BMNR", "ORCL", "NBIS", "AAOI", "ARM"]
BASE_PRICES = {
    "IREN": 10.6,
    "CRCL": 91.4,
    "GLXY": 18.2,
    "NVDA": 134.8,
    "TSLA": 182.4,
    "SOFI": 9.7,
    "PLTR": 24.6,
    "MSTR": 1380.0,
    "QQQ": 452.0,
    "SPY": 515.0,
    "CIFR": 5.1,
    "BMNR": 10.9,
    "ORCL": 142.5,
    "NBIS": 34.2,
    "AAOI": 21.7,
    "ARM": 118.4,
}
HIGH_IV = {"IREN", "CRCL", "MSTR", "TSLA", "CIFR", "AAOI"}
LOW_IV = {"SPY", "QQQ"}
POPULAR = {"NVDA", "TSLA", "SPY", "QQQ", "MSTR", "PLTR", "SOFI"}


def _risk_level(iv_rank: float) -> str:
    if iv_rank >= 70:
        return "高"
    if iv_rank >= 45:
        return "中"
    return "低"


def _iv_profile(symbol: str) -> tuple[float, float]:
    if symbol in HIGH_IV:
        return random.uniform(0.68, 1.15), random.uniform(62, 91)
    if symbol in LOW_IV:
        return random.uniform(0.16, 0.28), random.uniform(18, 36)
    return random.uniform(0.38, 0.66), random.uniform(38, 68)


def _option_price(symbol: str, current: float, strike: float, dte: int, option_type: str, iv: float) -> float:
    intrinsic = max(0, current - strike) if option_type == "CALL" else max(0, strike - current)
    distance = abs(strike - current) / current
    time_value = current * iv * (dte / 365) ** 0.5 * max(0.12, 0.52 - distance)
    if symbol in HIGH_IV:
        time_value *= 1.18
    return max(0.05, round(intrinsic + time_value, 2))


def reset_tables(db):
    for table in [
        models.Alert,
        models.OptionPosition,
        models.OptionOpportunity,
        models.EarningsCalendar,
        models.OptionContract,
        models.PortfolioPosition,
        models.Watchlist,
        models.StockQuote,
        models.User,
    ]:
        db.query(table).delete()
    db.commit()


def seed():
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        reset_tables(db)
        db.add(models.User(id=1, username="demo", email="demo@optionlab.local"))

        today = datetime.utcnow()
        all_symbols = WATCHLIST + EXTRA_QUOTES
        quote_meta = {}
        for symbol in all_symbols:
            current = BASE_PRICES[symbol]
            change = round(random.uniform(-4.8, 5.4), 2)
            iv, iv_rank = _iv_profile(symbol)
            quote_meta[symbol] = {"iv": iv, "iv_rank": iv_rank}
            db.add(models.StockQuote(
                symbol=symbol,
                current_price=current,
                previous_close=round(current / (1 + change / 100), 2),
                change_percent=change,
                volume=random.randint(2_000_000, 85_000_000) if symbol in POPULAR else random.randint(350_000, 12_000_000),
                market_cap=round(current * random.randint(60_000_000, 4_500_000_000), 2),
                iv_rank=round(iv_rank, 1),
                option_activity_score=round(random.uniform(35, 96) if symbol in POPULAR or symbol in HIGH_IV else random.uniform(15, 58), 1),
                earnings_date=today + timedelta(days=random.randint(5, 34)),
                risk_level=_risk_level(iv_rank),
            ))

        for symbol in WATCHLIST:
            db.add(models.Watchlist(user_id=1, symbol=symbol))

        for symbol, (shares, cost_basis, current_price) in PORTFOLIO.items():
            db.add(models.PortfolioPosition(
                user_id=1,
                symbol=symbol,
                shares=shares,
                cost_basis=cost_basis,
                current_price=current_price,
                enable_covered_call=shares >= 100,
                target_sell_price=round(current_price * 1.18, 2) if shares >= 100 else None,
            ))

        expirations = [today + timedelta(days=28), today + timedelta(days=35), today + timedelta(days=42)]
        call_factors = [1.03, 1.05, 1.08, 1.1, 1.12, 1.15, 1.18, 1.2, 1.25, 1.3]
        put_factors = [0.97, 0.95, 0.92, 0.9, 0.88, 0.85, 0.82, 0.8, 0.75, 0.7]
        for symbol in all_symbols:
            current = BASE_PRICES[symbol]
            iv = quote_meta[symbol]["iv"]
            for exp in expirations:
                dte = max((exp.date() - today.date()).days, 1)
                for index, factor in enumerate(call_factors):
                    strike = round(current * factor, 1 if current > 30 else 2)
                    mid = _option_price(symbol, current, strike, dte, "CALL", iv)
                    spread = max(0.03, mid * 0.04)
                    oi = random.randint(150, 4800) * (4 if symbol in POPULAR else 1)
                    vol = random.randint(50, 2400) * (5 if symbol in POPULAR else 1)
                    if symbol in {"TSLA", "MSTR"} and index >= 6 and dte == 35:
                        vol = oi * random.randint(4, 7)
                        mid = max(mid, 10.5 if symbol == "MSTR" else 2.8)
                    db.add(models.OptionContract(
                        symbol=symbol,
                        expiration_date=exp,
                        strike=strike,
                        option_type="CALL",
                        bid=round(max(0.01, mid - spread), 2),
                        ask=round(mid + spread, 2),
                        last_price=mid,
                        delta=round(max(0.08, 0.42 - index * 0.035), 2),
                        gamma=round(random.uniform(0.01, 0.08), 3),
                        theta=round(-random.uniform(0.01, 0.16), 3),
                        vega=round(random.uniform(0.02, 0.28), 3),
                        iv=round(iv, 2),
                        open_interest=oi,
                        volume=vol,
                    ))
                for index, factor in enumerate(put_factors):
                    strike = round(current * factor, 1 if current > 30 else 2)
                    mid = _option_price(symbol, current, strike, dte, "PUT", iv)
                    spread = max(0.03, mid * 0.04)
                    oi = random.randint(150, 4200) * (4 if symbol in POPULAR else 1)
                    vol = random.randint(50, 2200) * (5 if symbol in POPULAR else 1)
                    if symbol in {"IREN", "CRCL"} and index >= 5 and dte == 28:
                        vol = oi * random.randint(4, 8)
                        mid = max(mid, 0.45 if symbol == "IREN" else 3.1)
                    db.add(models.OptionContract(
                        symbol=symbol,
                        expiration_date=exp,
                        strike=strike,
                        option_type="PUT",
                        bid=round(max(0.01, mid - spread), 2),
                        ask=round(mid + spread, 2),
                        last_price=mid,
                        delta=round(min(-0.08, -0.42 + index * 0.035), 2),
                        gamma=round(random.uniform(0.01, 0.08), 3),
                        theta=round(-random.uniform(0.01, 0.16), 3),
                        vega=round(random.uniform(0.02, 0.28), 3),
                        iv=round(iv, 2),
                        open_interest=oi,
                        volume=vol,
                    ))

        for symbol in WATCHLIST[:8]:
            iv_rank = quote_meta[symbol]["iv_rank"]
            historical = round(random.uniform(4.5, 13.5), 1)
            implied = round(historical * random.uniform(0.9, 1.55), 1)
            price_level = "偏贵" if implied > historical * 1.3 else "合理"
            db.add(models.EarningsCalendar(
                symbol=symbol,
                company_name=f"{symbol} Inc.",
                earnings_date=today + timedelta(days=random.randint(3, 28)),
                estimated_eps=round(random.uniform(-0.35, 4.2), 2),
                current_iv=round(quote_meta[symbol]["iv"] * 100, 1),
                historical_earnings_move=historical,
                implied_move=implied,
                iv_rank=round(iv_rank, 1),
                option_price_level=price_level,
                risk_note="财报前 IV 偏高，注意 IV Crush" if iv_rank > 70 else "财报窗口临近，注意隔夜跳空。",
            ))

        db.commit()

        portfolio_dicts = [
            {
                "symbol": p.symbol,
                "shares": p.shares,
                "cost_basis": p.cost_basis,
                "current_price": p.current_price,
                "enable_covered_call": p.enable_covered_call,
            }
            for p in db.query(models.PortfolioPosition).all()
        ]
        watchlist_dicts = [{"symbol": w.symbol} for w in db.query(models.Watchlist).all()]
        quotes = {q.symbol: q for q in db.query(models.StockQuote).all()}
        chain = []
        for opt in db.query(models.OptionContract).all():
            quote = quotes[opt.symbol]
            chain.append({
                "symbol": opt.symbol,
                "expiration_date": opt.expiration_date,
                "strike": opt.strike,
                "option_type": opt.option_type,
                "bid": opt.bid,
                "ask": opt.ask,
                "mid_price": calculate_mid_price(opt.bid, opt.ask),
                "delta": opt.delta,
                "theta": opt.theta,
                "iv": opt.iv,
                "iv_rank": quote.iv_rank,
                "open_interest": opt.open_interest,
                "volume": opt.volume,
                "current_price": quote.current_price,
            })

        for opp in scan_covered_call_opportunities(portfolio_dicts, chain)[:18]:
            db.add(models.OptionOpportunity(
                user_id=1,
                symbol=opp["symbol"],
                opportunity_type="covered_call",
                expiration_date=opp["expiration_date"],
                strike=opp["strike"],
                option_type="CALL",
                premium=opp["mid_price"],
                delta=opp["delta"],
                annualized_yield=opp["annualized_yield"],
                risk_level=opp["risk_level"],
                ai_explanation=opp["ai_explanation"],
                current_price=opp["current_price"],
                max_contracts=opp["max_contracts"],
                premium_income=opp["premium_income"],
                called_away_return=opp["called_away_return"],
            ))

        for opp in scan_cash_secured_put_opportunities(watchlist_dicts, chain)[:18]:
            db.add(models.OptionOpportunity(
                user_id=1,
                symbol=opp["symbol"],
                opportunity_type="cash_secured_put",
                expiration_date=opp["expiration_date"],
                strike=opp["strike"],
                option_type="PUT",
                premium=opp["mid_price"],
                delta=opp["delta"],
                annualized_yield=opp["annualized_yield"],
                risk_level="中" if opp["assignment_risk"] == "中等" else "低",
                ai_explanation=opp["ai_explanation"],
                current_price=opp["current_price"],
                cash_required=opp["cash_required"],
                premium_income=opp["premium_income"],
                breakeven_price=opp["breakeven_price"],
                assignment_risk=opp["assignment_risk"],
            ))

        db.add_all([
            models.OptionPosition(user_id=1, symbol="IREN", option_type="CALL", side="SELL", strike=12.5, expiration_date=today + timedelta(days=6), contracts=5, entry_price=0.62, current_price=0.28, delta=0.31),
            models.OptionPosition(user_id=1, symbol="CRCL", option_type="CALL", side="SELL", strike=105, expiration_date=today + timedelta(days=12), contracts=4, entry_price=3.6, current_price=6.9, delta=0.52),
            models.OptionPosition(user_id=1, symbol="TSLA", option_type="PUT", side="SELL", strike=165, expiration_date=today + timedelta(days=5), contracts=1, entry_price=4.1, current_price=8.6, delta=-0.49),
            models.OptionPosition(user_id=1, symbol="NVDA", option_type="CALL", side="BUY", strike=150, expiration_date=today + timedelta(days=24), contracts=1, entry_price=2.4, current_price=3.1, delta=0.29),
        ])
        db.add_all([
            models.Alert(user_id=1, alert_type="IV Rank 高于某值", symbol="MSTR", condition_operator=">", condition_value=75, is_active=True, is_triggered=True, triggered_at=today),
            models.Alert(user_id=1, alert_type="Covered Call 年化收益高于某值", symbol="IREN", condition_operator=">", condition_value=20, is_active=True, is_triggered=True, triggered_at=today),
            models.Alert(user_id=1, alert_type="财报前 N 天提醒", symbol="NVDA", condition_operator="<=", condition_value=7, is_active=True, is_triggered=False),
            models.Alert(user_id=1, alert_type="异动期权提醒", symbol="TSLA", condition_operator=">", condition_value=80, is_active=True, is_triggered=True, triggered_at=today),
        ])
        db.commit()
        print("Seeded OptionLab mock data successfully.")
    finally:
        db.close()


if __name__ == "__main__":
    seed()
