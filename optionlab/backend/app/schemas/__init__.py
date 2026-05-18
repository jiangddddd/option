"""Compatibility schema exports for routers importing app.schemas."""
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
    target_sell_price: Optional[float] = None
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
    symbol: Optional[str] = None
    condition_operator: str
    condition_value: float
    is_active: bool
    is_triggered: bool
    triggered_at: Optional[datetime] = None
    created_at: datetime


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


class StrategyDetail(BaseModel):
    id: int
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
    current_price: float
    payoff_data: List[dict]
    breakeven_price: float
    max_profit: float
    max_risk: str
