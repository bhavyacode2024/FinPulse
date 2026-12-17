"""TreeSHAP local feature attribution and explainability for credit risk."""

import shap
from app.schemas.credit_risk import ShapFeatureAttribution

__all__ = [
    "ShapFeatureAttribution",
    "TreeExplainer",
]

TreeExplainer = shap.TreeExplainer
