import type {
  Alert,
  DashboardSummary,
  EarningsAlert,
  Opportunity,
  PortfolioResponse,
  StrategyDetail,
  UnusualOption,
  WatchlistRow,
} from "../types";

const API_BASE = import.meta.env.VITE_API_BASE ?? "http://localhost:8000";

async function request<T>(path: string, options?: RequestInit): Promise<T> {
  const response = await fetch(`${API_BASE}${path}`, {
    headers: { "Content-Type": "application/json", ...(options?.headers ?? {}) },
    ...options,
  });
  if (!response.ok) {
    const detail = await response.text();
    throw new Error(detail || `Request failed: ${response.status}`);
  }
  return response.json();
}

export const api = {
  dashboard: () => request<DashboardSummary>("/api/dashboard/summary"),
  watchlist: () => request<WatchlistRow[]>("/api/watchlist"),
  addWatchlist: (symbol: string) => request<WatchlistRow>("/api/watchlist", {
    method: "POST",
    body: JSON.stringify({ symbol }),
  }),
  deleteWatchlist: (symbol: string) => request<{ message: string }>(`/api/watchlist/${symbol}`, { method: "DELETE" }),
  portfolio: () => request<PortfolioResponse>("/api/portfolio"),
  coveredCalls: () => request<Opportunity[]>("/api/opportunities/covered-calls"),
  cashSecuredPuts: () => request<Opportunity[]>("/api/opportunities/cash-secured-puts"),
  earnings: () => request<EarningsAlert[]>("/api/opportunities/earnings"),
  unusualOptions: () => request<UnusualOption[]>("/api/opportunities/unusual-options"),
  strategy: (id: string) => request<StrategyDetail>(`/api/strategy/${id}`),
  alerts: () => request<Alert[]>("/api/alerts"),
  createAlert: (payload: Omit<Alert, "id" | "created_at" | "is_triggered" | "triggered_at">) =>
    request<Alert>("/api/alerts", { method: "POST", body: JSON.stringify(payload) }),
  deleteAlert: (id: number) => request<{ message: string }>(`/api/alerts/${id}`, { method: "DELETE" }),
};
