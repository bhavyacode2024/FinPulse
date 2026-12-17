"""FastAPI endpoints for Corporate Merger Intelligence Context & Document Association (Phase 3)."""

from typing import Literal
from fastapi import APIRouter, File, Form, HTTPException, UploadFile

from app.document.extractor import DocumentProcessingError
from app.orchestration.merger_workflow import (
    MergerWorkflowResponse,
    run_merger_intelligence_workflow,
)
from app.risk.merger.pro_forma import MergerPurchaseAssumptions
from app.schemas.base import DataProvenance, ValidationResult
from app.schemas.merger import (
    CreateMergerContextRequest,
    MergerAnalysisContext,
    ScopedRetrievalRequest,
    ScopedRetrievalResponse,
)
from app.services import merger_context_service

router = APIRouter(prefix="/merger", tags=["corporate_merger_intelligence"])


@router.post("/context", response_model=MergerAnalysisContext, status_code=201)
def create_merger_context(req: CreateMergerContextRequest) -> MergerAnalysisContext:
    """Initialize a new Corporate Merger Intelligence analysis context for Company A and Company B."""
    return merger_context_service.create_analysis_context(
        company_a_name=req.company_a_name,
        company_b_name=req.company_b_name,
        transaction_type=req.transaction_type,
        analysis_period=req.analysis_period,
        company_a_ticker=req.company_a_ticker,
        company_b_ticker=req.company_b_ticker,
        provenance=req.provenance,
    )


@router.get("/context", response_model=list[MergerAnalysisContext])
def list_merger_contexts() -> list[MergerAnalysisContext]:
    """List recent Corporate Merger Intelligence analysis contexts."""
    return merger_context_service.list_analysis_contexts()


@router.get("/context/{analysis_id}", response_model=MergerAnalysisContext)
def get_merger_context(analysis_id: str) -> MergerAnalysisContext:
    """Fetch a specific Corporate Merger Intelligence analysis context by ID."""
    ctx = merger_context_service.get_analysis_context(analysis_id)
    if ctx is None:
        raise HTTPException(status_code=404, detail=f"Merger analysis context '{analysis_id}' not found.")
    return ctx


@router.get("/context/{analysis_id}/isolation-check", response_model=ValidationResult)
def check_merger_context_isolation(analysis_id: str) -> ValidationResult:
    """Verify strict company-level separation of IDs, names, and associated documents."""
    ctx = merger_context_service.get_analysis_context(analysis_id)
    if ctx is None:
        raise HTTPException(status_code=404, detail=f"Merger analysis context '{analysis_id}' not found.")
    return merger_context_service.validate_context_isolation(ctx)


@router.post("/context/{analysis_id}/search", response_model=ScopedRetrievalResponse)
def search_company_scoped_evidence(
    analysis_id: str,
    req: ScopedRetrievalRequest,
) -> ScopedRetrievalResponse:
    """Search indexed evidence strictly scoped to Company A or Company B with isolation verification."""
    ctx = merger_context_service.get_analysis_context(analysis_id)
    if ctx is None:
        raise HTTPException(status_code=404, detail=f"Merger analysis context '{analysis_id}' not found.")
    return merger_context_service.search_company_evidence_verified(
        ctx=ctx,
        role=req.role,
        query=req.query,
        top_k=req.top_k,
        mode=req.mode,
    )


@router.post("/context/{analysis_id}/upload", response_model=MergerAnalysisContext)
async def upload_company_document(
    analysis_id: str,
    role: Literal["company_a", "company_b"] = Form(...),
    provenance: DataProvenance = Form(DataProvenance.REAL),
    file: UploadFile = File(...),
) -> MergerAnalysisContext:
    """Upload and associate a PDF filing strictly with Company A or Company B."""
    filename = file.filename or f"{role}_filing.pdf"
    if not filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files are supported.")
    data = await file.read()
    if not data:
        raise HTTPException(status_code=400, detail="Uploaded file is empty.")
    try:
        return merger_context_service.attach_company_document(
            analysis_id=analysis_id,
            role=role,
            file_bytes=data,
            filename=filename,
            provenance=provenance,
        )
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except DocumentProcessingError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc


@router.post("/context/{analysis_id}/analyze", response_model=MergerWorkflowResponse)
def execute_merger_due_diligence(
    analysis_id: str,
    assumptions: MergerPurchaseAssumptions | None = None,
) -> MergerWorkflowResponse:
    """Execute the 14-step LangGraph Corporate Merger Intelligence pipeline for `analysis_id`."""
    try:
        return run_merger_intelligence_workflow(analysis_id, assumptions=assumptions)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
