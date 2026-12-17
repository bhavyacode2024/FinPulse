"""Tests for hybrid retrieval.

The corpus below is SYNTHETIC test data written for these tests (invented sentences and numbers).

Two embedders are used:
- `ConceptEmbedder`: a tiny deterministic stub that maps synonyms to shared dimensions. It lets us
  test the retrieval PLUMBING (vector path finds chunks with zero word overlap, fusion, filters)
  quickly and offline. It is NOT evidence that real semantic search works.
- The real sentence-transformers model: used in `test_real_model_*`, which is skipped automatically
  if the model cannot be loaded (e.g. first run without network).
"""

from pathlib import Path

import numpy as np
import pytest
from fastapi.testclient import TestClient
from pydantic import ValidationError

from app.main import app
from app.retrieval.bm25 import tokenize
from app.retrieval.embedder import SentenceTransformerEmbedder
from app.retrieval.hybrid import HybridRetriever
from app.schemas.base import DataProvenance
from app.schemas.document import ChunkType, DocumentChunk
from app.schemas.retrieval import RetrievalFilter, RetrievalMode, RetrievalQuery
from app.services import retrieval_service

SAMPLE_PDF = Path(__file__).resolve().parent.parent / "data" / "synthetic" / "sample_filing.pdf"

_CONCEPTS = {
    "credit": "borrower borrowers loan loans default repay repaid lender lenders credit losses",
    "capital": "capital equity tier cet1 ratio regulatory minimum",
    "market": "value risk var loss confidence horizon",
    "property": "office lease headquarters building",
    "balance": "total assets liabilities fy2024 fy2023",
}
_WORD_TO_DIM = {w: i for i, words in enumerate(_CONCEPTS.values()) for w in words.split()}


class ConceptEmbedder:
    def embed(self, texts: list[str]) -> np.ndarray:
        out = np.zeros((len(texts), len(_CONCEPTS)), dtype=np.float32)
        for row, text in enumerate(texts):
            for token in tokenize(text):
                if token in _WORD_TO_DIM:
                    out[row, _WORD_TO_DIM[token]] += 1
        norms = np.linalg.norm(out, axis=1, keepdims=True)
        norms[norms == 0] = 1
        return out / norms


def make_chunk(index, text, filename="report_a.pdf", page=1, doc="docA",
               chunk_type=ChunkType.TEXT, provenance=DataProvenance.SYNTHETIC) -> DocumentChunk:
    return DocumentChunk(
        chunk_id=f"{doc}-c{index}", document_id=doc, source_filename=filename, page_number=page,
        chunk_index=index, chunk_type=chunk_type, text=text, char_count=len(text), provenance=provenance,
    )


CHUNKS = [
    make_chunk(0, "The Common Equity Tier 1 (CET1) ratio was 12.4% at year end, above the regulatory minimum.", page=3),
    make_chunk(1, "Borrowers may fail to repay their loans, which would cause credit losses for the bank.", page=5),
    make_chunk(2, "Value at Risk (VaR) at the 99% confidence level estimates the maximum loss over a ten day horizon.", page=7),
    make_chunk(3, "Our office lease in the headquarters building expires in 2031.",
               filename="lease.pdf", page=2, doc="docB", provenance=DataProvenance.PROTOTYPE),
    make_chunk(4, "Item | FY2024 | FY2023\nTotal assets | 1,000.0 | 950.0", page=2, chunk_type=ChunkType.TABLE),
]
BY_ID = {c.chunk_id: c for c in CHUNKS}


@pytest.fixture(scope="module")
def retriever() -> HybridRetriever:
    return HybridRetriever(CHUNKS, ConceptEmbedder())


def search(retriever, query, **kwargs):
    return retriever.retrieve(RetrievalQuery(query=query, **kwargs))


# ---------- 1. exact financial terminology ----------

def test_exact_terminology_found_by_bm25_and_hybrid(retriever):
    for mode in (RetrievalMode.BM25, RetrievalMode.HYBRID):
        top = search(retriever, "CET1 ratio", mode=mode).results[0]
        assert top.chunk_id == "docA-c0", mode

    top = search(retriever, "Value at Risk VaR 99% confidence", mode=RetrievalMode.BM25).results[0]
    assert top.chunk_id == "docA-c2"


def test_exact_number_matches_table_chunk(retriever):
    top = search(retriever, "total assets 1,000.0", mode=RetrievalMode.BM25).results[0]
    assert top.chunk_id == "docA-c4"
    assert top.chunk_type == ChunkType.TABLE


def test_bm25_ignores_chunks_with_no_matching_terms(retriever):
    assert search(retriever, "cryptocurrency staking", mode=RetrievalMode.BM25).results == []


# ---------- 2. semantic retrieval ----------

SEMANTIC_QUERY = "danger that a lender will not be repaid"  # no content words shared with the target chunk


