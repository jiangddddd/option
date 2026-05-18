"""
Pydantic schemas for request/response validation.
"""
from datetime import datetime, date
from typing import Optional, List
from pydantic import BaseModel, ConfigDict


class UserSchema(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    username: str
    email: str
    created_at: datetime


class WatchlistSchema(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    user_id: int
    symbol: str
    created_at: datetime


class WatchlistCreate(BaseModel):
    symbol: str


class PortfolioPositionSchema(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    user_id: int
    symbol: str
    shares: int
    cost_basis: float
    current_price: float
    enable_covered_call: bool
    target_sell_price: Optional[float] = None
    created_at: datetime
    updated_at: datetime


class PortfolioPositionCreate(BaseModel):
    symbol: str
    shares: int
    cost_basis: float
    current_price: float
    enable_covered_call: bool = True
    target_sell_price: Optional[float] = None


class StockQuoteSchema(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    symbol: str
    current_price: float
    previous_close: float
    change_percent: float
    volume: int
    market_cap: Optional[float]
    iv_rank: Optional[float]
    option_activity_score: Optional[float]
    earnings_date: Optional[datetime]
    risk_level: Optional[str]
    updated_at: datetime


class OptionContractSchema(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    symbol: str
    expiration_date: datetime
    strike: float
    option_type: str
    bid: float
    ask: float
    last_price: Optional[float]
    delta: Optional[float]
    gamma: Optional[float]
    theta: Optional[float]
    vega: Optional[float]
    iv: Optional[float]
    open_interest: Optional[int]
    volume: Optional[int]
    updated_at: datetime


class EarningsCalendarSchema(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    symbol: str
    company_name: Optional[str]
    earnings_date: datetime
    days_to_earnings: int
    estimated_eps: Optional[float]
    current_iv: Optional[float]
    historical_earnings_move: Optional[float]
    implied_move: Optional[float]
    iv_rank: Optional[float]
    option_price_level: Optional[str]
    risk_note: Optional[str]


class OptionOpportunitySchema(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    user_id: int
    symbol: str
    opportunity_type: str
    expiration_date: datetime
    strike: float
    option_type: str
    premium: float
    delta: Optional[float]
    annualized_yield: Optional[float]
    risk_level: Optional[str]
    ai_explanation: Optional[str]
    current_price: Optional[float]
    max_contracts: Optional[int]
    cash_required: Optional[float]
    breakeven_price: Optional[float]
    created_at: datetime


class OptionPositionSchema(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    user_id: int
    symbol: str
    option_type: str
    side: str
    strike: float
    expiration_date: datetime
    contracts: int
    entry_price: float
    current_price: float
    delta: Optional[float]
    created_at: datetime
    updated_at: datetime


class AlertSchema(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    user_id: int
    alert_type: str
    symbol: Optional[str]
    condition_operator: str
    condition_value: float
    is_active: bool
    is_triggered: bool
    triggered_at: Optional[datetime]
    created_at: datetime


class AlertCreate(BaseModel):
    alert_type: str
    symbol: Optional[str] = None
    condition_operator: str
    condition_value: float


class DashboardSummary(BaseModel):
    covered_call_count: int
    cash_secured_put_count: int
    earnings_count: int
    unusual_options_count: int
    expiration_alert_count: int
    total_portfolio_value: float
    total_pnl: float
    margin_debt: float


class PayoffPoint(BaseModel):
    price: float
    profit: float


class StrategyDetail(BaseModel):
    id: int
    symbol: str
    opportunity_type: str
    expiration_date: datetime
    strike: float
    option_type: str
    premium: float
    current_price: float
    delta: Optional[float]
    annualized_yield: Optional[float]
    risk_level: Optional[str]
    ai_explanation: Optional[str]
    breakeven_price: Optional[float]
    max_profit: Optional[float]
    max_risk: Optional[float]
    payoff_curve: List[PayoffPoint]
