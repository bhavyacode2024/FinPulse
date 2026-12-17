"""FastAPI endpoint for FinPulse LangGraph Multi-Agent Workflow Orchestration."""

from fastapi import APIRouter, HTTPException

from app.orchestration.state import WorkflowRequest, WorkflowResponse
from app.services import orchestration_service

router = APIRouter(prefix="/workflow", tags=["orchestration"])


@router.post("/run", response_model=WorkflowResponse)
def run_workflow(request: WorkflowRequest) -> WorkflowResponse:
    """Execute end-to-end FinPulse decision-support pipeline via LangGraph.

    Dispatches parallel domain tasks (Document/RAG, NLP, Credit, Market, Network),
    evaluates Systemic DebtRank, runs deterministic guardrails, and retries if necessary.
    """
    try:
        return orchestration_service.run_orchestrated_workflow(request)
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail={"message": f"Workflow orchestration failure: {str(e)}"},
        )