def test_vector_path_finds_chunk_with_zero_word_overlap(retriever):
    # Pipeline test with the stub embedder: lexical search finds nothing, vector search finds the right chunk.
    assert search(retriever, SEMANTIC_QUERY, mode=RetrievalMode.BM25).results == []
    top = search(retriever, SEMANTIC_QUERY, mode=RetrievalMode.VECTOR).results[0]
    assert top.chunk_id == "docA-c1"
    assert top.vector_score == pytest.approx(1.0, abs=1e-5)
    assert top.bm25_score is None
    # Hybrid mode must still surface it.
    assert search(retriever, SEMANTIC_QUERY).results[0].chunk_id == "docA-c1"


def test_hybrid_boosts_chunk_found_by_both_retrievers(retriever):
    top = search(retriever, "CET1 capital ratio").results[0]
    assert top.chunk_id == "docA-c0"
    assert top.bm25_rank == 1 and top.vector_rank == 1
    assert top.score == pytest.approx(2 / 61)  # RRF: 1/(60+1) from each retriever


@pytest.fixture(scope="module")
def real_embedder():
    embedder = SentenceTransformerEmbedder("sentence-transformers/all-MiniLM-L6-v2")
    try:
        embedder.embed(["warm up"])
    except Exception as exc:  # model not downloaded / offline
        pytest.skip(f"Real embedding model unavailable: {exc}")
    return embedder


def test_real_model_semantic_retrieval(real_embedder):
    real = HybridRetriever(CHUNKS, real_embedder)
    top = search(real, SEMANTIC_QUERY, mode=RetrievalMode.VECTOR).results[0]
    assert top.chunk_id == "docA-c1"
    top = search(real, "how much could the portfolio lose in a bad market scenario", mode=RetrievalMode.VECTOR).results[0]
    assert top.chunk_id == "docA-c2"


# ---------- 3. source / page metadata preservation ----------

def test_every_result_keeps_source_filename_and_page(retriever):
    response = search(retriever, "risk loss ratio assets lease", top_k=10, mode=RetrievalMode.HYBRID)
    assert response.results
    for r in response.results:
        original = BY_ID[r.chunk_id]
        assert r.source_filename == original.source_filename
        assert r.page_number == original.page_number >= 1
        assert r.document_id == original.document_id
        assert r.provenance == original.provenance
        ref = r.evidence_ref()
        assert ref.page == original.page_number and ref.chunk_id == r.chunk_id


def test_top_k_is_respected_and_ranks_are_sequential(retriever):
    results = search(retriever, "risk loss ratio assets lease", top_k=2).results
    assert len(results) == 2
    assert [r.rank for r in results] == [1, 2]
    assert results[0].score >= results[1].score


@pytest.mark.parametrize("mode", list(RetrievalMode))
def test_metadata_filters(retriever, mode):
    def ids(**f):
        resp = search(retriever, "ratio assets lease risk loan", top_k=10, mode=mode, filters=RetrievalFilter(**f))
        return {r.chunk_id for r in resp.results}

    assert ids(document_ids=["docB"]) <= {"docB-c3"}
    assert ids(source_filenames=["lease.pdf"]) <= {"docB-c3"}
    assert ids(chunk_types=[ChunkType.TABLE]) <= {"docA-c4"}
    assert ids(provenance=[DataProvenance.PROTOTYPE]) <= {"docB-c3"}
    assert all(BY_ID[i].page_number >= 5 for i in ids(min_page=5))
    assert all(BY_ID[i].page_number <= 2 for i in ids(max_page=2))


def test_filter_leaves_no_candidates_returns_empty(retriever):
    resp = search(retriever, "CET1 ratio", filters=RetrievalFilter(document_ids=["nope"]))
    assert resp.results == [] and resp.candidates_considered == 0


def test_invalid_page_range_rejected():
    with pytest.raises(ValidationError):
        RetrievalFilter(min_page=5, max_page=2)


# ---------- API (stub embedder, real extracted sample PDF) ----------

def test_search_api_over_uploaded_pdf(isolated_storage, monkeypatch):
    retrieval_service.reset_cache()
    monkeypatch.setattr(retrieval_service, "get_embedder", lambda: ConceptEmbedder())
    client = TestClient(app)

    # Empty corpus -> empty results, no crash.
    assert client.post("/retrieval/search", json={"query": "total assets"}).json()["results"] == []

    with SAMPLE_PDF.open("rb") as f:
        client.post("/documents/upload", files={"file": ("sample_filing.pdf", f, "application/pdf")},
                    data={"provenance": "synthetic"})

    body = client.post("/retrieval/search", json={"query": "total assets 1,000.0 950.0", "top_k": 3}).json()
    top = body["results"][0]
    assert top["source_filename"] == "sample_filing.pdf" and top["page_number"] == 2
    assert top["chunk_type"] == "table" and top["provenance"] == "synthetic"

    body = client.post("/retrieval/search", json={
        "query": "interest rate risk", "filters": {"min_page": 3}}).json()
    assert all(r["page_number"] >= 3 for r in body["results"])

    assert client.post("/retrieval/search", json={"query": "x", "top_k": 0}).status_code == 422
    retrieval_service.reset_cache()
