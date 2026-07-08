# XAI Inventory Management — Frontend

Next.js 14 (App Router) + TypeScript + Tailwind CSS dashboard that consumes
the Python backend's forecasting and explainability API.

## Setup

```bash
cd frontend
npm install
cp .env.local.example .env.local   # adjust NEXT_PUBLIC_API_BASE_URL if needed
npm run dev
```

Open `http://localhost:3000`. Make sure the backend (see `../backend/README.md`)
is running first, at the URL configured in `.env.local`.

## Structure

```
app/
  login/page.tsx        Login screen (calls POST /auth/login)
  dashboard/page.tsx     Main dashboard: KPIs, product selector, forecast &
                         explanation charts
  layout.tsx             Root layout + AuthProvider
components/
  Navbar.tsx
  KpiCard.tsx
  ProductSelector.tsx
  ForecastChart.tsx       Actual vs. predicted demand line chart
  ShapWaterfall.tsx       Local SHAP feature-attribution bar chart
  GlobalImportanceChart.tsx
lib/
  api.ts                  Typed fetch wrapper (attaches bearer token)
  auth.tsx                Client-side auth context (token in localStorage)
```

## Notes

- Auth state is a simple bearer token stored in `localStorage` for this demo.
  For production, move to httpOnly cookies + server-side session handling.
- All chart components use [Recharts](https://recharts.org/), already listed
  in `package.json`.
