"""Schemas for the Document Intelligence module (Phase 2).

Every DocumentChunk keeps its source filename and 1-based page number so any
downstream number can be traced back to the exact page it came from.
"""

from datetime import datetime, timezone
from enum import Enum

from pydantic import Field

from app.schemas.base import DataProvenance, FinPulseModel


class ChunkType(str, Enum):
    TEXT = "text"
    TABLE = "table"


class ExtractedTable(FinPulseModel):
    rows: list[list[str]]  # first row is treated as the header
    bbox: tuple[float, float, float, float]  # x0, top, x1, bottom (PDF points)


class ExtractedPage(FinPulseModel):
    page_number: int = Field(ge=1)
    text: str  # normalized text, with table regions removed
    tables: list[ExtractedTable] = Field(default_factory=list)


class ExtractedDocument(FinPulseModel):
    num_pages: int
    pdf_title: str | None = None
    pdf_author: str | None = None
    pdf_creation_date: str | None = None
    pages: list[ExtractedPage]


class DocumentChunk(FinPulseModel):
    chunk_id: str
    document_id: str
    source_filename: str = Field(min_length=1)
    page_number: int = Field(ge=1)
    chunk_index: int = Field(ge=0)  # running index within the document
    chunk_type: ChunkType
    text: str = Field(min_length=1)
    table_rows: list[list[str]] | None = None  # structured copy for table chunks
    char_count: int = Field(ge=1)
    provenance: DataProvenance


class DocumentMetadata(FinPulseModel):
    document_id: str  # first 16 hex chars of the file's SHA-256
    source_filename: str
    sha256: str
    file_size_bytes: int
    num_pages: int
    num_chunks: int
    num_tables: int
    pdf_title: str | None = None
    pdf_author: str | None = None
    pdf_creation_date: str | None = None
    provenance: DataProvenance
    processed_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


class ProcessedDocument(FinPulseModel):
    metadata: DocumentMetadata
    chunks: list[DocumentChunk]
    warnings: list[str] = Field(default_factory=list)


class UploadResponse(FinPulseModel):
    metadata: DocumentMetadata
    warnings: list[str] = Field(default_factory=list)
