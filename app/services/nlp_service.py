"""Financial NLP Service for FinPulse.

Provides high-level sentiment analysis operations and attaches financial sentiment
signals to retrieved chunks while preserving full document and page citations.
"""

from app.config import get_settings
from app.nlp.finbert import FinBertAnalyzer, SentimentAnalyzer
from app.schemas.document import DocumentChunk
from app.schemas.nlp import (
    BatchSentimentResponse,
    FinancialSentimentLabel,
    SentimentAggregateSummary,
    SentimentAnalysisResult,
)
from app.schemas.retrieval import RetrievalResult
from app.services import chunk_store

_analyzer: SentimentAnalyzer | None = None


def get_sentiment_analyzer() -> SentimentAnalyzer:
    global _analyzer
    if _analyzer is None:
        settings = get_settings()
        _analyzer = FinBertAnalyzer(model_name=settings.finbert_model)
    return _analyzer


def set_sentiment_analyzer(analyzer: SentimentAnalyzer | None) -> None:
    """Explicitly inject an analyzer (useful for dependency injection in testing)."""
    global _analyzer
    _analyzer = analyzer


def reset_analyzer() -> None:
    """Reset the cached analyzer."""
    global _analyzer
    _analyzer = None


def compute_aggregate_summary(results: list[SentimentAnalysisResult]) -> SentimentAggregateSummary:
    total = len(results)
    if total == 0:
        return SentimentAggregateSummary(
            total_passages=0,
            positive_count=0,
            negative_count=0,
            neutral_count=0,
            net_sentiment_score=0.0,
        )

    pos = sum(1 for r in results if r.label == FinancialSentimentLabel.POSITIVE)
    neg = sum(1 for r in results if r.label == FinancialSentimentLabel.NEGATIVE)
    neu = sum(1 for r in results if r.label == FinancialSentimentLabel.NEUTRAL)

    net_score = (pos - neg) / total

    return SentimentAggregateSummary(
        total_passages=total,
        positive_count=pos,
        negative_count=neg,
        neutral_count=neu,
        net_sentiment_score=round(net_score, 4),
    )


def analyze_text(text: str) -> SentimentAnalysisResult:
    analyzer = get_sentiment_analyzer()
    return analyzer.analyze(text)


def analyze_chunks(chunks: list[DocumentChunk]) -> BatchSentimentResponse:
    if not chunks:
        return BatchSentimentResponse(
            results=[],
            aggregate=compute_aggregate_summary([]),
        )

    analyzer = get_sentiment_analyzer()
    texts = [c.text for c in chunks]
    raw_results = analyzer.analyze_batch(texts)

    results: list[SentimentAnalysisResult] = []
    for chunk, res in zip(chunks, raw_results):
        enriched = SentimentAnalysisResult(
            text=chunk.text,
            label=res.label,
            confidence=res.confidence,
            scores=res.scores,
            document_id=chunk.document_id,
            source_filename=chunk.source_filename,
            page_number=chunk.page_number,
            chunk_id=chunk.chunk_id,
            provenance=chunk.provenance,
        )
        results.append(enriched)

    aggregate = compute_aggregate_summary(results)
    return BatchSentimentResponse(results=results, aggregate=aggregate)


def analyze_retrieval_results(retrieval_results: list[RetrievalResult]) -> BatchSentimentResponse:
    """Attaches FinBERT sentiment signals directly to passages retrieved by the Hybrid RAG engine."""
    if not retrieval_results:
        return BatchSentimentResponse(
            results=[],
            aggregate=compute_aggregate_summary([]),
        )

    analyzer = get_sentiment_analyzer()
    texts = [r.text for r in retrieval_results]
    raw_results = analyzer.analyze_batch(texts)

    results: list[SentimentAnalysisResult] = []
    for r, res in zip(retrieval_results, raw_results):
        enriched = SentimentAnalysisResult(
            text=r.text,
            label=res.label,
            confidence=res.confidence,
            scores=res.scores,
            document_id=r.document_id,
            source_filename=r.source_filename,
            page_number=r.page_number,
            chunk_id=r.chunk_id,
            provenance=r.provenance,
        )
        results.append(enriched)

    aggregate = compute_aggregate_summary(results)
    return BatchSentimentResponse(results=results, aggregate=aggregate)


def analyze_document_sentiment(document_id: str, page_number: int | None = None) -> BatchSentimentResponse:
    chunks = chunk_store.get_chunks(document_id, page_number=page_number)
    return analyze_chunks(chunks)
