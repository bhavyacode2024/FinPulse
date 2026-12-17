"""SQLite storage for processed documents and chunks (standard-library sqlite3).

Each row keeps the full pydantic JSON in `payload` plus indexed columns
(document_id, filename, page) for filtering, so schemas and storage can't drift apart.
"""

import sqlite3
from contextlib import contextmanager
from pathlib import Path

from app.config import get_settings
from app.schemas.document import DocumentChunk, DocumentMetadata, ProcessedDocument

_SQLITE_PREFIX = "sqlite:///"

_SCHEMA = """
CREATE TABLE IF NOT EXISTS documents (
    document_id TEXT PRIMARY KEY,
    source_filename TEXT NOT NULL,
    payload TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS chunks (
    chunk_id TEXT PRIMARY KEY,
    document_id TEXT NOT NULL REFERENCES documents(document_id),
    source_filename TEXT NOT NULL,
    page_number INTEGER NOT NULL,
    chunk_index INTEGER NOT NULL,
    payload TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_chunks_doc_page ON chunks(document_id, page_number);
"""


def _db_path() -> Path:
    url = get_settings().database_url
    if not url.startswith(_SQLITE_PREFIX):
        raise ValueError(f"Only sqlite URLs are supported for now, got: {url}")
    return Path(url[len(_SQLITE_PREFIX):])


@contextmanager
def _connect():
    path = _db_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(path)
    try:
        conn.executescript(_SCHEMA)
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def save_document(doc: ProcessedDocument) -> None:
    """Insert (or replace) a document and all its chunks."""
    meta = doc.metadata
    with _connect() as conn:
        conn.execute("DELETE FROM chunks WHERE document_id = ?", (meta.document_id,))
        conn.execute(
            "INSERT OR REPLACE INTO documents VALUES (?, ?, ?)",
            (meta.document_id, meta.source_filename, meta.model_dump_json()),
        )
        conn.executemany(
            "INSERT INTO chunks VALUES (?, ?, ?, ?, ?, ?)",
            [
                (c.chunk_id, c.document_id, c.source_filename, c.page_number, c.chunk_index, c.model_dump_json())
                for c in doc.chunks
            ],
        )


def list_documents() -> list[DocumentMetadata]:
    with _connect() as conn:
        rows = conn.execute("SELECT payload FROM documents ORDER BY rowid").fetchall()
    return [DocumentMetadata.model_validate_json(r[0]) for r in rows]


def get_document(document_id: str) -> DocumentMetadata | None:
    with _connect() as conn:
        row = conn.execute("SELECT payload FROM documents WHERE document_id = ?", (document_id,)).fetchone()
    return DocumentMetadata.model_validate_json(row[0]) if row else None


def get_chunks(document_id: str, page_number: int | None = None) -> list[DocumentChunk]:
    sql = "SELECT payload FROM chunks WHERE document_id = ?"
    params: list = [document_id]
    if page_number is not None:
        sql += " AND page_number = ?"
        params.append(page_number)
    sql += " ORDER BY chunk_index"
    with _connect() as conn:
        rows = conn.execute(sql, params).fetchall()
    return [DocumentChunk.model_validate_json(r[0]) for r in rows]


def get_all_chunks() -> list[DocumentChunk]:
    """Every stored chunk (used to build retrieval indexes), in insertion order."""
    with _connect() as conn:
        rows = conn.execute("SELECT payload FROM chunks ORDER BY rowid").fetchall()
    return [DocumentChunk.model_validate_json(r[0]) for r in rows]
