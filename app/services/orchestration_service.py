"""Service layer executing the FinPulse LangGraph workflow."""

import uuid

from app.orchestration.graph import compiled_finpulse_workflow
from app.orchestration.state import FinPulseGraphState, WorkflowRequest, WorkflowResponse
from app.schemas.base import DataProvenance, GuardrailAction, ValidationResult


def run_orchestrated_workflow(request: WorkflowRequest) -> WorkflowResponse:
    """Execute end-to-end FinPulse multi-agent workflow using LangGraph."""
    initial_state: FinPulseGraphState = {
        "request_id": f"req_{uuid.uuid4().hex[:8]}",
        "user_query": request.user_query,
        "tasks_to_run": request.tasks or [],
        "document_query_input": request.document_query,
        "nlp_text_input": request.nlp_text,
        "credit_features_input": request.credit_features,
        "market_risk_input": request.market_risk_params,
        "transaction_network_input": request.transaction_network,
        "systemic_risk_input": request.systemic_risk_params,
        "accounting_check_input": request.accounting_params,
        "retry_count": 0,
        "max_retries": request.max_retries,
        "execution_log": [],
        "errors": [],
    }

    # Execute workflow graph to completion
    final_state = compiled_finpulse_workflow.invoke(initial_state)

    raw_val = final_state.get("guardrail_result")
    if raw_val:
        validation_obj = ValidationResult(**raw_val)
    else:
        validation_obj = ValidationResult(passed=True, action=GuardrailAction.PASS)

    return WorkflowResponse(
        request_id=final_state.get("request_id", "unknown"),
        status=final_state.get("status", "completed"),
        intent=final_state.get("intent", "assessment"),
        tasks_executed=final_state.get("tasks_to_run", []),
        guardrail_action=final_state.get("guardrail_action", "PASS"),
        guardrail_validation=validation_obj,
        results=final_state.get("final_response") or {},
        execution_log=final_state.get("execution_log") or [],
        errors=final_state.get("errors") or [],
        final_summary=final_state.get("final_summary") or "",
        provenance=request.provenance,
    )
