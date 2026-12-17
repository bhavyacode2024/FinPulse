"""LightGBM Credit-Risk Classifier and TreeSHAP Explainability Engine.

Implements:
- LightGBM binary classification for credit default
- Exact TreeSHAP feature attributions
- Model serialization and persistence
- Calculation of institutional ratings (AAA to D) and credit scores (300 to 850)
- Guardrail validation verifying score domain bounds
"""

from pathlib import Path
import joblib
import lightgbm as lgb
import numpy as np
import pandas as pd
import shap
from sklearn.metrics import (
    accuracy_score,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
)

from app.risk.credit.pipeline import CREDIT_FEATURE_NAMES, CreditFeaturePreprocessor
from app.schemas.base import DataProvenance, Severity, ValidationIssue, ValidationResult
from app.schemas.credit_risk import (
    ConfusionMatrixData,
    CreditFeatures,
    CreditRiskEvaluation,
    ModelEvaluationMetrics,
    ShapFeatureAttribution,
)


def probability_to_credit_rating(prob: float) -> tuple[int, str, str]:
    """Map calibrated default probability to FICO-style credit score and rating tier."""
    # Score in [300, 850]
    score = int(np.clip(round(850 - 550 * prob), 300, 850))

    if prob < 0.015:
        tier, category = "AAA", "Low"
    elif prob < 0.035:
        tier, category = "AA", "Low"
    elif prob < 0.070:
        tier, category = "A", "Low"
    elif prob < 0.120:
        tier, category = "BBB", "Medium"
    elif prob < 0.220:
        tier, category = "BB", "Medium"
    elif prob < 0.400:
        tier, category = "B", "High"
    elif prob < 0.650:
        tier, category = "CCC", "Critical"
    else:
        tier, category = "D", "Critical"

    return score, tier, category


