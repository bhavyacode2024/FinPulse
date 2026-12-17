"""Pure PDF -> ProcessedDocument pipeline (no storage, no HTTP)."""

import hashlib
from pathlib import Path

from app.document.chunker import DEFAULT_MAX_CHARS, chunk_pages
from app.document.extractor import extract_pdf
from app.schemas.base import DataProvenance
from app.schemas.document import ChunkType, DocumentMetadata, ProcessedDocument


def process_pdf(
    pdf_path: Path | str,
    source_filename: str,
    provenance: DataProvenance = DataProvenance.REAL,
    max_chars: int = DEFAULT_MAX_CHARS,
) -> ProcessedDocument:
    pdf_path = Path(pdf_path)
    data = pdf_path.read_bytes()
    sha256 = hashlib.sha256(data).hexdigest()
    document_id = sha256[:16]

    extracted = extract_pdf(pdf_path)
    chunks = chunk_pages(document_id, source_filename, extracted.pages, provenance, max_chars)

    warnings = [
        f"Page {p.page_number} has no extractable text or tables "
        "(possibly a scanned image; OCR is not implemented)."
        for p in extracted.pages
        if not p.text and not p.tables
    ]

    metadata = DocumentMetadata(
        document_id=document_id,
        source_filename=source_filename,
        sha256=sha256,
        file_size_bytes=len(data),
        num_pages=extracted.num_pages,
        num_chunks=len(chunks),
        num_tables=sum(1 for c in chunks if c.chunk_type == ChunkType.TABLE),
        pdf_title=extracted.pdf_title,
        pdf_author=extracted.pdf_author,
        pdf_creation_date=extracted.pdf_creation_date,
        provenance=provenance,
    )
    return ProcessedDocument(metadata=metadata, chunks=chunks, warnings=warnings)
