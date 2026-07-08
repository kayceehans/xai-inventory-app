"use client";

import { Bar, BarChart, CartesianGrid, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import { GlobalImportanceItem } from "@/lib/api";

interface GlobalImportanceChartProps {
  importances: GlobalImportanceItem[];
}

const FEATURE_LABELS: Record<string, string> = {
  day_of_week: "Day of week",
  week_of_year: "Week of year",
  month: "Month",
  is_promo: "On promotion",
  is_holiday_period: "Holiday period",
  unit_price: "Unit price",
  price_discount_pct: "Price discount %",
  lag_7_avg: "7-day avg demand",
  lag_28_avg: "28-day avg demand",
  lag_90_avg: "90-day avg demand",
  lag_7_std: "7-day demand volatility",
  category_encoded: "Category baseline",
  region_encoded: "Region baseline",
};

export default function GlobalImportanceChart({ importances }: GlobalImportanceChartProps) {
  const data = importances
    .slice(0, 8)
    .map((i) => ({ name: FEATURE_LABELS[i.feature] ?? i.feature, importance: Math.round(i.importance * 100) / 100 }))
    .sort((a, b) => a.importance - b.importance);

  return (
    <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm">
      <h2 className="mb-1 text-sm font-semibold text-slate-900">Global feature importance</h2>
      <p className="mb-4 text-xs text-slate-500">Average impact on predicted demand across all products and stores.</p>
      <ResponsiveContainer width="100%" height={280}>
        <BarChart data={data} layout="vertical" margin={{ top: 5, right: 30, left: 10, bottom: 0 }}>
          <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
          <XAxis type="number" tick={{ fontSize: 11, fill: "#64748b" }} />
          <YAxis dataKey="name" type="category" width={150} tick={{ fontSize: 11, fill: "#334155" }} />
          <Tooltip contentStyle={{ fontSize: 12, borderRadius: 8 }} />
          <Bar dataKey="importance" fill="#0ea5e9" radius={[4, 4, 4, 4]} />
        </BarChart>
      </ResponsiveContainer>
    </div>
  );
}
