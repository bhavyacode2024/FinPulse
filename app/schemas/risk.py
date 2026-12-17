"""Unified Risk Engine Schemas (Market, Credit, Systemic)."""

from app.schemas.credit_risk import (
    CreditFeatures,
    CreditRiskEvaluation,
    ModelEvaluationMetrics,
    ShapFeatureAttribution,
)
from app.schemas.market_risk import (
    MacroScenario,
    MarketRiskParameters,
    MarketRiskSimulationResult,
)
from app.schemas.systemic_risk import (
    InitialShock,
    InstitutionNode,
    InterbankExposure,
    NetworkGraphData,
    PropagationRound,
    SystemicMetrics,
    SystemicRiskRequest,
    SystemicRiskResponse,
)

__all__ = [
    # Market Risk
    "MacroScenario",
    "MarketRiskParameters",
    "MarketRiskSimulationResult",
    # Credit Risk
    "CreditFeatures",
    "CreditRiskEvaluation",
    "ModelEvaluationMetrics",
    "ShapFeatureAttribution",
    # Systemic Risk
    "InitialShock",
    "InstitutionNode",
    "InterbankExposure",
    "NetworkGraphData",
    "PropagationRound",
    "SystemicMetrics",
    "SystemicRiskRequest",
    "SystemicRiskResponse",
]
