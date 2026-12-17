"""Service for managing Corporate Merger Intelligence Analysis Contexts & Company-Scoped Storage (Phase 3).

Reuses:
- SQLite database configured in `app.config.get_settings().database_url`
- `app.services.document_service.ingest_pdf` for PDF extraction & chunking
- `app.services.chunk_store.get_chunks` for company-isolated chunk retrieval
- `app.services.retrieval_service.search` with strict `document_ids` filtering
- `app.document.financials.extract_financial_items` for per-company line-item extraction
"""

from __future__ import annotations

from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
import re
import sqlite3
from typing import Literal
import uuid

from app.config import get_settings
from app.document.financials import ExtractedItem, extract_financial_items
from app.schemas.base import (
    DataProvenance,
    GuardrailAction,
    Severity,
    ValidationIssue,
    ValidationResult,
)
from app.schemas.document import DocumentChunk
from app.schemas.merger import (
    AnalysisExecutionStatus,
    CompanyEntityContext,
    MergerAnalysisContext,
    ScopedRetrievalResponse,
    TransactionType,
)
from app.schemas.retrieval import (
    RetrievalFilter,
    RetrievalMode,
    RetrievalQuery,
    RetrievalResponse,
)
from app.services import chunk_store, document_service, retrieval_service

_SQLITE_PREFIX = "sqlite:///"

_MERGER_SCHEMA = """
CREATE TABLE IF NOT EXISTS merger_contexts (
    analysis_id TEXT PRIMARY KEY,
    company_a_id TEXT NOT NULL,
    company_b_id TEXT NOT NULL,
    company_a_name TEXT NOT NULL,
    company_b_name TEXT NOT NULL,
    transaction_type TEXT NOT NULL,
    execution_status TEXT NOT NULL,
    created_at TEXT NOT NULL,
    payload TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS merger_company_documents (
    analysis_id TEXT NOT NULL,
    company_id TEXT NOT NULL,
    role TEXT NOT NULL,
    document_id TEXT NOT NULL,
    source_filename TEXT NOT NULL,
    provenance TEXT NOT NULL,
    PRIMARY KEY (analysis_id, company_id, document_id)
);
CREATE INDEX IF NOT EXISTS idx_merger_company_docs ON merger_company_documents(analysis_id, role);
"""


def _db_path() -> Path:
    url = get_settings().database_url
    if not url.startswith(_SQLITE_PREFIX):
        raise ValueError(f"Only sqlite URLs are supported, got: {url}")
    return Path(url[len(_SQLITE_PREFIX) :])


@contextmanager
def _connect():
    path = _db_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(path)
    try:
        # Ensure schema upgrades cleanly if older table definition existed
        cols = [r[1] for r in conn.execute("PRAGMA table_info(merger_contexts)").fetchall()]
        if cols and "company_a_id" not in cols:
            conn.execute("DROP TABLE merger_contexts")
        conn.executescript(_MERGER_SCHEMA)
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def _slugify(name: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "_", name.strip().lower()).strip("_")
    return slug[:24] or "company"


def save_analysis_context(ctx: MergerAnalysisContext) -> MergerAnalysisContext:
    """Insert or update a MergerAnalysisContext and its relational document associations in SQLite."""
    # Re-run model validation to keep top-level maps synchronized
    ctx = MergerAnalysisContext.model_validate(ctx.model_dump())
    ctx.updated_at = datetime.now(timezone.utc)
    with _connect() as conn:
        conn.execute(
            "INSERT OR REPLACE INTO merger_contexts VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
            (
                ctx.analysis_id,
                ctx.company_a_id,
                ctx.company_b_id,
                ctx.company_a_name,
                ctx.company_b_name,
                ctx.transaction_type.value,
                ctx.execution_status.value,
                ctx.created_at.isoformat(),
                ctx.model_dump_json(),
            ),
        )
        conn.execute("DELETE FROM merger_company_documents WHERE analysis_id = ?", (ctx.analysis_id,))
        for entity in (ctx.company_a, ctx.company_b):
            for idx, doc_id in enumerate(entity.document_ids):
                fname = entity.source_filenames[idx] if idx < len(entity.source_filenames) else f"{doc_id}.pdf"
                conn.execute(
                    "INSERT OR REPLACE INTO merger_company_documents VALUES (?, ?, ?, ?, ?, ?)",
                    (
                        ctx.analysis_id,
                        entity.company_id,
                        entity.role,
                        doc_id,
                        fname,
                        entity.provenance.value,
                    ),
                )
    return ctx


