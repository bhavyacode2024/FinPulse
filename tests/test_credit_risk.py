"""Unit tests for LightGBM Credit Risk Model and TreeSHAP Explainability (Phase 6).

Verifies:
1. Feature preprocessing and matrix alignment
2. LightGBM training and classification benchmarks (ROC-AUC, F1, Confusion Matrix)
3. Model serialization (save / load)
4. Inference outputs: calibrated default probability in [0, 1], credit score in [300, 850]
5. TreeSHAP feature attributions, top drivers, and mitigators
6. Invariant guardrail: score within valid probability domain
7. FastAPI endpoints: POST /risk/credit/evaluate and GET /risk/credit/metrics
"""

from pathlib import Path
import numpy as np
import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.risk.credit.model import LightGBMCreditModel, probability_to_credit_rating
from app.risk.credit.pipeline import CREDIT_FEATURE_NAMES, CreditFeaturePreprocessor
from app.schemas.base import DataProvenance, ValidationResult
from app.schemas.credit_risk import (
    CreditFeatures,
    CreditRiskEvaluation,
    ShapFeatureAttribution,
)
from scripts.generate_synthetic_credit_data import generate_synthetic_credit_dataset


@pytest.fixture(scope="module")
def trained_credit_model(tmp_path_factory) -> LightGBMCreditModel:
    """Fixture providing a trained model instance for fast unit test execution."""
    df = generate_synthetic_credit_dataset(n_samples=1_500, random_seed=42)
    model = LightGBMCreditModel(random_state=42)
    model.train(df[CREDIT_FEATURE_NAMES], df["default_label"], n_estimators=50, max_depth=3)
    return model


# ---------- 1. Preprocessor Tests ----------

def test_feature_preprocessor_shape_and_alignment():
    preprocessor = CreditFeaturePreprocessor()
    features = CreditFeatures(
        debt_to_equity=1.89,
        current_ratio=1.45,
        interest_coverage=3.20,
        operating_margin=0.18,
        total_assets_m=12_450.0,
        tx_velocity_30m=8.0,
        utility_bill_punctuality=0.92,
        credit_inquiries_last_6m=1,
    )

    df = preprocessor.to_dataframe(features)
    assert df.shape == (1, 8)
    assert list(df.columns) == CREDIT_FEATURE_NAMES
    assert df.iloc[0]["debt_to_equity"] == 1.89


# ---------- 2. Rating & Score Mapping Tests ----------

def test_credit_rating_and_score_mapping():
    score_low, tier_low, cat_low = probability_to_credit_rating(0.01)
    assert tier_low == "AAA"
    assert cat_low == "Low"
    assert score_low > 800

    score_med, tier_med, cat_med = probability_to_credit_rating(0.18)
    assert tier_med == "BB"
    assert cat_med == "Medium"

    score_high, tier_high, cat_high = probability_to_credit_rating(0.75)
    assert tier_high == "D"
    assert cat_high == "Critical"
    assert score_high < 500


# ---------- 3. Training & Evaluation Benchmarks ----------

def test_model_training_and_evaluation(trained_credit_model):
    test_df = generate_synthetic_credit_dataset(n_samples=500, random_seed=99)
    metrics = trained_credit_model.evaluate(
        test_df[CREDIT_FEATURE_NAMES],
        test_df["default_label"],
    )

    assert 0.0 <= metrics.accuracy <= 1.0
    assert 0.0 <= metrics.f1_score <= 1.0
    assert metrics.roc_auc > 0.65  # LightGBM learns significant signal on synthetic credit features
    assert metrics.num_samples == 500
    assert metrics.confusion_matrix.true_negative >= 0
    assert metrics.confusion_matrix.true_positive >= 0


# ---------- 4. Inference & TreeSHAP Explainability ----------

def test_model_predict_and_shap_attributions(trained_credit_model):
    features = CreditFeatures(
        debt_to_equity=2.50,
        current_ratio=0.85,
        interest_coverage=1.10,
        operating_margin=-0.05,
        total_assets_m=500.0,
        tx_velocity_30m=25.0,
        utility_bill_punctuality=0.45,
        credit_inquiries_last_6m=5,
    )

    evaluation = trained_credit_model.predict(features, provenance=DataProvenance.SYNTHETIC)

    assert 0.0 <= evaluation.default_probability <= 1.0
    assert 300 <= evaluation.credit_score <= 850
    assert evaluation.rating_tier in ["AAA", "AA", "A", "BBB", "BB", "B", "CCC", "D"]
    assert evaluation.validation.passed is True

    # Check SHAP attributions
    assert len(evaluation.shap_attributions) == 8
    # High distress features should trigger risk drivers
    assert len(evaluation.top_risk_drivers) > 0
    # Global feature importances
    assert len(evaluation.global_feature_importance) == 8


# ---------- 5. Model Serialization (Save / Load) ----------

def test_model_save_and_load(trained_credit_model, tmp_path):
    save_path = tmp_path / "test_credit_model.joblib"
    trained_credit_model.save(save_path)
    assert save_path.exists()

    loaded_model = LightGBMCreditModel()
    loaded_model.load(save_path)

    features = CreditFeatures(
        debt_to_equity=1.89,
        current_ratio=1.45,
        interest_coverage=3.20,
        operating_margin=0.18,
        total_assets_m=12_450.0,
        tx_velocity_30m=8.0,
        utility_bill_punctuality=0.92,
        credit_inquiries_last_6m=1,
    )

    pred1 = trained_credit_model.predict(features)
    pred2 = loaded_model.predict(features)

    assert pred1.default_probability == pred2.default_probability
    assert pred1.credit_score == pred2.credit_score


# ---------- 6. Guardrail Invariant Check ----------

def test_guardrail_rejects_invalid_probability():
    from pydantic import ValidationError

    with pytest.raises(ValidationError, match="less than or equal to 1"):
        CreditRiskEvaluation(
            default_probability=1.45,  # Invalid: > 1.0
            credit_score=600,
            rating_tier="BBB",
            risk_category="Medium",
            base_value=0.0,
            shap_attributions=[],
            top_risk_drivers=[],
            top_risk_mitigators=[],
            model_version="lightgbm-v1",
            provenance=DataProvenance.PROTOTYPE,
            validation=ValidationResult(passed=True, issues=[]),
        )


# ---------- 7. FastAPI Endpoints ----------

def test_api_credit_risk_evaluate_and_metrics():
    client = TestClient(app)

    payload = {
        "debt_to_equity": 1.89,
        "current_ratio": 1.45,
        "interest_coverage": 3.20,
        "operating_margin": 0.18,
        "total_assets_m": 12450.0,
        "tx_velocity_30m": 8.0,
        "utility_bill_punctuality": 0.92,
        "credit_inquiries_last_6m": 1,
    }

    eval_resp = client.post("/risk/credit/evaluate", json=payload)
    assert eval_resp.status_code == 200
    eval_data = eval_resp.json()

    assert "default_probability" in eval_data
    assert 0.0 <= eval_data["default_probability"] <= 1.0
    assert "credit_score" in eval_data
    assert "shap_attributions" in eval_data
    assert eval_data["validation"]["passed"] is True

    # Test GET /risk/credit/metrics
    metrics_resp = client.get("/risk/credit/metrics")
    assert metrics_resp.status_code == 200
    metrics_data = metrics_resp.json()
    assert "roc_auc" in metrics_data
    assert "confusion_matrix" in metrics_data
