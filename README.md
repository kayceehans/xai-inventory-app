# XAI Inventory Management — Full-Stack Demo

This is a working implementation of the framework described in the thesis
("Development of an Explainable Artificial Intelligence (XAI) Model for
Inventory Management"): a gradient-boosting demand forecaster with an
integrated SHAP explainability layer (Python/FastAPI), served through an
authenticated Next.js dashboard.

```
xai-inventory-app/
  backend/     Python/FastAPI API — model training, forecasting, SHAP explanations, auth
  frontend/    Next.js dashboard — login, KPIs, forecast charts, explanation charts
```

## Quick start

**1. Start the backend**

```bash
cd backend
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python train.py          # generates data + trains the model (~30s)
uvicorn app.main:app --reload --port 8000
```

**2. Start the frontend** (in a second terminal)

```bash
cd frontend
npm install
cp .env.local.example .env.local
npm run dev
```

**3. Open the app**

Visit `http://localhost:3000`, sign in with:

```
username: admin
password: inventory123
```

## What it demonstrates

- **Predictive layer:** LightGBM (falls back to scikit-learn's
  `HistGradientBoostingRegressor` if LightGBM isn't installed) trained on a
  synthetic but realistic SKU x Store x Day retail dataset with seasonality,
  promotions, and holiday effects — mirroring thesis Section 3.2/3.5.
- **Explainability layer:** SHAP `TreeExplainer` (falls back to a permutation-
  based local attribution method if `shap` isn't installed) producing both
  local, per-prediction explanations and aggregated global feature
  importance — mirroring thesis Section 3.4/3.6.
- **Joint evaluation:** the `/api/kpis` endpoint reports RMSE/MAE alongside
  which explainer backend is active, directly reflecting the joint
  predictive-and-explanatory evaluation philosophy from thesis Section 3.7.
- **Basic auth:** username/password login issuing a signed session token,
  gating all API and dashboard routes.

## Fallback behavior (important)

To keep the app runnable even without every dependency installed, both the
model and the explainer auto-detect their preferred library and gracefully
fall back to a scikit-learn/stdlib equivalent if it's missing. **Install
`lightgbm` and `shap` from `backend/requirements.txt` to run the exact
architecture described in the thesis.** The dashboard's "Explainer" KPI card
shows which backend is active (green = SHAP, amber = fallback) so this is
always visible.

## Next steps / extension ideas

- Swap the synthetic dataset in `backend/app/data.py` for a real, de-identified
  transactional export.
- Add a "what-if" panel using counterfactual explanations (see thesis Section
  5.5's future work).
- Persist the user store in a real database instead of the in-memory demo user.
- Add automated tests (`pytest` for the backend, Playwright/Jest for the frontend).