def create_analysis_context(
    company_a_name: str,
    company_b_name: str,
    transaction_type: TransactionType = TransactionType.MERGER,
    analysis_period: str = "FY2024 (Latest Annual / LTM)",
    company_a_ticker: str | None = None,
    company_b_ticker: str | None = None,
    provenance: DataProvenance = DataProvenance.REAL,
) -> MergerAnalysisContext:
    """Create and persist a new company-isolated MergerAnalysisContext."""
    short_uid = uuid.uuid4().hex[:8]
    analysis_id = f"mna_{short_uid}"
    comp_a_id = f"comp_a_{_slugify(company_a_name)}_{short_uid[:4]}"
    comp_b_id = f"comp_b_{_slugify(company_b_name)}_{short_uid[:4]}"

    a_ticker = company_a_ticker.strip().upper() if company_a_ticker and company_a_ticker.strip() else None
    b_ticker = company_b_ticker.strip().upper() if company_b_ticker and company_b_ticker.strip() else None

    a_sources = [f"Entity: {company_a_name.strip()}"]
    if a_ticker:
        a_sources.append(f"Market Ticker: {a_ticker}")

    b_sources = [f"Entity: {company_b_name.strip()}"]
    if b_ticker:
        b_sources.append(f"Market Ticker: {b_ticker}")

    ctx = MergerAnalysisContext(
        analysis_id=analysis_id,
        company_a_id=comp_a_id,
        company_b_id=comp_b_id,
        company_a_name=company_a_name.strip(),
        company_b_name=company_b_name.strip(),
        company_a=CompanyEntityContext(
            company_id=comp_a_id,
            role="company_a",
            company_name=company_a_name.strip(),
            ticker_symbol=a_ticker,
            source_associations=a_sources,
            provenance=provenance,
        ),
        company_b=CompanyEntityContext(
            company_id=comp_b_id,
            role="company_b",
            company_name=company_b_name.strip(),
            ticker_symbol=b_ticker,
            source_associations=b_sources,
            provenance=provenance,
        ),
        transaction_type=transaction_type,
        analysis_period=analysis_period.strip() or "FY2024 (Latest Annual / LTM)",
        execution_status=AnalysisExecutionStatus.INITIALIZED,
    )
    return save_analysis_context(ctx)


def get_analysis_context(analysis_id: str) -> MergerAnalysisContext | None:
    """Retrieve a persisted MergerAnalysisContext by ID."""
    with _connect() as conn:
        row = conn.execute(
            "SELECT payload FROM merger_contexts WHERE analysis_id = ?",
            (analysis_id,),
        ).fetchone()
    return MergerAnalysisContext.model_validate_json(row[0]) if row else None


def list_analysis_contexts(limit: int = 20) -> list[MergerAnalysisContext]:
    """List recent MergerAnalysisContext records in reverse chronological order."""
    with _connect() as conn:
        rows = conn.execute(
            "SELECT payload FROM merger_contexts ORDER BY created_at DESC LIMIT ?",
            (limit,),
        ).fetchall()
    return [MergerAnalysisContext.model_validate_json(r[0]) for r in rows]


def update_execution_status(
    analysis_id: str,
    status: AnalysisExecutionStatus,
    note: str | None = None,
) -> MergerAnalysisContext:
    """Update the execution_status of an existing MergerAnalysisContext."""
    ctx = get_analysis_context(analysis_id)
    if ctx is None:
        raise ValueError(f"Unknown merger analysis_id: {analysis_id}")
    ctx.execution_status = status
    if note and note not in ctx.notes:
        ctx.notes.append(note)
    return save_analysis_context(ctx)


def attach_company_document(
    analysis_id: str,
    role: Literal["company_a", "company_b"],
    file_bytes: bytes,
    filename: str,
    provenance: DataProvenance | None = None,
) -> MergerAnalysisContext:
    """Ingest a PDF via `document_service.ingest_pdf` and bind its document_id strictly to Company A or B."""
    ctx = get_analysis_context(analysis_id)
    if ctx is None:
        raise ValueError(f"Unknown merger analysis_id: {analysis_id}")

    target_entity = ctx.company_a if role == "company_a" else ctx.company_b
    other_entity = ctx.company_b if role == "company_a" else ctx.company_a
    doc_prov = provenance or target_entity.provenance

    processed = document_service.ingest_pdf(file_bytes, filename, doc_prov)
    retrieval_service.reset_cache()

    doc_id = processed.metadata.document_id
    if doc_id in other_entity.document_ids:
        note = (
            f"Warning: Document '{filename}' ({doc_id}) was uploaded to both "
            f"{ctx.company_a.company_name} and {ctx.company_b.company_name}."
        )
        if note not in ctx.notes:
            ctx.notes.append(note)

    if doc_id not in target_entity.document_ids:
        target_entity.document_ids.append(doc_id)
    if filename not in target_entity.source_filenames:
        target_entity.source_filenames.append(filename)
    src_tag = f"Filing PDF: {filename} ({processed.metadata.num_pages} pp, sha256:{doc_id})"
    if src_tag not in target_entity.source_associations:
        target_entity.source_associations.append(src_tag)

    ctx.execution_status = AnalysisExecutionStatus.DOCUMENTS_INDEXED
    return save_analysis_context(ctx)


