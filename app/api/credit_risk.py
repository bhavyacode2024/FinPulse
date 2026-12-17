"""FastAPI endpoints for Credit Risk Evaluation and SHAP Explainability."""

from fastapi import APIRouter, HTTPException

from app.schemas.base import DataProvenance
from app.schemas.credit_risk import (
    CreditFeatures,
    CreditRiskEvaluation,
    ModelEvaluationMetrics,
)
from app.services import credit_risk_service

router = APIRouter(prefix="/risk/credit", tags=["credit_risk"])


@router.post("/evaluate", response_model=CreditRiskEvaluation)
def evaluate_credit(
    features: CreditFeatures,
    provenance: DataProvenance = DataProvenance.REAL,
) -> CreditRiskEvaluation:
    """Evaluate credit default probability and retrieve TreeSHAP explainability attributions."""
    try:
        evaluation = credit_risk_service.evaluate_credit_risk(features, provenance=provenance)
        if not evaluation.validation.passed:
            raise HTTPException(
                status_code=422,
                detail={
                    "message": "Credit risk evaluation failed guardrail validation.",
                    "issues": [issue.model_dump() for issue in evaluation.validation.issues],
                },
            )
        return evaluation
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc


@router.get("/metrics", response_model=ModelEvaluationMetrics)
def get_evaluation_metrics() -> ModelEvaluationMetrics:
    """Retrieve model performance benchmarks (ROC-AUC, F1, Confusion Matrix) on benchmark test data."""
    try:
        return credit_risk_service.get_model_evaluation_metrics()
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc
