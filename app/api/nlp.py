"""Financial NLP and Sentiment API endpoints."""

from fastapi import APIRouter, HTTPException

from app.nlp.finbert import FinBertUnavailableError
from app.schemas.nlp import (
    BatchSentimentResponse,
    DocumentSentimentRequest,
    SentimentAnalysisResult,
    TextSentimentRequest,
)
from app.schemas.retrieval import RetrievalQuery
from app.services import chunk_store, nlp_service, retrieval_service

router = APIRouter(prefix="/nlp", tags=["nlp"])


@router.post("/sentiment", response_model=SentimentAnalysisResult)
def analyze_text_sentiment(request: TextSentimentRequest) -> SentimentAnalysisResult:
    """Analyze the financial sentiment of an arbitrary text excerpt using FinBERT."""
    try:
        return nlp_service.analyze_text(request.text)
    except FinBertUnavailableError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc


@router.post("/sentiment/document", response_model=BatchSentimentResponse)
def analyze_document_sentiment(request: DocumentSentimentRequest) -> BatchSentimentResponse:
    """Extract and analyze sentiment across chunks of an ingested financial document."""
    if chunk_store.get_document(request.document_id) is None:
        raise HTTPException(status_code=404, detail="Document not found.")

    try:
        return nlp_service.analyze_document_sentiment(
            document_id=request.document_id,
            page_number=request.page,
        )
    except FinBertUnavailableError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc


@router.post("/sentiment/retrieval", response_model=BatchSentimentResponse)
def analyze_retrieved_sentiment(query: RetrievalQuery) -> BatchSentimentResponse:
    """Retrieve relevant document passages via Hybrid RAG and attach FinBERT sentiment evidence."""
    try:
        retrieval_response = retrieval_service.search(query)
        return nlp_service.analyze_retrieval_results(retrieval_response.results)
    except (FinBertUnavailableError, retrieval_service.RetrievalUnavailableError) as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
