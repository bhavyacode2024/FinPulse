"""Schemas for Financial NLP and Sentiment Analysis (Phase 4).

Adheres strictly to FinPulse standards:
- Clear Pydantic schemas inheriting from FinPulseModel
- Preserves document source, page number, and chunk references
- Provides confidence scores across Positive, Negative, and Neutral classes
"""

from enum import Enum
from pydantic import Field

from app.schemas.base import DataProvenance, EvidenceRef, FinPulseModel


class FinancialSentimentLabel(str, Enum):
    POSITIVE = "positive"
    NEGATIVE = "negative"
    NEUTRAL = "neutral"


class SentimentScores(FinPulseModel):
    positive: float = Field(ge=0.0, le=1.0)
    negative: float = Field(ge=0.0, le=1.0)
    neutral: float = Field(ge=0.0, le=1.0)


class SentimentAnalysisResult(FinPulseModel):
    """Sentiment classification result for a text segment or document chunk."""
    text: str = Field(min_length=1)
    label: FinancialSentimentLabel
    confidence: float = Field(ge=0.0, le=1.0, description="Confidence of the predicted label")
    scores: SentimentScores = Field(description="Probabilities across all three sentiment classes")

    # Traceability & Provenance metadata
    document_id: str | None = None
    source_filename: str | None = None
    page_number: int | None = Field(default=None, ge=1)
    chunk_id: str | None = None
    provenance: DataProvenance | None = None

    def evidence_ref(self) -> EvidenceRef | None:
        """Convert into an EvidenceRef for guardrail verification if source is present."""
        if self.document_id:
            return EvidenceRef(
                document_id=self.document_id,
                page=self.page_number,
                chunk_id=self.chunk_id,
                quote=self.text[:300],
            )
        return None


class SentimentAggregateSummary(FinPulseModel):
    """Aggregated sentiment statistics across multiple passages."""
    total_passages: int = Field(ge=0)
    positive_count: int = Field(ge=0)
    negative_count: int = Field(ge=0)
    neutral_count: int = Field(ge=0)
    net_sentiment_score: float = Field(
        ge=-1.0,
        le=1.0,
        description="Normalized balance of positive minus negative sentiment in [-1, +1]",
    )


class TextSentimentRequest(FinPulseModel):
    text: str = Field(min_length=1, max_length=5000)


class DocumentSentimentRequest(FinPulseModel):
    document_id: str
    page: int | None = Field(default=None, ge=1)


class BatchSentimentResponse(FinPulseModel):
    results: list[SentimentAnalysisResult]
    aggregate: SentimentAggregateSummary
