"use client";

import { useAuth } from "@/lib/auth";

export default function Navbar() {
  const { displayName, logout } = useAuth();

  return (
    <header className="flex items-center justify-between border-b border-slate-200 bg-white px-6 py-4">
      <div className="flex items-center gap-3">
        <div className="flex h-9 w-9 items-center justify-center rounded-lg bg-brand-600 font-bold text-white">
          X
        </div>
        <div>
          <h1 className="text-sm font-semibold text-slate-900">XAI Inventory Management</h1>
          <p className="text-xs text-slate-500">Explainable demand forecasting &amp; reorder decisions</p>
        </div>
      </div>
      <div className="flex items-center gap-4">
        <span className="text-sm text-slate-600">{displayName}</span>
        <button
          onClick={logout}
          className="rounded-lg border border-slate-300 px-3 py-1.5 text-sm text-slate-700 transition hover:bg-slate-50"
        >
          Sign out
        </button>
      </div>
    </header>
  );
}
