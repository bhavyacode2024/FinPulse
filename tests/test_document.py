from pathlib import Path

from fastapi.testclient import TestClient

from app.document.chunker import chunk_pages
from app.document.normalizer import normalize_text
from app.document.pipeline import process_pdf
from app.main import app
from app.schemas.base import DataProvenance
from app.schemas.document import ChunkType, ExtractedPage

SAMPLE_PDF = Path(__file__).resolve().parent.parent / "data" / "synthetic" / "sample_filing.pdf"


# ---------- normalizer ----------

def test_normalizer_cleans_text_without_touching_numbers():
    raw = "Total  liabil-\nities were \u2212$1,250.5 million.\u00a0\ufb01nal\n\n\n\nNext   paragraph"
    assert normalize_text(raw) == "Total liabilities were -$1,250.5 million. final\n\nNext paragraph"


# ---------- chunker ----------

def test_chunker_respects_max_chars_and_keeps_page_numbers():
    long_text = " ".join(f"Sentence number {i} about risk." for i in range(60))
    pages = [ExtractedPage(page_number=7, text=long_text)]
    chunks = chunk_pages("doc1", "f.pdf", pages, DataProvenance.SYNTHETIC, max_chars=200)
    assert len(chunks) > 1
    assert all(c.page_number == 7 and c.source_filename == "f.pdf" for c in chunks)
    assert all(c.char_count <= 200 for c in chunks)


# ---------- pipeline on the synthetic sample ----------

def test_pipeline_extracts_text_tables_and_page_metadata():
    doc = process_pdf(SAMPLE_PDF, "sample_filing.pdf", DataProvenance.SYNTHETIC)
    assert doc.metadata.num_pages == 3
    assert doc.metadata.provenance == DataProvenance.SYNTHETIC
    assert not doc.warnings

    # Every chunk keeps filename + a valid page number.
    assert all(c.source_filename == "sample_filing.pdf" for c in doc.chunks)
    assert {c.page_number for c in doc.chunks} == {1, 2, 3}

    tables = [c for c in doc.chunks if c.chunk_type == ChunkType.TABLE]
    assert len(tables) == 1 and tables[0].page_number == 2
    assert tables[0].table_rows[1] == ["Total assets", "1,000.0", "950.0"]

    # Table numbers must not be duplicated inside text chunks.
    text_chunks = [c for c in doc.chunks if c.chunk_type == ChunkType.TEXT]
    assert not any("1,000.0" in c.text for c in text_chunks)
    assert any("Risk Factors" in c.text and c.page_number == 1 for c in text_chunks)


# ---------- API ----------

def test_upload_list_and_fetch_chunks(isolated_storage):
    client = TestClient(app)
    with SAMPLE_PDF.open("rb") as f:
        resp = client.post(
            "/documents/upload",
            files={"file": ("sample_filing.pdf", f, "application/pdf")},
            data={"provenance": "synthetic"},
        )
    assert resp.status_code == 200
    meta = resp.json()["metadata"]
    assert meta["num_chunks"] == 4 and meta["provenance"] == "synthetic"

    assert [d["document_id"] for d in client.get("/documents").json()] == [meta["document_id"]]

    chunks = client.get(f"/documents/{meta['document_id']}/chunks").json()
    assert len(chunks) == 4
    assert all(c["source_filename"] == "sample_filing.pdf" and c["page_number"] >= 1 for c in chunks)

    page2 = client.get(f"/documents/{meta['document_id']}/chunks", params={"page": 2}).json()
    assert {c["page_number"] for c in page2} == {2}


def test_reupload_same_file_does_not_duplicate(isolated_storage):
    client = TestClient(app)
    for _ in range(2):
        with SAMPLE_PDF.open("rb") as f:
            client.post("/documents/upload", files={"file": ("sample_filing.pdf", f, "application/pdf")})
    docs = client.get("/documents").json()
    assert len(docs) == 1
    assert len(client.get(f"/documents/{docs[0]['document_id']}/chunks").json()) == 4


def test_upload_rejects_non_pdf_and_unknown_document(isolated_storage):
    client = TestClient(app)
    bad_ext = client.post("/documents/upload", files={"file": ("notes.txt", b"hello", "text/plain")})
    assert bad_ext.status_code == 400
    fake_pdf = client.post("/documents/upload", files={"file": ("fake.pdf", b"not a pdf", "application/pdf")})
    assert fake_pdf.status_code == 400
    assert client.get("/documents/doesnotexist/chunks").status_code == 404