def validate_context_isolation(ctx: MergerAnalysisContext) -> ValidationResult:
    """Deterministic guardrail verifying strict company-level separation of IDs, names, and documents."""
    issues: list[ValidationIssue] = []

    if ctx.company_a_id == ctx.company_b_id:
        issues.append(
            ValidationIssue(
                rule="company_id_distinct",
                severity=Severity.ERROR,
                message="Company A and Company B share an identical company_id.",
            )
        )

    if ctx.company_a_name.strip().lower() == ctx.company_b_name.strip().lower():
        issues.append(
            ValidationIssue(
                rule="company_name_distinct",
                severity=Severity.ERROR,
                message=f"Company A and Company B have identical names ('{ctx.company_a_name}').",
            )
        )

    overlap = set(ctx.company_a.document_ids) & set(ctx.company_b.document_ids)
    if overlap:
        issues.append(
            ValidationIssue(
                rule="company_document_disjoint",
                severity=Severity.WARNING,
                message=(
                    f"Document ID(s) {sorted(overlap)} are associated with both "
                    f"{ctx.company_a_name} and {ctx.company_b_name}."
                ),
            )
        )

    for entity in (ctx.company_a, ctx.company_b):
        for doc_id in entity.document_ids:
            if chunk_store.get_document(doc_id) is None:
                issues.append(
                    ValidationIssue(
                        rule="company_document_exists",
                        severity=Severity.ERROR,
                        message=f"Associated document_id '{doc_id}' for {entity.company_name} is missing from chunk_store.",
                    )
                )

    has_error = any(i.severity == Severity.ERROR for i in issues)
    has_warn = any(i.severity == Severity.WARNING for i in issues)
    action = GuardrailAction.BLOCK if has_error else (GuardrailAction.FLAG if has_warn else GuardrailAction.PASS)
    return ValidationResult(passed=not has_error, action=action, issues=issues)


def get_company_chunks(
    ctx: MergerAnalysisContext,
    role: Literal["company_a", "company_b"],
) -> list[DocumentChunk]:
    """Return ONLY the DocumentChunks belonging to the specified company's associated document_ids."""
    entity = ctx.company_a if role == "company_a" else ctx.company_b
    if not entity.document_ids:
        return []
    chunks: list[DocumentChunk] = []
    for doc_id in entity.document_ids:
        chunks.extend(chunk_store.get_chunks(doc_id))
    return chunks


def extract_company_financials(
    ctx: MergerAnalysisContext,
    role: Literal["company_a", "company_b"],
) -> dict[str, ExtractedItem]:
    """Extract balance-sheet and income-statement line items strictly from one company's PDF chunks."""
    chunks = get_company_chunks(ctx, role)
    if not chunks:
        return {}
    return extract_financial_items(chunks)


def search_company_evidence(
    ctx: MergerAnalysisContext,
    role: Literal["company_a", "company_b"],
    query: str,
    top_k: int = 5,
    mode: RetrievalMode = RetrievalMode.HYBRID,
) -> RetrievalResponse:
    """Search indexed evidence strictly scoped to Company A's or Company B's documents.

    If the target company has no associated documents, returns an empty RetrievalResponse
    immediately rather than leaking chunks from the other company or global store.
    """
    entity = ctx.company_a if role == "company_a" else ctx.company_b
    allowed_ids = set(entity.document_ids)
    if not allowed_ids:
        return RetrievalResponse(
            query=query,
            mode=mode,
            top_k=top_k,
            filters=RetrievalFilter(document_ids=[]),
            candidates_considered=0,
            results=[],
        )

    req = RetrievalQuery(
        query=query,
        top_k=top_k,
        mode=mode,
        filters=entity.build_retrieval_filter(),
    )
    resp = retrieval_service.search(req)
    # Post-retrieval invariant check: strip any result whose document_id is not in allowed_ids
    verified_results = [r for r in resp.results if r.document_id in allowed_ids]
    resp.results = verified_results
    return resp


def search_company_evidence_verified(
    ctx: MergerAnalysisContext,
    role: Literal["company_a", "company_b"],
    query: str,
    top_k: int = 5,
    mode: RetrievalMode = RetrievalMode.HYBRID,
) -> ScopedRetrievalResponse:
    """Execute company-scoped retrieval and return a ScopedRetrievalResponse with isolation audit."""
    entity = ctx.company_a if role == "company_a" else ctx.company_b
    other_entity = ctx.company_b if role == "company_a" else ctx.company_a
    retrieval = search_company_evidence(ctx, role, query, top_k=top_k, mode=mode)
    isolation_val = validate_context_isolation(ctx)

    leaked = [r.document_id for r in retrieval.results if r.document_id in set(other_entity.document_ids)]
    if leaked and not (set(entity.document_ids) & set(other_entity.document_ids)):
        isolation_val.passed = False
        isolation_val.action = GuardrailAction.BLOCK
        isolation_val.issues.append(
            ValidationIssue(
                rule="cross_company_retrieval_leak",
                severity=Severity.ERROR,
                message=f"Cross-company document leak detected: {leaked}",
            )
        )

    return ScopedRetrievalResponse(
        analysis_id=ctx.analysis_id,
        company_id=entity.company_id,
        company_name=entity.company_name,
        role=role,
        allowed_document_ids=list(entity.document_ids),
        retrieval=retrieval,
        isolation_validation=isolation_val,
    )
