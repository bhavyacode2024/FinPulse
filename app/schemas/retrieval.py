"""Schemas for the hybrid retrieval layer (Phase 3).

Every RetrievalResult carries source_filename + page_number so any retrieved
passage can be cited back to the exact PDF page.
"""

from enum import Enum

from pydantic import Field, model_validator

from app.schemas.base import DataProvenance, EvidenceRef, FinPulseModel
from app.schemas.document import ChunkType


class RetrievalMode(str, Enum):
    HYBRID = "hybrid"
    BM25 = "bm25"
    VECTOR = "vector"


class RetrievalFilter(FinPulseModel):
    """Metadata filters. Every field is optional; all given fields must match (AND)."""

    document_ids: list[str] | None = None
    source_filenames: list[str] | None = None
    chunk_types: list[ChunkType] | None = None
    provenance: list[DataProvenance] | None = None
    min_page: int | None = Field(default=None, ge=1)
    max_page: int | None = Field(default=None, ge=1)

    @model_validator(mode="after")
    def _page_range_is_valid(self):
        if self.min_page and self.max_page and self.min_page > self.max_page:
            raise ValueError("min_page must be <= max_page")
        return self


class RetrievalQuery(FinPulseModel):
    query: str = Field(min_length=1)
    top_k: int = Field(default=5, ge=1, le=50)
    mode: RetrievalMode = RetrievalMode.HYBRID
    filters: RetrievalFilter = Field(default_factory=RetrievalFilter)


class RetrievalResult(FinPulseModel):
    rank: int = Field(ge=1)  # 1 = best
    score: float  # final score used for ordering (RRF score in hybrid mode)

    # Source metadata (always present).
    chunk_id: str
    document_id: str
    source_filename: str
    page_number: int = Field(ge=1)
    chunk_type: ChunkType
    provenance: DataProvenance
    text: str

    # Why it was retrieved: raw per-retriever scores and ranks (None = not returned by that retriever).
    bm25_score: float | None = None
    bm25_rank: int | None = None
    vector_score: float | None = None  # cosine similarity
    vector_rank: int | None = None

    def evidence_ref(self) -> EvidenceRef:
        """Convert to the shared evidence pointer used by guardrails / reports."""
        return EvidenceRef(
            document_id=self.document_id,
            page=self.page_number,
            chunk_id=self.chunk_id,
            quote=self.text[:300],
        )


class RetrievalResponse(FinPulseModel):
    query: str
    mode: RetrievalMode
    top_k: int
    filters: RetrievalFilter
    candidates_considered: int  # chunks that passed the metadata filter
    results: list[RetrievalResult]
