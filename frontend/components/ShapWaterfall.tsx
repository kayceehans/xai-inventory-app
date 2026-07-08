"use client";

import { Bar, BarChart, CartesianGrid, Cell, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import { FeatureContribution } from "@/lib/api";

interface ShapWaterfallProps {
  contributions: FeatureContribution[];
  predictedUnits: number;
  baseValue: number;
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

export default function ShapWaterfall({ contributions, predictedUnits, baseValue }: ShapWaterfallProps) {
  const data = contributions
    .slice(0, 8)
    .map((c) => ({
      name: FEATURE_LABELS[c.feature] ?? c.feature,
      contribution: Math.round(c.contribution * 100) / 100,
      rawValue: c.value,
    }))
    .sort((a, b) => a.contribution - b.contribution);

  return (
    <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm">
      <div className="mb-1 flex items-baseline justify-between">
        <h2 className="text-sm font-semibold text-slate-900">Why this prediction? (feature attribution)</h2>
        <span className="text-xs text-slate-400">baseline: {baseValue.toFixed(1)} units</span>
      </div>
      <p className="mb-4 text-xs text-slate-500">
        Predicted demand: <span className="font-semibold text-slate-800">{predictedUnits.toFixed(1)} units</span> —
        bars show how much each factor pushed the forecast above (blue) or below (red) the average.
      </p>
      <ResponsiveContainer width="100%" height={300}>
        <BarChart data={data} layout="vertical" margin={{ top: 5, right: 30, left: 10, bottom: 0 }}>
          <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
          <XAxis type="number" tick={{ fontSize: 11, fill: "#64748b" }} />
          <YAxis dataKey="name" type="category" width={150} tick={{ fontSize: 11, fill: "#334155" }} />
          <Tooltip
            formatter={(value: number) => [`${value > 0 ? "+" : ""}${value} units`, "Contribution"]}
            contentStyle={{ fontSize: 12, borderRadius: 8 }}
          />
          <Bar dataKey="contribution" radius={[4, 4, 4, 4]}>
            {data.map((entry, index) => (
              <Cell key={index} fill={entry.contribution >= 0 ? "#2563eb" : "#dc2626"} />
            ))}
          </Bar>
        </BarChart>
      </ResponsiveContainer>
    </div>
  );
}
