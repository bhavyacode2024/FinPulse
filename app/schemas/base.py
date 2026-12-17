"""Base Pydantic schemas shared by all FinPulse modules.

Only cross-cutting building blocks live here. Domain schemas (credit, market,
network, ...) are added in their own phases and reuse these.
"""

from datetime import datetime, timezone
from enum import Enum
from typing import Any

from pydantic import BaseModel, ConfigDict, Field



class FinPulseModel(BaseModel):
    """Base class: reject unknown fields so module contracts stay strict."""

    model_config = ConfigDict(extra="forbid")


class DataProvenance(str, Enum):
    """Where a number came from. Synthetic/prototype data must never be shown as real."""

    REAL = "real"
    SYNTHETIC = "synthetic"
    PROTOTYPE = "prototype"


class EvidenceRef(FinPulseModel):
    """Pointer back to the document passage supporting a numeric claim."""

    document_id: str
    page: int | None = Field(default=None, ge=1)
    chunk_id: str | None = None
    quote: str | None = None


class Severity(str, Enum):
    WARNING = "warning"
    ERROR = "error"


class GuardrailAction(str, Enum):
    """Deterministic guardrail action verdict."""

    PASS = "PASS"
    BLOCK = "BLOCK"
    RERUN = "RERUN"
    FLAG = "FLAG"


class ValidationIssue(FinPulseModel):
    """One failed guardrail check."""

    rule: str  # e.g. "accounting_identity", "cvar_ge_var"
    severity: Severity = Severity.ERROR
    message: str


class ValidationResult(FinPulseModel):
    """Structured outcome of the guardrail layer."""

    passed: bool
    action: GuardrailAction = GuardrailAction.PASS
    issues: list[ValidationIssue] = Field(default_factory=list)
    details: dict[str, Any] = Field(default_factory=dict)



class HealthResponse(FinPulseModel):
    status: str
    app_name: str
    version: str
    environment: str
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
