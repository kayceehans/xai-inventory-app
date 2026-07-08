"use client";

import {
  CartesianGrid,
  Legend,
  Line,
  LineChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import { ForecastPoint } from "@/lib/api";

interface ForecastChartProps {
  history: ForecastPoint[];
}

export default function ForecastChart({ history }: ForecastChartProps) {
  const data = history.map((h) => ({
    date: h.date.slice(5), // MM-DD for compact axis labels
    Actual: h.actual,
    Predicted: Math.round(h.predicted * 10) / 10,
  }));

  return (
    <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm">
      <h2 className="mb-4 text-sm font-semibold text-slate-900">Actual vs. Predicted Demand (last 60 days)</h2>
      <ResponsiveContainer width="100%" height={280}>
        <LineChart data={data} margin={{ top: 5, right: 20, left: -10, bottom: 0 }}>
          <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
          <XAxis dataKey="date" tick={{ fontSize: 11, fill: "#64748b" }} interval={6} />
          <YAxis tick={{ fontSize: 11, fill: "#64748b" }} />
          <Tooltip contentStyle={{ fontSize: 12, borderRadius: 8 }} />
          <Legend wrapperStyle={{ fontSize: 12 }} />
          <Line type="monotone" dataKey="Actual" stroke="#0f172a" strokeWidth={2} dot={false} />
          <Line type="monotone" dataKey="Predicted" stroke="#2563eb" strokeWidth={2} strokeDasharray="4 3" dot={false} />
        </LineChart>
      </ResponsiveContainer>
    </div>
  );
}
