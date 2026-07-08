import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
ARTIFACTS_DIR = BASE_DIR / "artifacts"
ARTIFACTS_DIR.mkdir(exist_ok=True)

# In production, set this via an environment variable and never commit it.
SECRET_KEY = os.environ.get("XAI_APP_SECRET_KEY", "dev-secret-change-me-before-deploying")
TOKEN_TTL_SECONDS = int(os.environ.get("XAI_APP_TOKEN_TTL", str(60 * 60 * 8)))  # 8 hours

CORS_ORIGINS = os.environ.get("XAI_APP_CORS_ORIGINS", "http://localhost:3000").split(",")

MODEL_PATH = ARTIFACTS_DIR / "model.joblib"
ENCODERS_PATH = ARTIFACTS_DIR / "encoders.joblib"
DATASET_PATH = ARTIFACTS_DIR / "dataset.csv"
GLOBAL_SHAP_PATH = ARTIFACTS_DIR / "global_shap.json"
