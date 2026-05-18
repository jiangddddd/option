"""Pydantic schemas for request/response validation."""
from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel, ConfigDict


class OrmModel(BaseModel):
    model_config = ConfigDict(from_attributes=True)


class WatchlistCreate(BaseModel):
    symbol: str


class WatchlistOut(OrmModel):
    id: int
    user_id: int
    symbol: str
    created_at: datetime


class PortfolioCreate(BaseModel):
    symbol: str
    shares: int
    cost_basis: float
    current_price: float
    enable_covered_call: bool = True
    target_sell_price: Optional[float] = None


class PortfolioOut(OrmModel):
    id: int
    user_id: int
    symbol: str
    shares: int
    cost_basis: float
    current_price: float
    enable_covered_call: bool
    target_sell_price: Optional[float]
    created_at: datetime
    updated_at: datetime


class StockQuoteOut(OrmModel):
    id: int
    symbol: str
    current_price: float
    previous_close: float
    change_percent: float
    volume: int
    market_cap: Optional[float] = None
    iv_rank: Optional[float] = None
    option_activity_score: Optional[float] = None
    earnings_date: Optional[datetime] = None
    risk_level: Optional[str] = None
    updated_at: datetime


class OptionContractOut(OrmModel):
    id: int
    symbol: str
    expiration_date: datetime
    strike: float
    option_type: str
    bid: float
    ask: float
    last_price: float
    delta: float
    gamma: float
    theta: float
    vega: float
    iv: float
    open_interest: int
    volume: int


class CoveredCallOpportunity(BaseModel):
    symbol: str
    current_price: float
    expiration_date: str
    strike: float
    option_type: str = "CALL"
    bid: float
    ask: float
    mid_price: float
    delta: float
    theta: float
    iv: float
    open_interest: int
    volume: int
    premium_income: float
    max_contracts: int
    annualized_yield: float
    called_away_return: float
    risk_level: str
    ai_explanation: str


class CashSecuredPutOpportunity(BaseModel):
    symbol: str
    current_price: float
    expiration_date: str
    strike: float
    option_type: str = "PUT"
    bid: float
    ask: float
    mid_price: float
    delta: float
    theta: float
    iv: float
    open_interest: int
    volume: int
    cash_required: float
    premium_income: float
    breakeven_price: float
    annualized_yield: float
    assignment_risk: str
    ai_explanation: str


class EarningsAlert(BaseModel):
    symbol: str
    company_name: str
    earnings_date: str
    days_to_earnings: int
    current_iv: float
    historical_earnings_move: float
    implied_move: float
    iv_rank: float
    option_price_level: str
    risk_note: str
    ai_explanation: str


class UnusualOption(BaseModel):
    symbol: str
    expiration_date: str
    strike: float
    option_type: str
    volume: int
    open_interest: int
    volume_oi_ratio: float
    premium_volume: float
    current_price: float
    moneyness: str
    unusual_score: float
    explanation: str


class OptionPositionOut(OrmModel):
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
    delta: float
    created_at: datetime
    updated_at: datetime


class AlertCreate(BaseModel):
    alert_type: str
    symbol: Optional[str] = None
    condition_operator: str
    condition_value: float
    is_active: bool = True


class AlertOut(OrmModel):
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


class StrategyDetail(BaseModel):
    id: int
    symbol: str
    opportunity_type: str
    expiration_date: datetime
    strike: float
    option_type: str
    premium: float
    delta: float
    annualized_yield: float
    risk_level: str
    ai_explanation: str
    current_price: float
    payoff_data: List[dict]
    breakeven_price: float
    max_profit: float
    max_risk: str


class DashboardSummary(BaseModel):
    covered_call_count: int
    cash_secured_put_count: int
    earnings_alert_count: int
    unusual_options_count: int
    expiry_reminder_count: int
    total_portfolio_value: float
    total_pnl: float
    margin_debt: float
    watchlist: List[dict]
    featured_opportunities: List[dict]
    risk_reminders: List[dict]


class RiskReminder(BaseModel):
    symbol: str
    reminder_type: str
    message: str
    suggestion: str


class PortfolioSummary(BaseModel):
    positions: List[PortfolioOut]
    total_value: float
    total_pnl: float
    margin_debt: float
    concentration_notes: List[str]


class OptionOpportunityOut(OrmModel):
    id: int
    user_id: int
    symbol: str
    opportunity_type: str
    expiration_date: datetime
    strike: float
    option_type: str
    premium: float
    delta: Optional[float] = None
    annualized_yield: Optional[float] = None
    risk_level: Optional[str] = None
    ai_explanation: Optional[str] = None
    current_price: Optional[float] = None
    max_contracts: Optional[int] = None
    cash_required: Optional[float] = None
    breakeven_price: Optional[float] = None
    premium_income: Optional[float] = None
    called_away_return: Optional[float] = None
    assignment_risk: Optional[str] = None
    created_at: datetime
