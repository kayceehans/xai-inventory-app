from typing import List, Optional

from pydantic import BaseModel


class LoginRequest(BaseModel):
    username: str
    password: str


class LoginResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    display_name: str


class MeResponse(BaseModel):
    username: str
    display_name: str


class ProductOut(BaseModel):
    sku: str
    product_name: str
    category: str
    store: str
    region: str


class KpiOut(BaseModel):
    rmse: float
    mae: float
    n_train: int
    n_test: int
    model_backend: str
    explainer_backend: str
    sku_count: int
    store_count: int


class ForecastPoint(BaseModel):
    date: str
    actual: Optional[float] = None
    predicted: float


class ForecastOut(BaseModel):
    sku: str
    store: str
    product_name: str
    reorder_point: float
    safety_stock: float
    history: List[ForecastPoint]


class FeatureContribution(BaseModel):
    feature: str
    value: float
    contribution: float


class ExplanationOut(BaseModel):
    sku: str
    store: str
    date: str
    predicted_units: float
    base_value: float
    contributions: List[FeatureContribution]
    explainer_backend: str


class GlobalImportanceItem(BaseModel):
    feature: str
    importance: float


class GlobalExplanationOut(BaseModel):
    importances: List[GlobalImportanceItem]
    explainer_backend: str