class LightGBMCreditModel:
    """Wrapper managing LightGBM classifier training, inference, and TreeSHAP explainability."""

    def __init__(self, random_state: int = 42):
        self.preprocessor = CreditFeaturePreprocessor()
        self.model: lgb.LGBMClassifier | None = None
        self.explainer: shap.TreeExplainer | None = None
        self.random_state = random_state

    def train(
        self,
        X: pd.DataFrame | np.ndarray,
        y: pd.Series | np.ndarray,
        n_estimators: int = 100,
        max_depth: int = 4,
        learning_rate: float = 0.05,
    ) -> None:
        """Train LightGBM classifier with class balance weighting."""
        if isinstance(X, np.ndarray):
            X = pd.DataFrame(X, columns=self.preprocessor.feature_names)

        self.model = lgb.LGBMClassifier(
            n_estimators=n_estimators,
            max_depth=max_depth,
            learning_rate=learning_rate,
            random_state=self.random_state,
            class_weight="balanced",
            importance_type="gain",
            n_jobs=1,
            verbose=-1,
        )
        self.model.fit(X, y)
        self.explainer = shap.TreeExplainer(self.model)

    def evaluate(
        self,
        X_test: pd.DataFrame | np.ndarray,
        y_test: pd.Series | np.ndarray,
        data_label: str = "SYNTHETIC_PROTOTYPE_DATA",
    ) -> ModelEvaluationMetrics:
        """Compute standard classification benchmarks."""
        if self.model is None:
            raise RuntimeError("Model is not trained.")

        if isinstance(X_test, np.ndarray):
            X_test = pd.DataFrame(X_test, columns=self.preprocessor.feature_names)

        y_prob = self.model.predict_proba(X_test)[:, 1]
        y_pred = (y_prob >= 0.5).astype(int)

        cm = confusion_matrix(y_test, y_pred)
        tn, fp, fn, tp = cm.ravel() if cm.size == 4 else (0, 0, 0, 0)

        return ModelEvaluationMetrics(
            accuracy=round(float(accuracy_score(y_test, y_pred)), 4),
            precision=round(float(precision_score(y_test, y_pred, zero_division=0)), 4),
            recall=round(float(recall_score(y_test, y_pred, zero_division=0)), 4),
            f1_score=round(float(f1_score(y_test, y_pred, zero_division=0)), 4),
            roc_auc=round(float(roc_auc_score(y_test, y_prob)), 4),
            confusion_matrix=ConfusionMatrixData(
                true_negative=int(tn),
                false_positive=int(fp),
                false_negative=int(fn),
                true_positive=int(tp),
            ),
            num_samples=len(y_test),
            data_label=data_label,
        )

    def save(self, filepath: Path | str) -> None:
        """Persist model to disk."""
        if self.model is None:
            raise RuntimeError("Cannot save untrained model.")
        filepath = Path(filepath)
        filepath.parent.mkdir(parents=True, exist_ok=True)
        joblib.dump({"model": self.model, "random_state": self.random_state}, filepath)

    def load(self, filepath: Path | str) -> None:
        """Load persisted model artifact from disk."""
        filepath = Path(filepath)
        if not filepath.exists():
            raise FileNotFoundError(f"Credit model file not found at: {filepath}")
        data = joblib.load(filepath)
        self.model = data["model"]
        self.model.set_params(n_jobs=1)
        self.random_state = data.get("random_state", 42)
        self.explainer = shap.TreeExplainer(self.model)

    def predict(
        self,
        features: CreditFeatures,
        provenance: DataProvenance = DataProvenance.REAL,
    ) -> CreditRiskEvaluation:
        """Perform credit risk prediction and extract TreeSHAP explanations."""
        if self.model is None or self.explainer is None:
            raise RuntimeError("Model is not initialized or loaded.")

        df = self.preprocessor.to_dataframe(features)

        # Predict probability
        probs = self.model.predict_proba(df)[0]
        default_prob = float(probs[1])

        # TreeSHAP computation
        shap_values = self.explainer.shap_values(df)
        # Handle SHAP binary classifier shape convention
        if isinstance(shap_values, list) and len(shap_values) == 2:
            sample_shap = shap_values[1][0]
            base_val = float(self.explainer.expected_value[1])
        elif isinstance(shap_values, np.ndarray) and shap_values.ndim == 3:
            sample_shap = shap_values[0, :, 1]
            base_val = float(self.explainer.expected_value[1])
        elif isinstance(shap_values, np.ndarray) and shap_values.ndim == 2:
            sample_shap = shap_values[0]
            base_val = (
                float(self.explainer.expected_value)
                if np.isscalar(self.explainer.expected_value)
                else float(self.explainer.expected_value[0])
            )
        else:
            sample_shap = np.array(shap_values).flatten()
            base_val = float(np.mean(self.explainer.expected_value))

        attributions: list[ShapFeatureAttribution] = []
        feature_vals = df.iloc[0].to_dict()

        for name, shap_val in zip(self.preprocessor.feature_names, sample_shap):
            val = float(shap_val)
            direction = "increases_risk" if val > 0 else "reduces_risk"
            attributions.append(
                ShapFeatureAttribution(
                    feature_name=name,
                    feature_value=round(float(feature_vals[name]), 4),
                    shap_value=round(val, 4),
                    impact_direction=direction,
                )
            )

        # Sort by absolute impact
        attributions.sort(key=lambda x: abs(x.shap_value), reverse=True)

        top_drivers = [a.feature_name for a in attributions if a.impact_direction == "increases_risk"][:3]
        top_mitigators = [a.feature_name for a in attributions if a.impact_direction == "reduces_risk"][:3]

        # Global feature importance
        importances = {}
        for name, imp in zip(self.preprocessor.feature_names, self.model.feature_importances_):
            importances[name] = round(float(imp), 4)

        score, tier, category = probability_to_credit_rating(default_prob)

        # Guardrail check
        validation_issues = []
        if not (0.0 <= default_prob <= 1.0):
            validation_issues.append(
                ValidationIssue(
                    rule="score_domain",
                    severity=Severity.ERROR,
                    message=f"Default probability {default_prob} is out of domain [0, 1].",
                )
            )

        validation = ValidationResult(
            passed=len(validation_issues) == 0,
            issues=validation_issues,
        )

        return CreditRiskEvaluation(
            default_probability=round(default_prob, 4),
            credit_score=score,
            rating_tier=tier,
            risk_category=category,
            base_value=round(base_val, 4),
            shap_attributions=attributions,
            top_risk_drivers=top_drivers,
            top_risk_mitigators=top_mitigators,
            global_feature_importance=importances,
            model_version="lightgbm-v1",
            provenance=provenance,
            validation=validation,
        )
