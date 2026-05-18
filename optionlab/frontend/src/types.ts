export type RiskLevel = "低" | "中" | "高";

export interface DashboardSummary {
  covered_call_count: number;
  cash_secured_put_count: number;
  earnings_alert_count: number;
  unusual_options_count: number;
  expiry_reminder_count: number;
  total_portfolio_value: number;
  total_pnl: number;
  margin_debt: number;
  watchlist: WatchlistRow[];
  featured_opportunities: Opportunity[];
  risk_reminders: RiskReminder[];
}

export interface WatchlistRow {
  id?: number;
  symbol: string;
  current_price?: number;
  change_percent?: number;
  iv_rank?: number;
  earnings_date?: string;
  option_activity?: number;
  risk_level?: RiskLevel;
  quote?: StockQuote;
  has_covered_call?: boolean;
  has_cash_secured_put?: boolean;
  has_earnings_iv?: boolean;
  has_unusual_options?: boolean;
  has_expiration_alert?: boolean;
}

export interface StockQuote {
  symbol: string;
  current_price: number;
  previous_close: number;
  change_percent: number;
  volume: number;
  iv_rank?: number;
  option_activity_score?: number;
  risk_level?: RiskLevel;
}

export interface Opportunity {
  id: number;
  symbol: string;
  opportunity_type: "covered_call" | "cash_secured_put";
  expiration_date: string;
  strike: number;
  option_type: "CALL" | "PUT";
  premium?: number;
  mid_price?: number;
  delta?: number;
  annualized_yield?: number;
  risk_level?: RiskLevel;
  ai_explanation?: string;
  current_price?: number;
  max_contracts?: number;
  premium_income?: number;
  cash_required?: number;
  breakeven_price?: number;
  called_away_return?: number;
  assignment_risk?: string;
}

export interface PortfolioPosition {
  id: number;
  symbol: string;
  shares: number;
  cost_basis: number;
  current_price: number;
  enable_covered_call: boolean;
  target_sell_price?: number;
  market_value: number;
  pnl: number;
  weight: number;
  covered_call_contracts: number;
  covered_call_opportunity?: Opportunity;
}

export interface PortfolioResponse {
  positions: PortfolioPosition[];
  total_value: number;
  total_pnl: number;
  margin_debt: number;
  concentration_notes: string[];
}

export interface EarningsAlert {
  symbol: string;
  company_name: string;
  earnings_date: string;
  days_to_earnings: number;
  current_iv: number;
  historical_earnings_move: number;
  implied_move: number;
  iv_rank: number;
  option_price_level: string;
  risk_note: string;
  ai_explanation: string;
}

export interface UnusualOption {
  symbol: string;
  expiration_date: string;
  strike: number;
  option_type: "CALL" | "PUT";
  volume: number;
  open_interest: number;
  volume_oi_ratio: number;
  premium_volume: number;
  current_price: number;
  moneyness: string;
  unusual_score: number;
  explanation: string;
}

export interface RiskReminder {
  symbol: string;
  reminder_type: string;
  message: string;
  suggestion: string;
}

export interface Alert {
  id: number;
  alert_type: string;
  symbol?: string;
  condition_operator: string;
  condition_value: number;
  is_active: boolean;
  is_triggered: boolean;
  triggered_at?: string;
  created_at: string;
}

export interface StrategyDetail {
  id: number;
  symbol: string;
  opportunity_type: string;
  expiration_date: string;
  strike: number;
  option_type: string;
  premium: number;
  delta?: number;
  annualized_yield?: number;
  risk_level?: RiskLevel;
  ai_explanation?: string;
  current_price: number;
  payoff_data: { price: number; profit: number }[];
  breakeven_price: number;
  max_profit: number;
  max_risk: string;
}
