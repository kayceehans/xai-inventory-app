# XAI Inventory Management — Backend

Python/FastAPI implementation of the framework described in Chapter 3 of the
thesis: a gradient-boosting demand forecaster paired with a SHAP-based
explainability layer, served behind a small authenticated REST API.

## Setup

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

## Train the model

```bash
python train.py
```

This generates the synthetic dataset, trains the model, and writes artifacts
(`dataset.csv`, `model.joblib`, `train_result.json`) to `./artifacts`. Re-run
any time you want to regenerate/retrain.

> The code automatically uses **LightGBM** and **SHAP** when installed
> (matching the thesis methodology exactly). If either package is missing
> it transparently falls back to scikit-learn's `HistGradientBoostingRegressor`
> and a permutation-based local attribution method, so the app still runs
> end-to-end without those two packages — useful for quick local testing.

## Run the API

```bash
uvicorn app.main:app --reload --port 8000
```

The API will be available at `http://localhost:8000`, with interactive docs
at `http://localhost:8000/docs`.

## Demo login

```
username: admin
password: inventory123
```

Change this in `app/auth.py` before using this anywhere beyond a local demo.

## Key endpoints

| Method | Path | Description |
|---|---|---|
| POST | `/auth/login` | Exchange username/password for a bearer token |
| GET | `/auth/me` | Current user info (requires bearer token) |
| GET | `/api/products` | List all SKU x Store combinations |
| GET | `/api/kpis` | Model RMSE/MAE and backend info |
| GET | `/api/forecast/{sku}/{store}` | Recent actual vs. predicted demand + reorder point |
| GET | `/api/explain/{sku}/{store}` | Local SHAP explanation for the latest prediction |
| GET | `/api/explain/global` | Aggregated global feature importance |

All `/api/*` and `/auth/me` routes require an `Authorization: Bearer <token>`
header obtained from `/auth/login`.

## Notes on production hardening

This is a demo/teaching implementation. Before any real deployment:
- Replace the in-memory user store and hand-rolled token signing in
  `app/auth.py` with a real user database and a vetted auth library.
- Move `SECRET_KEY` to a proper secrets manager.
- Add rate limiting and HTTPS termination.
- Replace the synthetic dataset in `app/data.py` with your real, de-identified
  transactional data source.
