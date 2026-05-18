import { FormEvent, useEffect, useMemo, useState } from "react";
import {
  Activity,
  AlertTriangle,
  Bell,
  BriefcaseBusiness,
  CalendarClock,
  Eye,
  LineChart,
  Radar,
  ShieldAlert,
  Star,
  TrendingUp,
} from "lucide-react";
import { Area, AreaChart, CartesianGrid, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import { api } from "./api/client";
import { Badge, Card, EmptyState, ErrorState, Loading, formatCurrency, formatPct } from "./components/ui";
import type {
  Alert,
  DashboardSummary,
  EarningsAlert,
  Opportunity,
  PortfolioResponse,
  StrategyDetail,
  UnusualOption,
  WatchlistRow,
} from "./types";

type Route = "/" | "/watchlist" | "/portfolio" | "/opportunities" | "/alerts" | `/strategy/${string}`;

function useRoute() {
  const [route, setRoute] = useState<Route>((window.location.pathname || "/") as Route);
  useEffect(() => {
    const handler = () => setRoute((window.location.pathname || "/") as Route);
    window.addEventListener("popstate", handler);
    return () => window.removeEventListener("popstate", handler);
  }, []);
  const navigate = (next: Route) => {
    window.history.pushState({}, "", next);
    setRoute(next);
  };
  return { route, navigate };
}

function useAsync<T>(loader: () => Promise<T>, deps: unknown[] = []) {
  const [data, setData] = useState<T | null>(null);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(true);
  useEffect(() => {
    let alive = true;
    setLoading(true);
    setError("");
    loader()
      .then((value) => alive && setData(value))
      .catch((err) => alive && setError(err instanceof Error ? err.message : "加载失败"))
      .finally(() => alive && setLoading(false));
    return () => {
      alive = false;
    };
  }, deps);
  return { data, error, loading, reload: () => loader().then(setData) };
}

const navItems = [
  { path: "/", label: "Dashboard", icon: Radar },
  { path: "/watchlist", label: "Watchlist", icon: Star },
  { path: "/portfolio", label: "Portfolio", icon: BriefcaseBusiness },
  { path: "/opportunities", label: "Opportunities", icon: TrendingUp },
  { path: "/alerts", label: "Alerts", icon: Bell },
] as const;

function Shell({ route, navigate, children }: { route: Route; navigate: (route: Route) => void; children: React.ReactNode }) {
  return (
    <main className="terminal-grid min-h-screen px-5 py-5 text-slate-100 lg:px-8">
      <div className="mx-auto max-w-7xl">
        <header className="mb-6 flex flex-col gap-4 border-b border-slate-800 pb-5 lg:flex-row lg:items-end lg:justify-between">
          <div>
            <div className="flex items-center gap-3">
              <div className="rounded-xl border border-cyan-400/30 bg-cyan-400/10 p-2 text-cyan-300">
                <LineChart size={24} />
              </div>
              <h1 className="text-3xl font-semibold tracking-tight">OptionLab</h1>
            </div>
            <p className="mt-2 text-sm text-slate-400">美股期权机会监控与风险预警工具</p>
          </div>
          <nav className="flex flex-wrap gap-2">
            {navItems.map((item) => {
              const Icon = item.icon;
              const active = route === item.path;
              return (
                <button
                  key={item.path}
                  onClick={() => navigate(item.path)}
                  className={`inline-flex items-center gap-2 rounded-full border px-4 py-2 text-sm transition ${
                    active
                      ? "border-cyan-400/40 bg-cyan-400/15 text-cyan-200"
                      : "border-slate-800 bg-slate-950/50 text-slate-400 hover:border-slate-600 hover:text-slate-100"
                  }`}
                >
                  <Icon size={16} />
                  {item.label}
                </button>
              );
            })}
          </nav>
        </header>
        {children}
        <footer className="mt-10 border-t border-slate-800 pt-5 text-xs leading-6 text-slate-500">
          本工具仅用于期权策略分析、风险监控和学习研究，不构成任何投资建议。期权交易具有高风险，可能导致本金损失。用户应根据自身风险承受能力独立决策。
        </footer>
      </div>
    </main>
  );
}

function StatCard({ label, value, icon: Icon }: { label: string; value: string | number; icon: typeof Radar }) {
  return (
    <Card className="transition hover:-translate-y-0.5 hover:border-cyan-400/30">
      <div className="flex items-center justify-between">
        <span className="text-sm text-slate-400">{label}</span>
        <Icon className="text-cyan-300" size={18} />
      </div>
      <div className="mt-3 text-3xl font-semibold">{value}</div>
    </Card>
  );
}

function OpportunityList({ items, navigate }: { items: Opportunity[]; navigate: (route: Route) => void }) {
  if (!items.length) return <EmptyState text="暂无符合筛选条件的机会，请先初始化模拟数据。" />;
  return (
    <div className="grid gap-4 lg:grid-cols-2">
      {items.map((item) => (
        <Card key={`${item.opportunity_type}-${item.id}`} className="group">
          <div className="flex items-start justify-between gap-4">
            <div>
              <div className="flex items-center gap-2">
                <h3 className="text-xl font-semibold">{item.symbol}</h3>
                <Badge tone={item.risk_level ?? "neutral"}>{item.risk_level ?? "未知"}风险</Badge>
              </div>
              <p className="mt-1 text-sm text-slate-400">
                {item.opportunity_type === "covered_call" ? "Covered Call" : "Cash Secured Put"} · {item.option_type} · Strike {item.strike}
              </p>
            </div>
            <button
              onClick={() => navigate(`/strategy/${item.id}`)}
              className="rounded-full border border-slate-700 px-3 py-1.5 text-sm text-slate-300 transition hover:border-cyan-400/50 hover:text-cyan-200"
            >
              详情
            </button>
          </div>
          <div className="mt-4 grid grid-cols-2 gap-3 text-sm md:grid-cols-4">
            <Metric label="到期日" value={new Date(item.expiration_date).toLocaleDateString()} />
            <Metric label="权利金" value={formatCurrency(item.premium_income ?? (item.mid_price ?? item.premium ?? 0) * 100)} />
            <Metric label="Delta" value={item.delta?.toFixed(2) ?? "-"} />
            <Metric label="年化收益" value={formatPct(item.annualized_yield)} />
          </div>
          <p className="mt-4 line-clamp-3 whitespace-pre-line text-sm leading-6 text-slate-400">{item.ai_explanation}</p>
        </Card>
      ))}
    </div>
  );
}

function Metric({ label, value }: { label: string; value: string | number }) {
  return (
    <div>
      <div className="text-xs text-slate-500">{label}</div>
      <div className="mt-1 font-medium text-slate-100">{value}</div>
    </div>
  );
}

function Dashboard({ navigate }: { navigate: (route: Route) => void }) {
  const { data, error, loading } = useAsync<DashboardSummary>(() => api.dashboard(), []);
  if (loading) return <Loading />;
  if (error || !data) return <ErrorState error={error || "Dashboard 数据不可用"} />;
  return (
    <div className="space-y-6">
      <section className="grid gap-4 md:grid-cols-2 xl:grid-cols-5">
        <StatCard label="Covered Call" value={data.covered_call_count} icon={TrendingUp} />
        <StatCard label="Cash Secured Put" value={data.cash_secured_put_count} icon={ShieldAlert} />
        <StatCard label="财报波动提醒" value={data.earnings_alert_count} icon={CalendarClock} />
        <StatCard label="异动期权提醒" value={data.unusual_options_count} icon={Activity} />
        <StatCard label="到期/滚仓提醒" value={data.expiry_reminder_count} icon={AlertTriangle} />
      </section>

      <section className="grid gap-6 lg:grid-cols-[1.4fr_0.9fr]">
        <Card>
          <div className="mb-4 flex items-center justify-between">
            <div>
              <h2 className="text-lg font-semibold">今日重点机会</h2>
              <p className="text-sm text-slate-500">按年化收益和风险提示排序展示。</p>
            </div>
            <Badge tone="good">模拟数据</Badge>
          </div>
          <OpportunityList items={data.featured_opportunities} navigate={navigate} />
        </Card>
        <Card>
          <h2 className="text-lg font-semibold">风险提醒</h2>
          <div className="mt-4 space-y-3">
            {data.risk_reminders.length ? data.risk_reminders.map((item) => (
              <div key={`${item.symbol}-${item.reminder_type}`} className="rounded-xl border border-amber-500/20 bg-amber-500/5 p-3">
                <div className="flex items-center justify-between">
                  <strong>{item.symbol}</strong>
                  <Badge tone="warn">{item.reminder_type}</Badge>
                </div>
                <p className="mt-2 text-sm text-slate-300">{item.message}</p>
                <p className="mt-1 text-xs text-slate-500">{item.suggestion}</p>
              </div>
            )) : <EmptyState text="暂无临近到期或高 Delta 风险。" />}
          </div>
        </Card>
      </section>

      <Card>
        <h2 className="mb-4 text-lg font-semibold">自选股列表</h2>
        <WatchlistTable rows={data.watchlist} />
      </Card>
    </div>
  );
}

function WatchlistTable({ rows }: { rows: WatchlistRow[] }) {
  if (!rows.length) return <EmptyState text="自选股为空。" />;
  return (
    <div className="overflow-x-auto">
      <table className="w-full min-w-[760px] text-left text-sm">
        <thead className="border-b border-slate-800 text-xs uppercase tracking-wider text-slate-500">
          <tr>
            <th className="py-3">Symbol</th>
            <th>Price</th>
            <th>Change</th>
            <th>IV Rank</th>
            <th>Earnings</th>
            <th>Activity</th>
            <th>Risk</th>
          </tr>
        </thead>
        <tbody className="divide-y divide-slate-800/80">
          {rows.map((row) => {
            const quote = row.quote;
            const price = row.current_price ?? quote?.current_price;
            const change = row.change_percent ?? quote?.change_percent;
            const ivRank = row.iv_rank ?? quote?.iv_rank;
            const risk = row.risk_level ?? quote?.risk_level;
            return (
              <tr key={row.symbol} className="hover:bg-slate-900/60">
                <td className="py-3 font-semibold">{row.symbol}</td>
                <td>{formatCurrency(price)}</td>
                <td className={(change ?? 0) >= 0 ? "text-emerald-300" : "text-rose-300"}>{formatPct(change)}</td>
                <td>{formatPct(ivRank)}</td>
                <td>{row.earnings_date ? new Date(row.earnings_date).toLocaleDateString() : "-"}</td>
                <td>{formatPct(row.option_activity ?? quote?.option_activity_score)}</td>
                <td><Badge tone={risk ?? "neutral"}>{risk ?? "未知"}</Badge></td>
              </tr>
            );
          })}
        </tbody>
      </table>
    </div>
  );
}

function WatchlistPage() {
  const { data, error, loading, reload } = useAsync<WatchlistRow[]>(() => api.watchlist(), []);
  const [symbol, setSymbol] = useState("");
  async function submit(event: FormEvent) {
    event.preventDefault();
    if (!symbol.trim()) return;
    await api.addWatchlist(symbol.trim().toUpperCase());
    setSymbol("");
    await reload();
  }
  async function remove(item: string) {
    await api.deleteWatchlist(item);
    await reload();
  }
  if (loading) return <Loading />;
  if (error || !data) return <ErrorState error={error || "Watchlist 数据不可用"} />;
  return (
    <div className="space-y-5">
      <Card>
        <h2 className="text-lg font-semibold">Watchlist 自选股管理</h2>
        <form onSubmit={submit} className="mt-4 flex flex-col gap-3 sm:flex-row">
          <input value={symbol} onChange={(event) => setSymbol(event.target.value)} placeholder="输入股票代码，如 NVDA" className="flex-1 rounded-xl border border-slate-800 bg-slate-950 px-4 py-2 outline-none focus:border-cyan-400/60" />
          <button className="rounded-xl bg-cyan-400 px-5 py-2 font-medium text-slate-950">添加</button>
        </form>
      </Card>
      <Card>
        <WatchlistTable rows={data} />
        <div className="mt-4 flex flex-wrap gap-2">
          {data.map((row) => (
            <button key={row.symbol} onClick={() => remove(row.symbol)} className="rounded-full border border-slate-700 px-3 py-1 text-xs text-slate-400 hover:border-rose-400/60 hover:text-rose-300">
              删除 {row.symbol}
            </button>
          ))}
        </div>
      </Card>
    </div>
  );
}

function PortfolioPage() {
  const { data, error, loading } = useAsync<PortfolioResponse>(() => api.portfolio(), []);
  if (loading) return <Loading />;
  if (error || !data) return <ErrorState error={error || "Portfolio 数据不可用"} />;
  return (
    <div className="space-y-5">
      <section className="grid gap-4 md:grid-cols-3">
        <StatCard label="总市值" value={formatCurrency(data.total_value)} icon={BriefcaseBusiness} />
        <StatCard label="持仓盈亏" value={formatCurrency(data.total_pnl)} icon={TrendingUp} />
        <StatCard label="融资负债" value={formatCurrency(data.margin_debt)} icon={ShieldAlert} />
      </section>
      {data.concentration_notes.map((note) => <ErrorState key={note} error={note} />)}
      <Card>
        <div className="overflow-x-auto">
          <table className="w-full min-w-[920px] text-left text-sm">
            <thead className="border-b border-slate-800 text-xs uppercase tracking-wider text-slate-500">
              <tr><th className="py-3">Symbol</th><th>Shares</th><th>Cost</th><th>Price</th><th>Value</th><th>P/L</th><th>Weight</th><th>CC Contracts</th><th>CC Opportunity</th></tr>
            </thead>
            <tbody className="divide-y divide-slate-800/80">
              {data.positions.map((p) => (
                <tr key={p.id} className="hover:bg-slate-900/60">
                  <td className="py-3 font-semibold">{p.symbol}</td>
                  <td>{p.shares}</td>
                  <td>{formatCurrency(p.cost_basis)}</td>
                  <td>{formatCurrency(p.current_price)}</td>
                  <td>{formatCurrency(p.market_value)}</td>
                  <td className={p.pnl >= 0 ? "text-emerald-300" : "text-rose-300"}>{formatCurrency(p.pnl)}</td>
                  <td>{formatPct(p.weight)}</td>
                  <td>{p.covered_call_contracts}</td>
                  <td>{p.covered_call_opportunity ? `${formatPct(p.covered_call_opportunity.annualized_yield)} @ ${p.covered_call_opportunity.strike}` : "-"}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </Card>
    </div>
  );
}

function OpportunitiesPage({ navigate }: { navigate: (route: Route) => void }) {
  const [tab, setTab] = useState("cc");
  const cc = useAsync<Opportunity[]>(() => api.coveredCalls(), []);
  const csp = useAsync<Opportunity[]>(() => api.cashSecuredPuts(), []);
  const earnings = useAsync<EarningsAlert[]>(() => api.earnings(), []);
  const unusual = useAsync<UnusualOption[]>(() => api.unusualOptions(), []);
  const tabs = [
    ["cc", "Covered Call"],
    ["csp", "Cash Secured Put"],
    ["earnings", "Earnings IV"],
    ["unusual", "Unusual Options"],
  ];
  return (
    <div className="space-y-5">
      <div className="flex flex-wrap gap-2">
        {tabs.map(([key, label]) => (
          <button key={key} onClick={() => setTab(key)} className={`rounded-full border px-4 py-2 text-sm ${tab === key ? "border-cyan-400/50 bg-cyan-400/15 text-cyan-200" : "border-slate-800 text-slate-400"}`}>
            {label}
          </button>
        ))}
      </div>
      {tab === "cc" && (cc.loading ? <Loading /> : cc.error || !cc.data ? <ErrorState error={cc.error} /> : <OpportunityList items={cc.data} navigate={navigate} />)}
      {tab === "csp" && (csp.loading ? <Loading /> : csp.error || !csp.data ? <ErrorState error={csp.error} /> : <OpportunityList items={csp.data} navigate={navigate} />)}
      {tab === "earnings" && <EarningsPanel state={earnings} />}
      {tab === "unusual" && <UnusualPanel state={unusual} />}
    </div>
  );
}

function EarningsPanel({ state }: { state: ReturnType<typeof useAsync<EarningsAlert[]>> }) {
  if (state.loading) return <Loading />;
  if (state.error || !state.data) return <ErrorState error={state.error} />;
  return (
    <div className="grid gap-4 lg:grid-cols-2">
      {state.data.map((item) => (
        <Card key={item.symbol}>
          <div className="flex items-start justify-between">
            <div><h3 className="text-xl font-semibold">{item.symbol}</h3><p className="text-sm text-slate-500">{item.company_name}</p></div>
            <Badge tone={item.days_to_earnings <= 7 ? "bad" : "warn"}>{item.days_to_earnings} 天</Badge>
          </div>
          <div className="mt-4 grid grid-cols-2 gap-3 text-sm">
            <Metric label="隐含波动" value={formatPct(item.implied_move)} />
            <Metric label="历史波动" value={formatPct(item.historical_earnings_move)} />
            <Metric label="IV Rank" value={formatPct(item.iv_rank)} />
            <Metric label="期权价格" value={item.option_price_level} />
          </div>
          <p className="mt-4 text-sm text-amber-200">{item.risk_note}</p>
          <p className="mt-3 whitespace-pre-line text-sm leading-6 text-slate-400">{item.ai_explanation}</p>
        </Card>
      ))}
    </div>
  );
}

function UnusualPanel({ state }: { state: ReturnType<typeof useAsync<UnusualOption[]>> }) {
  if (state.loading) return <Loading />;
  if (state.error || !state.data) return <ErrorState error={state.error} />;
  return (
    <Card>
      <div className="overflow-x-auto">
        <table className="w-full min-w-[900px] text-left text-sm">
          <thead className="border-b border-slate-800 text-xs uppercase tracking-wider text-slate-500">
            <tr><th className="py-3">Symbol</th><th>Type</th><th>Strike</th><th>Volume/OI</th><th>Premium Volume</th><th>Moneyness</th><th>Score</th><th>Explanation</th></tr>
          </thead>
          <tbody className="divide-y divide-slate-800">
            {state.data.map((item, index) => (
              <tr key={`${item.symbol}-${item.strike}-${index}`} className="hover:bg-slate-900/60">
                <td className="py-3 font-semibold">{item.symbol}</td>
                <td>{item.option_type}</td>
                <td>{item.strike}</td>
                <td>{item.volume_oi_ratio.toFixed(1)}x</td>
                <td>{formatCurrency(item.premium_volume)}</td>
                <td>{item.moneyness}</td>
                <td><Badge tone={item.unusual_score > 70 ? "bad" : "warn"}>{item.unusual_score}</Badge></td>
                <td className="max-w-md text-slate-400">{item.explanation}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </Card>
  );
}

function StrategyPage({ id }: { id: string }) {
  const { data, error, loading } = useAsync<StrategyDetail>(() => api.strategy(id), [id]);
  const chartData = useMemo(() => data?.payoff_data ?? [], [data]);
  if (loading) return <Loading />;
  if (error || !data) return <ErrorState error={error || "策略详情不可用"} />;
  return (
    <div className="grid gap-6 lg:grid-cols-[0.9fr_1.2fr]">
      <Card>
        <div className="flex items-start justify-between">
          <div>
            <h2 className="text-2xl font-semibold">{data.symbol} 策略详情</h2>
            <p className="mt-1 text-sm text-slate-500">{data.opportunity_type} · {data.option_type}</p>
          </div>
          <Badge tone={data.risk_level ?? "neutral"}>{data.risk_level ?? "未知"}风险</Badge>
        </div>
        <div className="mt-5 grid grid-cols-2 gap-4">
          <Metric label="当前价" value={formatCurrency(data.current_price)} />
          <Metric label="行权价" value={formatCurrency(data.strike)} />
          <Metric label="权利金" value={formatCurrency(data.premium * 100)} />
          <Metric label="年化收益" value={formatPct(data.annualized_yield)} />
          <Metric label="盈亏平衡" value={formatCurrency(data.breakeven_price)} />
          <Metric label="最大收益" value={formatCurrency(data.max_profit)} />
        </div>
        <div className="mt-5 rounded-xl border border-rose-500/20 bg-rose-500/5 p-4 text-sm text-rose-100">
          最大风险：{data.max_risk}
        </div>
        <p className="mt-5 whitespace-pre-line text-sm leading-6 text-slate-300">{data.ai_explanation}</p>
      </Card>
      <Card>
        <h3 className="mb-4 text-lg font-semibold">到期收益图</h3>
        <div className="h-[420px]">
          <ResponsiveContainer width="100%" height="100%">
            <AreaChart data={chartData}>
              <defs>
                <linearGradient id="profit" x1="0" y1="0" x2="0" y2="1">
                  <stop offset="5%" stopColor="#22d3ee" stopOpacity={0.55} />
                  <stop offset="95%" stopColor="#22d3ee" stopOpacity={0.03} />
                </linearGradient>
              </defs>
              <CartesianGrid stroke="#1f2937" />
              <XAxis dataKey="price" stroke="#64748b" />
              <YAxis stroke="#64748b" />
              <Tooltip contentStyle={{ background: "#0f172a", border: "1px solid #334155", borderRadius: 12 }} />
              <Area type="monotone" dataKey="profit" stroke="#22d3ee" fill="url(#profit)" />
            </AreaChart>
          </ResponsiveContainer>
        </div>
      </Card>
    </div>
  );
}

function AlertsPage() {
  const { data, error, loading, reload } = useAsync<Alert[]>(() => api.alerts(), []);
  const [symbol, setSymbol] = useState("NVDA");
  const [alertType, setAlertType] = useState("IV Rank 高于某值");
  const [value, setValue] = useState(70);
  async function submit(event: FormEvent) {
    event.preventDefault();
    await api.createAlert({ alert_type: alertType, symbol, condition_operator: ">", condition_value: value, is_active: true });
    await reload();
  }
  if (loading) return <Loading />;
  if (error || !data) return <ErrorState error={error || "Alerts 数据不可用"} />;
  return (
    <div className="space-y-5">
      <Card>
        <h2 className="text-lg font-semibold">预警中心</h2>
        <form onSubmit={submit} className="mt-4 grid gap-3 md:grid-cols-[1fr_1.4fr_1fr_auto]">
          <input value={symbol} onChange={(event) => setSymbol(event.target.value.toUpperCase())} className="rounded-xl border border-slate-800 bg-slate-950 px-4 py-2 outline-none focus:border-cyan-400/60" />
          <select value={alertType} onChange={(event) => setAlertType(event.target.value)} className="rounded-xl border border-slate-800 bg-slate-950 px-4 py-2 outline-none">
            {["IV Rank 高于某值", "股票价格触及某价格", "Covered Call 年化收益高于某值", "Cash Secured Put 年化收益高于某值", "财报前 N 天提醒", "期权到期前 N 天提醒", "异动期权提醒"].map((item) => <option key={item}>{item}</option>)}
          </select>
          <input type="number" value={value} onChange={(event) => setValue(Number(event.target.value))} className="rounded-xl border border-slate-800 bg-slate-950 px-4 py-2 outline-none" />
          <button className="rounded-xl bg-cyan-400 px-5 py-2 font-medium text-slate-950">创建预警</button>
        </form>
      </Card>
      <div className="grid gap-4 lg:grid-cols-2">
        {data.map((item) => (
          <Card key={item.id}>
            <div className="flex items-start justify-between gap-3">
              <div>
                <h3 className="font-semibold">{item.symbol ?? "ALL"} · {item.alert_type}</h3>
                <p className="mt-1 text-sm text-slate-500">条件：{item.condition_operator} {item.condition_value}</p>
              </div>
              <Badge tone={item.is_triggered ? "bad" : item.is_active ? "good" : "neutral"}>{item.is_triggered ? "已触发" : item.is_active ? "监控中" : "停用"}</Badge>
            </div>
            <button onClick={() => api.deleteAlert(item.id).then(reload)} className="mt-4 text-sm text-slate-500 hover:text-rose-300">删除预警</button>
          </Card>
        ))}
      </div>
    </div>
  );
}

export default function App() {
  const { route, navigate } = useRoute();
  const strategyMatch = route.match(/^\/strategy\/(.+)$/);
  return (
    <Shell route={route} navigate={navigate}>
      {route === "/" && <Dashboard navigate={navigate} />}
      {route === "/watchlist" && <WatchlistPage />}
      {route === "/portfolio" && <PortfolioPage />}
      {route === "/opportunities" && <OpportunitiesPage navigate={navigate} />}
      {route === "/alerts" && <AlertsPage />}
      {strategyMatch && <StrategyPage id={strategyMatch[1]} />}
      {!["/", "/watchlist", "/portfolio", "/opportunities", "/alerts"].includes(route) && !strategyMatch && (
        <EmptyState text="页面不存在。" />
      )}
    </Shell>
  );
}
