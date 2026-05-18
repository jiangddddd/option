"""SQLAlchemy ORM models for OptionLab."""
from datetime import datetime
from sqlalchemy import Boolean, Column, DateTime, Float, Integer, String, Text
from app.database import Base


class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(64), nullable=False)
    email = Column(String(128), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)


class Watchlist(Base):
    __tablename__ = "watchlist"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, nullable=False, default=1)
    symbol = Column(String(16), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)


class PortfolioPosition(Base):
    __tablename__ = "portfolio_positions"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, nullable=False, default=1)
    symbol = Column(String(16), nullable=False)
    shares = Column(Integer, nullable=False)
    cost_basis = Column(Float, nullable=False)
    current_price = Column(Float, nullable=False)
    enable_covered_call = Column(Boolean, default=True)
    target_sell_price = Column(Float, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class StockQuote(Base):
    __tablename__ = "stock_quotes"
    id = Column(Integer, primary_key=True, index=True)
    symbol = Column(String(16), nullable=False, unique=True)
    current_price = Column(Float, nullable=False)
    previous_close = Column(Float, nullable=False)
    change_percent = Column(Float, nullable=False)
    volume = Column(Integer, nullable=False)
    market_cap = Column(Float, nullable=True)
    iv_rank = Column(Float, nullable=True)
    option_activity_score = Column(Float, nullable=True)
    earnings_date = Column(DateTime, nullable=True)
    risk_level = Column(String(16), nullable=True)
    updated_at = Column(DateTime, default=datetime.utcnow)


class OptionContract(Base):
    __tablename__ = "option_contracts"
    id = Column(Integer, primary_key=True, index=True)
    symbol = Column(String(16), nullable=False)
    expiration_date = Column(DateTime, nullable=False)
    strike = Column(Float, nullable=False)
    option_type = Column(String(8), nullable=False)  # CALL or PUT
    bid = Column(Float, nullable=False)
    ask = Column(Float, nullable=False)
    last_price = Column(Float, nullable=True)
    delta = Column(Float, nullable=True)
    gamma = Column(Float, nullable=True)
    theta = Column(Float, nullable=True)
    vega = Column(Float, nullable=True)
    iv = Column(Float, nullable=True)
    open_interest = Column(Integer, nullable=True)
    volume = Column(Integer, nullable=True)
    updated_at = Column(DateTime, default=datetime.utcnow)


class EarningsCalendar(Base):
    __tablename__ = "earnings_calendar"
    id = Column(Integer, primary_key=True, index=True)
    symbol = Column(String(16), nullable=False)
    company_name = Column(String(128), nullable=True)
    earnings_date = Column(DateTime, nullable=False)
    estimated_eps = Column(Float, nullable=True)
    current_iv = Column(Float, nullable=True)
    historical_earnings_move = Column(Float, nullable=True)
    implied_move = Column(Float, nullable=True)
    iv_rank = Column(Float, nullable=True)
    option_price_level = Column(String(32), nullable=True)
    risk_note = Column(Text, nullable=True)


class OptionOpportunity(Base):
    __tablename__ = "option_opportunities"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, nullable=False, default=1)
    symbol = Column(String(16), nullable=False)
    opportunity_type = Column(String(64), nullable=False)
    expiration_date = Column(DateTime, nullable=False)
    strike = Column(Float, nullable=False)
    option_type = Column(String(8), nullable=False)
    premium = Column(Float, nullable=False)
    delta = Column(Float, nullable=True)
    annualized_yield = Column(Float, nullable=True)
    risk_level = Column(String(16), nullable=True)
    ai_explanation = Column(Text, nullable=True)
    current_price = Column(Float, nullable=True)
    max_contracts = Column(Integer, nullable=True)
    cash_required = Column(Float, nullable=True)
    breakeven_price = Column(Float, nullable=True)
    premium_income = Column(Float, nullable=True)
    called_away_return = Column(Float, nullable=True)
    assignment_risk = Column(String(32), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)


class OptionPosition(Base):
    __tablename__ = "option_positions"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, nullable=False, default=1)
    symbol = Column(String(16), nullable=False)
    option_type = Column(String(8), nullable=False)
    side = Column(String(8), nullable=False)  # SELL or BUY
    strike = Column(Float, nullable=False)
    expiration_date = Column(DateTime, nullable=False)
    contracts = Column(Integer, nullable=False)
    entry_price = Column(Float, nullable=False)
    current_price = Column(Float, nullable=False)
    delta = Column(Float, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class Alert(Base):
    __tablename__ = "alerts"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, nullable=False, default=1)
    alert_type = Column(String(64), nullable=False)
    symbol = Column(String(16), nullable=True)
    condition_operator = Column(String(16), nullable=False)  # > < >= <= ==
    condition_value = Column(Float, nullable=False)
    is_active = Column(Boolean, default=True)
    is_triggered = Column(Boolean, default=False)
    triggered_at = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
