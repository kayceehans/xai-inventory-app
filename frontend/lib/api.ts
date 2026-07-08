const API_BASE_URL = process.env.NEXT_PUBLIC_API_BASE_URL || "http://localhost:8000";

export class ApiError extends Error {
  status: number;
  constructor(message: string, status: number) {
    super(message);
    this.status = status;
  }
}

function getToken(): string | null {
  if (typeof window === "undefined") return null;
  return window.localStorage.getItem("xai_token");
}

async function request<T>(path: string, options: RequestInit = {}): Promise<T> {
  const token = getToken();
  const headers: Record<string, string> = {
    "Content-Type": "application/json",
    ...(options.headers as Record<string, string>),
  };
  if (token) headers["Authorization"] = `Bearer ${token}`;

  const res = await fetch(`${API_BASE_URL}${path}`, { ...options, headers });

  if (!res.ok) {
    let detail = res.statusText;
    try {
      const body = await res.json();
      detail = body.detail || detail;
    } catch {
      /* ignore parse errors */
    }
    throw new ApiError(detail, res.status);
  }
  return res.json() as Promise<T>;
}

// ---- types mirroring backend/app/schemas.py --------------------------------
export interface LoginResponse {
  access_token: string;
  token_type: string;
  display_name: string;
}

export interface Product {
  sku: string;
  product_name: string;
  category: string;
  store: string;
  region: string;
}

export interface Kpi {
  rmse: number;
  mae: number;
  n_train: number;
  n_test: number;
  model_backend: string;
  explainer_backend: string;
  sku_count: number;
  store_count: number;
}

export interface ForecastPoint {
  date: string;
  actual: number | null;
  predicted: number;
}

export interface Forecast {
  sku: string;
  store: string;
  product_name: string;
  reorder_point: number;
  safety_stock: number;
  history: ForecastPoint[];
}

export interface FeatureContribution {
  feature: string;
  value: number;
  contribution: number;
}

export interface Explanation {
  sku: string;
  store: string;
  date: string;
  predicted_units: number;
  base_value: number;
  contributions: FeatureContribution[];
  explainer_backend: string;
}

export interface GlobalImportanceItem {
  feature: string;
  importance: number;
}

export interface GlobalExplanation {
  importances: GlobalImportanceItem[];
  explainer_backend: string;
}

// ---- API functions ----------------------------------------------------
export const api = {
  login: (username: string, password: string) =>
    request<LoginResponse>("/auth/login", {
      method: "POST",
      body: JSON.stringify({ username, password }),
    }),
  me: () => request<{ username: string; display_name: string }>("/auth/me"),
  products: () => request<Product[]>("/api/products"),
  kpis: () => request<Kpi>("/api/kpis"),
  forecast: (sku: string, store: string) =>
    request<Forecast>(`/api/forecast/${encodeURIComponent(sku)}/${encodeURIComponent(store)}`),
  explain: (sku: string, store: string) =>
    request<Explanation>(`/api/explain/${encodeURIComponent(sku)}/${encodeURIComponent(store)}`),
  explainGlobal: () => request<GlobalExplanation>("/api/explain/global"),
};
