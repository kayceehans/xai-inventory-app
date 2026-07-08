interface KpiCardProps {
  label: string;
  value: string;
  sublabel?: string;
  accent?: "default" | "good" | "warn";
}

const accentClasses: Record<string, string> = {
  default: "text-slate-900",
  good: "text-emerald-600",
  warn: "text-amber-600",
};

export default function KpiCard({ label, value, sublabel, accent = "default" }: KpiCardProps) {
  return (
    <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm">
      <p className="text-xs font-medium uppercase tracking-wide text-slate-500">{label}</p>
      <p className={`mt-2 text-2xl font-semibold ${accentClasses[accent]}`}>{value}</p>
      {sublabel && <p className="mt-1 text-xs text-slate-400">{sublabel}</p>}
    </div>
  );
}
