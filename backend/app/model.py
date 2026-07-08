"""
Predictive layer (thesis Section 3.5). Uses LightGBM when available, which is
the reference implementation used throughout the thesis; falls back
automatically to scikit-learn's HistGradientBoostingRegressor (an equivalent
histogram-based gradient boosting algorithm) if LightGBM is not installed, so
this module runs in restricted environments without changing the API surface.

Install `lightgbm` (see requirements.txt) to use the reference model.
"""
from __future__ import annotations

import json
from dataclasses import dataclass
from typing import Optional

import joblib
import numpy as np
import pandas as pd
from sklearn.metrics import mean_absolute_error, mean_squared_error

from . import config
from .data import FEATURE_COLUMNS, TARGET_COLUMN, engineer_features, generate_dataset

try:
    import lightgbm as lgb

    _HAS_LIGHTGBM = True
except ImportError:
    from sklearn.ensemble import HistGradientBoostingRegressor

    _HAS_LIGHTGBM = False


@dataclass
class TrainResult:
    rmse: float
    mae: float
    n_train: int
    n_test: int
    backend: str


def _make_model():
    if _HAS_LIGHTGBM:
        return lgb.LGBMRegressor(
            n_estimators=400,
            max_depth=6,
            learning_rate=0.05,
            num_leaves=31,
            reg_lambda=1.0,
            random_state=42,
        )
    return HistGradientBoostingRegressor(
        max_depth=6,
        learning_rate=0.05,
        max_iter=400,
        l2_regularization=1.0,
        random_state=42,
    )


def train_and_save() -> TrainResult:
    raw = generate_dataset()
    df = engineer_features(raw)
    df.to_csv(config.DATASET_PATH, index=False)

    df = df.sort_values("date")
    cutoff = df["date"].quantile(0.85)  # chronological split, mirrors thesis Section 3.3
    train_df = df[df["date"] <= cutoff]
    test_df = df[df["date"] > cutoff]

    X_train, y_train = train_df[FEATURE_COLUMNS], train_df[TARGET_COLUMN]
    X_test, y_test = test_df[FEATURE_COLUMNS], test_df[TARGET_COLUMN]

    model = _make_model()
    model.fit(X_train, y_train)

    preds = np.maximum(0, model.predict(X_test))
    rmse = float(np.sqrt(mean_squared_error(y_test, preds)))
    mae = float(mean_absolute_error(y_test, preds))

    joblib.dump(model, config.MODEL_PATH)

    result = TrainResult(
        rmse=rmse,
        mae=mae,
        n_train=len(train_df),
        n_test=len(test_df),
        backend="lightgbm" if _HAS_LIGHTGBM else "sklearn-hist-gbm",
    )
    with open(config.ARTIFACTS_DIR / "train_result.json", "w") as f:
        json.dump(result.__dict__, f, indent=2)
    return result


def load_model():
    return joblib.load(config.MODEL_PATH)


def load_dataset() -> pd.DataFrame:
    df = pd.read_csv(config.DATASET_PATH)
    df["date"] = pd.to_datetime(df["date"])
    return df


def backend_name() -> str:
    return "lightgbm" if _HAS_LIGHTGBM else "sklearn-hist-gbm"
