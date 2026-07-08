"""
Explainability layer (thesis Section 3.6). Uses SHAP's TreeExplainer, which
works uniformly across LightGBM and sklearn tree-ensemble models, to compute
exact local and aggregated global feature attributions. Falls back to a
lightweight permutation-based local attribution if the `shap` package is not
installed, so the API keeps working in restricted environments -- install
`shap` (see requirements.txt) to use the reference explainer.
"""
from __future__ import annotations

from typing import Dict, List

import numpy as np
import pandas as pd

from .data import FEATURE_COLUMNS

try:
    import shap

    _HAS_SHAP = True
except ImportError:
    _HAS_SHAP = False


class Explainer:
    def __init__(self, model, background: pd.DataFrame):
        self.model = model
        self.background = background[FEATURE_COLUMNS]
        self._feature_medians = self.background.median()

        if _HAS_SHAP:
            self._shap_explainer = shap.TreeExplainer(model)
        else:
            self._shap_explainer = None

    @property
    def backend(self) -> str:
        return "shap" if _HAS_SHAP else "permutation-fallback"

    def explain_instance(self, row: pd.Series) -> List[Dict]:
        x = row[FEATURE_COLUMNS].to_frame().T.astype(self.background.dtypes.to_dict())

        if _HAS_SHAP:
            values = self._shap_explainer.shap_values(x)
            values = np.asarray(values).reshape(-1)
        else:
            values = self._permutation_local_attribution(x)

        contributions = [
            {"feature": feat, "value": float(x[feat].iloc[0]), "contribution": float(val)}
            for feat, val in zip(FEATURE_COLUMNS, values)
        ]
        contributions.sort(key=lambda c: abs(c["contribution"]), reverse=True)
        return contributions

    def _permutation_local_attribution(self, x: pd.DataFrame) -> np.ndarray:
        """Poor-man's local attribution used only when SHAP isn't installed:
        for each feature, measures the change in prediction when that single
        feature is reset to its background median, holding all others fixed."""
        base_pred = self.model.predict(x)[0]
        contributions = np.zeros(len(FEATURE_COLUMNS))
        for i, feat in enumerate(FEATURE_COLUMNS):
            x_perturbed = x.copy()
            x_perturbed[feat] = self._feature_medians[feat]
            perturbed_pred = self.model.predict(x_perturbed)[0]
            contributions[i] = base_pred - perturbed_pred
        return contributions

    def global_importance(self, sample: pd.DataFrame, max_rows: int = 2000) -> List[Dict]:
        sample = sample[FEATURE_COLUMNS].sample(min(max_rows, len(sample)), random_state=42)

        if _HAS_SHAP:
            values = np.abs(self._shap_explainer.shap_values(sample)).mean(axis=0)
        else:
            values = np.zeros(len(FEATURE_COLUMNS))
            base_preds = self.model.predict(sample)
            for i, feat in enumerate(FEATURE_COLUMNS):
                perturbed = sample.copy()
                perturbed[feat] = self._feature_medians[feat]
                perturbed_preds = self.model.predict(perturbed)
                values[i] = np.abs(base_preds - perturbed_preds).mean()

        importances = [
            {"feature": feat, "importance": float(val)} for feat, val in zip(FEATURE_COLUMNS, values)
        ]
        importances.sort(key=lambda c: c["importance"], reverse=True)
        return importances
