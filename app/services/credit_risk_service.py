"""Credit Risk Service Layer for FinPulse.

Manages model lifecycle, loads persisted LightGBM model artifact,
and executes credit risk evaluations with SHAP attributions.
"""

from pathlib import Path
from app.risk.credit.model import LightGBMCreditModel
from app.schemas.base import DataProvenance
from app.schemas.credit_risk import (
    CreditFeatures,
    CreditRiskEvaluation,
    ModelEvaluationMetrics,
)

MODEL_PATH = Path("data/models/credit_lgbm.joblib")
_model_instance: LightGBMCreditModel | None = None


def get_credit_model() -> LightGBMCreditModel:
    """Retrieve singleton loaded model, initializing or loading from disk as needed."""
    global _model_instance
    if _model_instance is None:
        model = LightGBMCreditModel()
        if MODEL_PATH.exists():
            model.load(MODEL_PATH)
        else:
            # If artifact not found, run quick training on synthetic data
            from scripts.generate_synthetic_credit_data import generate_synthetic_credit_dataset
            from app.risk.credit.pipeline import CREDIT_FEATURE_NAMES

            df = generate_synthetic_credit_dataset(n_samples=2_000, random_seed=42)
            model.train(df[CREDIT_FEATURE_NAMES], df["default_label"])
            MODEL_PATH.parent.mkdir(parents=True, exist_ok=True)
            model.save(MODEL_PATH)
        _model_instance = model
    return _model_instance


def evaluate_credit_risk(
    features: CreditFeatures,
    provenance: DataProvenance = DataProvenance.REAL,
) -> CreditRiskEvaluation:
    """Run LightGBM inference and extract TreeSHAP attributions."""
    model = get_credit_model()
    return model.predict(features, provenance=provenance)


def get_model_evaluation_metrics() -> ModelEvaluationMetrics:
    """Evaluate current model against synthetic test benchmark."""
    model = get_credit_model()
    from scripts.generate_synthetic_credit_data import generate_synthetic_credit_dataset
    from app.risk.credit.pipeline import CREDIT_FEATURE_NAMES

    # Test evaluation on 1,000 synthetic benchmark samples
    df_test = generate_synthetic_credit_dataset(n_samples=1_000, random_seed=123)
    return model.evaluate(
        df_test[CREDIT_FEATURE_NAMES],
        df_test["default_label"],
        data_label="SYNTHETIC_BENCHMARK_EVALUATION",
    )
