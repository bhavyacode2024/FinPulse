from fastapi import APIRouter, HTTPException

from app.schemas.retrieval import RetrievalQuery, RetrievalResponse
from app.services import retrieval_service

router = APIRouter(prefix="/retrieval", tags=["retrieval"])


@router.post("/search", response_model=RetrievalResponse)
def search(request: RetrievalQuery) -> RetrievalResponse:
    """Hybrid (BM25 + vector) search over all uploaded documents, with optional metadata filters."""
    try:
        return retrieval_service.search(request)
    except retrieval_service.RetrievalUnavailableError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
