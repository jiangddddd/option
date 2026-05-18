import type { ReactNode } from "react";
import type { RiskLevel } from "../types";

export function Card({ children, className = "" }: { children: ReactNode; className?: string }) {
  return (
    <section className={`rounded-2xl border border-slate-800/90 bg-slate-950/70 p-5 shadow-xl shadow-black/20 ${className}`}>
      {children}
    </section>
  );
}

export function Badge({ children, tone = "neutral" }: { children: ReactNode; tone?: "neutral" | "good" | "warn" | "bad" | RiskLevel }) {
  const styles: Record<string, string> = {
    neutral: "border-slate-700 bg-slate-800/70 text-slate-200",
    good: "border-emerald-500/30 bg-emerald-500/10 text-emerald-300",
    warn: "border-amber-500/30 bg-amber-500/10 text-amber-300",
    bad: "border-rose-500/30 bg-rose-500/10 text-rose-300",
    低: "border-emerald-500/30 bg-emerald-500/10 text-emerald-300",
    中: "border-amber-500/30 bg-amber-500/10 text-amber-300",
    高: "border-rose-500/30 bg-rose-500/10 text-rose-300",
  };
  return <span className={`inline-flex items-center rounded-full border px-2.5 py-1 text-xs font-medium ${styles[tone]}`}>{children}</span>;
}

export function Loading() {
  return <div className="rounded-2xl border border-slate-800 bg-slate-950/60 p-8 text-center text-slate-400">Loading market data...</div>;
}

export function ErrorState({ error }: { error: string }) {
  return <div className="rounded-2xl border border-rose-500/30 bg-rose-500/10 p-5 text-rose-200">{error}</div>;
}

export function EmptyState({ text }: { text: string }) {
  return <div className="rounded-2xl border border-dashed border-slate-700 p-8 text-center text-slate-500">{text}</div>;
}

export function formatCurrency(value?: number) {
  if (value === undefined || Number.isNaN(value)) return "-";
  return new Intl.NumberFormat("en-US", { style: "currency", currency: "USD", maximumFractionDigits: 0 }).format(value);
}

export function formatPct(value?: number) {
  if (value === undefined || Number.isNaN(value)) return "-";
  return `${value.toFixed(1)}%`;
}
