"""Run this once before starting the API: `python train.py`
Generates the synthetic dataset, trains the predictive model, and saves all
artifacts to ./artifacts (dataset, model, training metrics).
"""
from app.model import train_and_save, backend_name

if __name__ == "__main__":
    print(f"Training predictive model using backend: {backend_name()}")
    result = train_and_save()
    print("Training complete.")
    print(f"  RMSE: {result.rmse:.3f}")
    print(f"  MAE:  {result.mae:.3f}")
    print(f"  Train rows: {result.n_train} | Test rows: {result.n_test}")
    print("Artifacts saved to ./artifacts")
