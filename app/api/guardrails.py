"""FastAPI endpoints for FinPulse Deterministic Guardrails."""

from typing import Any
from fastapi import APIRouter
from pydantic import BaseModel, Field

from app.guardrails import (
    validate_accounting_identity,
    validate_claim_evidence,
    validate_cvar_ge_var,
    validate_network_references,
    validate_probability,
)
from app.schemas.base import EvidenceRef, ValidationResult

router = APIRouter(prefix="/guardrails", tags=["guardrails"])


class AccountingCheckRequest(BaseModel):
    assets: float
    liabilities: float
    equity: float
    tolerance_pass: float = 0.001
    tolerance_flag: float = 0.05


class MarketRiskCheckRequest(BaseModel):
    var: float
    cvar: float
    allow_rerun: bool = True


class EvidenceCheckRequest(BaseModel):
    claim_name: str
    claim_value: Any
    evidence: EvidenceRef | None = None
    require_quote: bool = False


class NetworkCheckRequest(BaseModel):
    defined_nodes: list[str]
    edges: list[list[str]]  # [[src, dst], ...]
    referenced_nodes: list[str] = Field(default_factory=list)


class ProbabilityCheckRequest(BaseModel):
    value: float
    field_name: str = "probability"


@router.post("/validate/accounting", response_model=ValidationResult)
def check_accounting(req: AccountingCheckRequest) -> ValidationResult:
    """Validate Assets = Liabilities + Equity."""
    return validate_accounting_identity(
        assets=req.assets,
        liabilities=req.liabilities,
        equity=req.equity,
        tolerance_pass=req.tolerance_pass,
        tolerance_flag=req.tolerance_flag,
    )


@router.post("/validate/market-risk", response_model=ValidationResult)
def check_market_risk(req: MarketRiskCheckRequest) -> ValidationResult:
    """Validate coherent risk measure ordering (CVaR >= VaR)."""
    return validate_cvar_ge_var(
        var=req.var,
        cvar=req.cvar,
        allow_rerun=req.allow_rerun,
    )


@router.post("/validate/evidence", response_model=ValidationResult)
def check_evidence(req: EvidenceCheckRequest) -> ValidationResult:
    """Validate numerical claim has valid document and page citation."""
    return validate_claim_evidence(
        claim_name=req.claim_name,
        claim_value=req.claim_value,
        evidence=req.evidence,
        require_quote=req.require_quote,
    )


@router.post("/validate/network", response_model=ValidationResult)
def check_network(req: NetworkCheckRequest) -> ValidationResult:
    """Validate network graph referential integrity."""
    edges_tuples = [(e[0], e[1]) for e in req.edges if len(e) >= 2]
    return validate_network_references(
        defined_node_ids=req.defined_nodes,
        edges=edges_tuples,
        additional_referenced_nodes=req.referenced_nodes,
    )


@router.post("/validate/model", response_model=ValidationResult)
def check_probability(req: ProbabilityCheckRequest) -> ValidationResult:
    """Validate probability or score is within valid [0.0, 1.0] range."""
    return validate_probability(value=req.value, field_name=req.field_name)
