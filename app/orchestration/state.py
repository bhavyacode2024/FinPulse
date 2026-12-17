"""Typed global state definitions for the FinPulse LangGraph Orchestration Layer."""

import operator
from typing import Annotated, Any, TypedDict
from pydantic import Field

from app.schemas.base import DataProvenance, FinPulseModel, GuardrailAction, ValidationResult


class FinPulseGraphState(TypedDict, total=False):
    """Global typed state passed between LangGraph nodes during multi-agent execution."""

    # 1. Input & Request Context
    request_id: str
    user_query: str
    intent: str
    tasks_to_run: list[str]

    # 2. Module Input Payloads
    document_query_input: str | None
    nlp_text_input: str | None
    credit_features_input: dict[str, Any] | None
    market_risk_input: dict[str, Any] | None
    transaction_network_input: dict[str, Any] | None
    systemic_risk_input: dict[str, Any] | None
    accounting_check_input: dict[str, Any] | None

    # 3. Domain Module Execution Outputs
    rag_result: dict[str, Any] | None
    nlp_result: dict[str, Any] | None
    credit_result: dict[str, Any] | None
    market_risk_result: dict[str, Any] | None
    transaction_result: dict[str, Any] | None
    systemic_risk_result: dict[str, Any] | None

    # 4. Guardrail Validation & Auditing
    guardrail_result: dict[str, Any] | None
    guardrail_action: str  # "PASS", "FLAG", "RERUN", "BLOCK"
    validation_issues: list[dict[str, Any]]

    # 5. Control Flow, Safety Counters, & Diagnostic Logging
    retry_count: int
    max_retries: int
    execution_log: Annotated[list[str], operator.add]
    errors: Annotated[list[dict[str, Any]], operator.add]

    # 6. Final Results & Synthesis
    final_summary: str | None
    final_response: dict[str, Any] | None
    status: str  # "completed", "flagged", "blocked", "failed"


# Pydantic Schemas for API Serialization
class WorkflowRequest(FinPulseModel):
    """External API request payload initiating an orchestrated FinPulse workflow."""

    user_query: str = Field(..., min_length=1, description="Natural language request or instruction")
    tasks: list[str] | None = Field(
        default=None,
        description="Explicit list of tasks: 'rag', 'nlp', 'credit', 'market', 'transaction', 'systemic', 'accounting'. "
        "If omitted, tasks are inferred automatically from user_query.",
    )
    document_query: str | None = None
    nlp_text: str | None = None
    credit_features: dict[str, Any] | None = None
    market_risk_params: dict[str, Any] | None = None
    transaction_network: dict[str, Any] | None = None
    systemic_risk_params: dict[str, Any] | None = None
    accounting_params: dict[str, Any] | None = None
    max_retries: int = Field(default=2, ge=0, le=5, description="Max recalculation retries upon RERUN")
    provenance: DataProvenance = Field(
        default=DataProvenance.PROTOTYPE,
        description="Provenance flag (real, synthetic, prototype)",
    )


class WorkflowResponse(FinPulseModel):
    """Structured response from LangGraph orchestrated execution."""

    request_id: str
    status: str
    intent: str
    tasks_executed: list[str]
    guardrail_action: str
    guardrail_validation: ValidationResult
    results: dict[str, Any]
    execution_log: list[str]
    errors: list[dict[str, Any]]
    final_summary: str
    provenance: DataProvenance
