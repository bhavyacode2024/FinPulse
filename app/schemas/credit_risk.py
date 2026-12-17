"""Schemas for Credit Risk Modeling and SHAP Explainability (Phase 6).

Implements the LightGBM credit assessment and TreeSHAP explainability requirements:
- Structured credit features (balance sheet ratios + behavioral alternative data)
- Predicted default probability and credit rating tier
- SHAP feature attribution breakdown (top drivers and mitigators)
- Evaluation metrics (ROC-AUC, F1, confusion matrix)
- Model persistence metadata and guardrail verification
"""

from typing import Literal
from pydantic import Field, model_validator

from app.schemas.base import DataProvenance, FinPulseModel, ValidationResult


class CreditFeatures(FinPulseModel):
    """Input financial and alternative behavioral features for credit risk scoring."""

    # Balance sheet & financial ratios
    debt_to_equity: float = Field(
        ge=0.0,
        description="Total debt divided by total shareholders' equity (e.g. 1.89)",
    )
    current_ratio: float = Field(
        ge=0.0,
        description="Current assets divided by current liabilities (liquidity measure)",
    )
    interest_coverage: float = Field(
        description="EBIT divided by interest expense (solvency/debt service capability)",
    )
    operating_margin: float = Field(
        ge=-2.0,
        le=1.0,
        description="Operating income divided by total revenue",
    )
    total_assets_m: float = Field(
        gt=0.0,
        description="Total assets in millions of USD (scale indicator)",
    )

    # Alternative behavioral telemetry (UPI / transaction data benchmark)
    tx_velocity_30m: float = Field(
        ge=0.0,
        description="Number of transactions initiated in rolling 30-minute window",
    )
    utility_bill_punctuality: float = Field(
        ge=0.0,
        le=1.0,
        description="Historical utility/bill payment regularity score in [0.0, 1.0]",
    )
    credit_inquiries_last_6m: int = Field(
        ge=0,
        description="Number of recent hard credit checks",
    )


class ShapFeatureAttribution(FinPulseModel):
    """Individual SHAP contribution for a single feature."""

    feature_name: str
    feature_value: float
    shap_value: float = Field(description="Log-odds or marginal probability contribution")
    impact_direction: Literal["increases_risk", "reduces_risk"] = Field(
        description="Whether this feature pushed risk higher or lower"
    )


class CreditRiskEvaluation(FinPulseModel):
    """Comprehensive credit risk output with mathematical explainability."""

    default_probability: float = Field(
        ge=0.0,
        le=1.0,
        description="Calibrated probability of default in [0.0, 1.0]",
    )
    credit_score: int = Field(
        ge=300,
        le=850,
        description="Standard credit rating score scale [300 - 850]",
    )
    rating_tier: Literal["AAA", "AA", "A", "BBB", "BB", "B", "CCC", "D"] = Field(
        description="Standard institutional credit rating grade"
    )
    risk_category: Literal["Low", "Medium", "High", "Critical"]

    # SHAP Explainability & Attribution
    base_value: float = Field(description="Expected base score across training population")
    shap_attributions: list[ShapFeatureAttribution] = Field(
        description="Ordered list of feature attributions"
    )
    top_risk_drivers: list[str] = Field(
        description="Features pushing default probability upward"
    )
    top_risk_mitigators: list[str] = Field(
        description="Features lowering default probability"
    )

    # Global feature importance (from LightGBM)
    global_feature_importance: dict[str, float] = Field(
        default_factory=dict,
        description="Global feature gain importances from the model",
    )

    # Metadata & Guardrails
    model_version: str = "lightgbm-v1"
    provenance: DataProvenance
    validation: ValidationResult

    @model_validator(mode="after")
    def verify_probability_domain(self):
        """Guardrail assertion: score must fall within valid probability domain [0, 1]."""
        if self.validation.passed and not (0.0 <= self.default_probability <= 1.0):
            raise ValueError(
                f"Predicted default probability {self.default_probability} is outside [0.0, 1.0]."
            )
        return self


class ConfusionMatrixData(FinPulseModel):
    true_negative: int = Field(ge=0)
    false_positive: int = Field(ge=0)
    false_negative: int = Field(ge=0)
    true_positive: int = Field(ge=0)


class ModelEvaluationMetrics(FinPulseModel):
    """Performance evaluation metrics for the credit risk classifier."""

    accuracy: float = Field(ge=0.0, le=1.0)
    precision: float = Field(ge=0.0, le=1.0)
    recall: float = Field(ge=0.0, le=1.0)
    f1_score: float = Field(ge=0.0, le=1.0)
    roc_auc: float = Field(ge=0.0, le=1.0)
    confusion_matrix: ConfusionMatrixData
    num_samples: int = Field(gt=0)
    data_label: str = Field(
        default="SYNTHETIC_PROTOTYPE_DATA",
        description="Label warning indicating synthetic benchmark nature",
    )
