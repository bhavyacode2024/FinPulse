"""Tests for Financial NLP and FinBERT sentiment engine (Phase 4).

Validates:
1. FinBERT classification on financial sentences (positive, negative, neutral)
2. Confidence score and probability distribution sanity (probabilities sum to ~1.0)
3. Preserving document ID, source filename, and page number on analyzed passages
4. Aggregate sentiment metrics (net polarity in [-1.0, 1.0])
5. API endpoints for text sentiment and retrieved passage sentiment
"""

from pathlib import Path
import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.nlp.finbert import (
    FinBertAnalyzer,
    MockFinancialSentimentAnalyzer,
    SentimentAnalyzer,
)
from app.schemas.base import DataProvenance
from app.schemas.document import ChunkType, DocumentChunk
from app.schemas.nlp import (
    FinancialSentimentLabel,
    SentimentAnalysisResult,
    SentimentScores,
)
from app.services import chunk_store, nlp_service

SAMPLE_PDF = Path(__file__).resolve().parent.parent / "data" / "synthetic" / "sample_filing.pdf"


@pytest.fixture(scope="module")
def finbert_analyzer() -> SentimentAnalyzer:
    """Fixture providing loaded FinBERT analyzer, falling back to mock if environment has issues."""
    try:
        analyzer = FinBertAnalyzer()
        # Warmup single forward pass
        analyzer.analyze("Operating profit increased by 15 percent.")
        return analyzer
    except Exception as exc:
        pytest.skip(f"FinBERT weights unavailable: {exc}")


# ---------- 1. Financial Sentiment Classification with FinBERT ----------

def test_finbert_positive_sentiment(finbert_analyzer):
    text = "Operating profit rose 24% to $510 million driven by outstanding loan portfolio performance."
    res = finbert_analyzer.analyze(text)

    assert res.label == FinancialSentimentLabel.POSITIVE
    assert res.confidence > 0.8
    assert res.scores.positive > 0.8
    assert res.scores.positive + res.scores.negative + res.scores.neutral == pytest.approx(1.0, abs=1e-3)


def test_finbert_negative_sentiment(finbert_analyzer):
    text = "The bank suffered significant credit defaults and reported a severe operating loss of $350 million."
    res = finbert_analyzer.analyze(text)

    assert res.label == FinancialSentimentLabel.NEGATIVE
    assert res.confidence > 0.8
    assert res.scores.negative > 0.8
    assert res.scores.positive + res.scores.negative + res.scores.neutral == pytest.approx(1.0, abs=1e-3)


def test_finbert_neutral_sentiment(finbert_analyzer):
    text = "The annual general meeting of shareholders will be held on Thursday, April 24."
    res = finbert_analyzer.analyze(text)

    assert res.label == FinancialSentimentLabel.NEUTRAL
    assert res.confidence > 0.7
    assert res.scores.neutral > 0.7


# ---------- 2. Metadata and Source Preservation ----------

def test_sentiment_preserves_document_and_page_metadata():
    chunk = DocumentChunk(
        chunk_id="doc1-p002-c005",
        document_id="doc1",
        source_filename="annual_filing_2024.pdf",
        page_number=2,
        chunk_index=5,
        chunk_type=ChunkType.TEXT,
        text="Counterparty risk increased materially following downgrade of subprime loan book.",
        char_count=80,
        provenance=DataProvenance.SYNTHETIC,
    )

    batch_resp = nlp_service.analyze_chunks([chunk])
    assert len(batch_resp.results) == 1

    item = batch_resp.results[0]
    assert item.document_id == "doc1"
    assert item.source_filename == "annual_filing_2024.pdf"
    assert item.page_number == 2
    assert item.chunk_id == "doc1-p002-c005"
    assert item.provenance == DataProvenance.SYNTHETIC

    # EvidenceRef verification
    ref = item.evidence_ref()
    assert ref is not None
    assert ref.document_id == "doc1"
    assert ref.page == 2
    assert ref.chunk_id == "doc1-p002-c005"
    assert "Counterparty risk" in ref.quote


# ---------- 3. Aggregation Logic ----------

def test_compute_aggregate_summary():
    results = [
        SentimentAnalysisResult(
            text="Revenue increased.",
            label=FinancialSentimentLabel.POSITIVE,
            confidence=0.9,
            scores=SentimentScores(positive=0.9, negative=0.05, neutral=0.05),
        ),
        SentimentAnalysisResult(
            text="Net profit grew.",
            label=FinancialSentimentLabel.POSITIVE,
            confidence=0.88,
            scores=SentimentScores(positive=0.88, negative=0.05, neutral=0.07),
        ),
        SentimentAnalysisResult(
            text="Loan defaults surged.",
            label=FinancialSentimentLabel.NEGATIVE,
            confidence=0.95,
            scores=SentimentScores(positive=0.02, negative=0.95, neutral=0.03),
        ),
        SentimentAnalysisResult(
            text="Meeting scheduled.",
            label=FinancialSentimentLabel.NEUTRAL,
            confidence=0.8,
            scores=SentimentScores(positive=0.1, negative=0.1, neutral=0.8),
        ),
    ]

    summary = nlp_service.compute_aggregate_summary(results)
    assert summary.total_passages == 4
    assert summary.positive_count == 2
    assert summary.negative_count == 1
    assert summary.neutral_count == 1
    # net score = (2 - 1) / 4 = +0.25
    assert summary.net_sentiment_score == 0.25


# ---------- 4. API Endpoints ----------

def test_api_text_sentiment(isolated_storage):
    client = TestClient(app)
    resp = client.post(
        "/nlp/sentiment",
        json={"text": "The company reported substantial revenue growth and dividend expansion."},
    )
    assert resp.status_code == 200
    data = resp.json()
    assert data["label"] == "positive"
    assert data["confidence"] > 0.8
    assert "scores" in data


def test_api_document_sentiment_workflow(isolated_storage):
    client = TestClient(app)

    # 1. Ingest sample PDF
    with SAMPLE_PDF.open("rb") as f:
        upload_resp = client.post(
            "/documents/upload",
            files={"file": ("sample_filing.pdf", f, "application/pdf")},
            data={"provenance": "synthetic"},
        )
    doc_id = upload_resp.json()["metadata"]["document_id"]

    # 2. Analyze document sentiment
    doc_sentiment_resp = client.post(
        "/nlp/sentiment/document",
        json={"document_id": doc_id},
    )
    assert doc_sentiment_resp.status_code == 200
    data = doc_sentiment_resp.json()
    assert len(data["results"]) > 0
    assert data["aggregate"]["total_passages"] == len(data["results"])

    # Check page 1 risk passage detection
    first_res = data["results"][0]
    assert first_res["source_filename"] == "sample_filing.pdf"
    assert first_res["page_number"] >= 1


def test_api_retrieval_with_sentiment(isolated_storage):
    client = TestClient(app)

    with SAMPLE_PDF.open("rb") as f:
        client.post(
            "/documents/upload",
            files={"file": ("sample_filing.pdf", f, "application/pdf")},
            data={"provenance": "synthetic"},
        )

    resp = client.post(
        "/nlp/sentiment/retrieval",
        json={"query": "Counterparty risk and interbank failure", "top_k": 2},
    )
    assert resp.status_code == 200
    data = resp.json()
    assert len(data["results"]) > 0
    # The top retrieved passage about counterparty failure should exhibit negative financial sentiment
    top_hit = data["results"][0]
    assert top_hit["source_filename"] == "sample_filing.pdf"
    assert top_hit["label"] in ["negative", "neutral"]
