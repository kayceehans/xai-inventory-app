from __future__ import annotations

import json
from datetime import datetime

import numpy as np
import pandas as pd
from fastapi import Depends, FastAPI, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from . import auth, config, model as model_module
from .data import FEATURE_COLUMNS
from .explain import Explainer
from .schemas import (
    ExplanationOut,
    FeatureContribution,
    ForecastOut,
    ForecastPoint,
    GlobalExplanationOut,
    GlobalImportanceItem,
    KpiOut,
    LoginRequest,
    LoginResponse,
    MeResponse,
    ProductOut,
)

app = FastAPI(title="XAI Inventory Management API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=config.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

security = HTTPBearer()

# --- lazily-loaded, process-wide state (train once, serve many requests) ---
_state = {"model": None, "dataset": None, "explainer": None}


def _ensure_loaded():
    if _state["model"] is None:
        if not config.MODEL_PATH.exists():
            model_module.train_and_save()
        _state["model"] = model_module.load_model()
        _state["dataset"] = model_module.load_dataset()
        _state["explainer"] = Explainer(_state["model"], _state["dataset"])


def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)) -> str:
    try:
        payload = auth.verify_token(credentials.credentials)
    except auth.InvalidTokenError:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid or expired token")
    return payload["sub"]


@app.on_event("startup")
def on_startup():
    _ensure_loaded()


# --- auth --------------------------------------------------------------
@app.post("/auth/login", response_model=LoginResponse)
def login(body: LoginRequest):
    if not auth.verify_credentials(body.username, body.password):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid username or password")
    token = auth.create_token(body.username)
    return LoginResponse(access_token=token, display_name=auth.get_display_name(body.username))


@app.get("/auth/me", response_model=MeResponse)
def me(username: str = Depends(get_current_user)):
    return MeResponse(username=username, display_name=auth.get_display_name(username))


# --- products ------------------------------------------------------------
@app.get("/api/products", response_model=list[ProductOut])
def list_products(username: str = Depends(get_current_user)):
    _ensure_loaded()
    df = _state["dataset"]
    products = (
        df[["sku", "product_name", "category", "store", "region"]]
        .drop_duplicates()
        .sort_values(["sku", "store"])
    )
    return [ProductOut(**row) for row in products.to_dict(orient="records")]


# --- KPIs ------------------------------------------------------------------
@app.get("/api/kpis", response_model=KpiOut)
def kpis(username: str = Depends(get_current_user)):
    _ensure_loaded()
    with open(config.ARTIFACTS_DIR / "train_result.json") as f:
        train_result = json.load(f)
    df = _state["dataset"]
    return KpiOut(
        rmse=train_result["rmse"],
        mae=train_result["mae"],
        n_train=train_result["n_train"],
        n_test=train_result["n_test"],
        model_backend=train_result["backend"],
        explainer_backend=_state["explainer"].backend,
        sku_count=df["sku"].nunique(),
        store_count=df["store"].nunique(),
    )


# --- forecast ----------------------------------------------------------
@app.get("/api/forecast/{sku}/{store}", response_model=ForecastOut)
def forecast(sku: str, store: str, username: str = Depends(get_current_user)):
    _ensure_loaded()
    df = _state["dataset"]
    subset = df[(df["sku"] == sku) & (df["store"] == store)].sort_values("date")
    if subset.empty:
        raise HTTPException(status_code=404, detail="SKU/store combination not found")

    model = _state["model"]
    recent = subset.tail(60).copy()
    preds = np.maximum(0, model.predict(recent[FEATURE_COLUMNS]))

    history = [
        ForecastPoint(date=row.date.strftime("%Y-%m-%d"), actual=float(row.units_sold), predicted=float(pred))
        for row, pred in zip(recent.itertuples(), preds)
    ]

    # simple safety-stock / reorder-point heuristic from the forecast distribution,
    # consistent with the (Q, R) framing referenced in thesis Section 2.0
    lead_time_days = 7
    z_score = 1.65  # ~95% service level
    demand_std = float(recent["units_sold"].std(ddof=0))
    forecast_daily = float(np.mean(preds[-7:]))
    safety_stock = z_score * demand_std * np.sqrt(lead_time_days)
    reorder_point = forecast_daily * lead_time_days + safety_stock

    return ForecastOut(
        sku=sku,
        store=store,
        product_name=str(subset["product_name"].iloc[0]),
        reorder_point=round(reorder_point, 1),
        safety_stock=round(safety_stock, 1),
        history=history,
    )


# --- explainability --------------------------------------------------------
@app.get("/api/explain/{sku}/{store}", response_model=ExplanationOut)
def explain(sku: str, store: str, username: str = Depends(get_current_user)):
    _ensure_loaded()
    df = _state["dataset"]
    subset = df[(df["sku"] == sku) & (df["store"] == store)].sort_values("date")
    if subset.empty:
        raise HTTPException(status_code=404, detail="SKU/store combination not found")

    latest_row = subset.iloc[-1]
    explainer = _state["explainer"]
    model = _state["model"]

    contributions = explainer.explain_instance(latest_row)
    predicted = float(np.maximum(0, model.predict(latest_row[FEATURE_COLUMNS].to_frame().T)[0]))
    base_value = float(_state["dataset"]["units_sold"].mean())

    return ExplanationOut(
        sku=sku,
        store=store,
        date=latest_row["date"].strftime("%Y-%m-%d"),
        predicted_units=predicted,
        base_value=base_value,
        contributions=[FeatureContribution(**c) for c in contributions],
        explainer_backend=explainer.backend,
    )


@app.get("/api/explain/global", response_model=GlobalExplanationOut)
def explain_global(username: str = Depends(get_current_user)):
    _ensure_loaded()
    explainer = _state["explainer"]
    importances = explainer.global_importance(_state["dataset"])
    return GlobalExplanationOut(importances=[GlobalImportanceItem(**i) for i in importances], explainer_backend=explainer.backend)


@app.get("/health")
def health():
    return {"status": "ok", "time": datetime.utcnow().isoformat()}
