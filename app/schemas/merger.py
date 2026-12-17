"""Schemas for Corporate Merger Intelligence & Company-Scoped Analysis Context (Phase 3).

Every MergerAnalysisContext maintains:
- analysis_id
- company_a_id
- company_b_id
- company_a_name / company_b_name
- transaction_type
- analysis_period
- document_associations (company_id -> list of SHA-256 document_ids)
- source_associations (company_id -> list of verified source descriptors)
- execution_status

Enforces strict company-level separation of documents, chunks, and retrieval results.
"""

from datetime import datetime, timezone
from enum import Enum
from typing import Literal

from pydantic import Field, model_validator

from app.schemas.base import DataProvenance, FinPulseModel, ValidationResult
from app.schemas.retrieval import RetrievalFilter, RetrievalMode, RetrievalResponse


class TransactionType(str, Enum):
    """Supported corporate transaction structures."""

    MERGER = "Merger"
    ACQUISITION = "Acquisition"
    STRATEGIC_PARTNERSHIP = "Strategic Partnership"
    JOINT_VENTURE = "Joint Venture"
    CORPORATE_GROUP_FORMATION = "Corporate Group Formation"


class AnalysisExecutionStatus(str, Enum):
    """Lifecycle state of a Corporate Merger Intelligence analysis context."""

    INITIALIZED = "initialized"
    DOCUMENTS_INDEXED = "documents_indexed"
    RUNNING = "running"
    COMPLETED = "completed"
    FLAGGED = "flagged"
    BLOCKED = "blocked"
    FAILED = "failed"


class CompanyEntityContext(FinPulseModel):
    """Isolated context, document associations, and source registry for a single corporation."""

    company_id: str = Field(min_length=1, description="Unique identifier for this company in the analysis")
    role: Literal["company_a", "company_b"]
    company_name: str = Field(min_length=1, description="Legal or commercial name of the corporation")
    ticker_symbol: str | None = Field(default=None, description="Optional public stock ticker (e.g., AAPL, RELIANCE.NS)")
    document_ids: list[str] = Field(
        default_factory=list,
        description="SHA-256 document IDs strictly associated with this company",
    )
    source_filenames: list[str] = Field(
        default_factory=list,
        description="Original filenames of PDFs uploaded for this company",
    )
    source_associations: list[str] = Field(
        default_factory=list,
        description="Associated data sources (e.g. uploaded 10-K, Yahoo Finance quote, SEC filing)",
    )
    provenance: DataProvenance = Field(
        default=DataProvenance.REAL,
        description="Epistemic provenance of this company's inputs (real, prototype, synthetic)",
    )

    def build_retrieval_filter(self) -> RetrievalFilter:
        """Build a strict RetrievalFilter scoped exclusively to this company's documents."""
        return RetrievalFilter(document_ids=list(self.document_ids))


class MergerAnalysisContext(FinPulseModel):
    """Top-level analysis context binding Company A and Company B for due-diligence comparison."""

    analysis_id: str = Field(min_length=1)
    company_a_id: str = Field(min_length=1)
    company_b_id: str = Field(min_length=1)
    company_a_name: str = Field(default="", description="Company A legal/commercial name")
    company_b_name: str = Field(default="", description="Company B legal/commercial name")
    company_a: CompanyEntityContext
    company_b: CompanyEntityContext
    transaction_type: TransactionType
    analysis_period: str = Field(min_length=1, description="Target reporting/analysis period (e.g., FY2024 / LTM)")
    document_associations: dict[str, list[str]] = Field(
        default_factory=dict,
        description="Strict mapping of company_id -> associated SHA-256 document_ids",
    )
    source_associations: dict[str, list[str]] = Field(
        default_factory=dict,
        description="Strict mapping of company_id -> associated data sources & filings",
    )
    execution_status: AnalysisExecutionStatus = AnalysisExecutionStatus.INITIALIZED
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    notes: list[str] = Field(default_factory=list)

    @model_validator(mode="after")
    def verify_and_sync_company_isolation(self):
        """Ensure Company A and Company B have distinct IDs and synchronize top-level association maps."""
        if self.company_a_id != self.company_a.company_id:
            raise ValueError("company_a_id must match company_a.company_id")
        if self.company_b_id != self.company_b.company_id:
            raise ValueError("company_b_id must match company_b.company_id")
        if self.company_a_id == self.company_b_id:
            raise ValueError("Company A and Company B must have distinct company IDs.")

        self.company_a_name = self.company_a.company_name
        self.company_b_name = self.company_b.company_name
        self.document_associations = {
            self.company_a_id: list(self.company_a.document_ids),
            self.company_b_id: list(self.company_b.document_ids),
        }
        self.source_associations = {
            self.company_a_id: list(self.company_a.source_associations),
            self.company_b_id: list(self.company_b.source_associations),
        }

        overlap = set(self.company_a.document_ids) & set(self.company_b.document_ids)
        if overlap:
            msg = f"Shared document_id(s) detected across both companies: {sorted(overlap)}"
            if msg not in self.notes:
                self.notes.append(msg)
        return self


class CreateMergerContextRequest(FinPulseModel):
    """API request payload to initialize a new Corporate Merger Intelligence context."""

    company_a_name: str = Field(min_length=1)
    company_b_name: str = Field(min_length=1)
    company_a_ticker: str | None = None
    company_b_ticker: str | None = None
    transaction_type: TransactionType = TransactionType.MERGER
    analysis_period: str = "FY2024 (Latest Annual / LTM)"
    provenance: DataProvenance = DataProvenance.REAL


class ScopedRetrievalRequest(FinPulseModel):
    """API request payload for company-scoped evidence retrieval."""

    role: Literal["company_a", "company_b"]
    query: str = Field(min_length=1)
    top_k: int = Field(default=5, ge=1, le=25)
    mode: RetrievalMode = RetrievalMode.HYBRID


class ScopedRetrievalResponse(FinPulseModel):
    """Company-scoped retrieval response with deterministic isolation guardrail result."""

    analysis_id: str
    company_id: str
    company_name: str
    role: Literal["company_a", "company_b"]
    allowed_document_ids: list[str]
    retrieval: RetrievalResponse
    isolation_validation: ValidationResult
