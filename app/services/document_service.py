"""Upload handling: validate -> save raw PDF -> process -> store chunks."""

from pathlib import Path
import uuid

from app.config import get_settings
from app.document.extractor import DocumentProcessingError
from app.document.pipeline import process_pdf
from app.schemas.base import DataProvenance
from app.schemas.document import ProcessedDocument
from app.services import chunk_store


def ingest_pdf(file_bytes: bytes, filename: str, provenance: DataProvenance) -> ProcessedDocument:
    settings = get_settings()

    safe_name = Path(filename or "").name  # strip any directory parts from the client name
    if not safe_name.lower().endswith(".pdf"):
        raise DocumentProcessingError("Only .pdf files are accepted.")
    if not file_bytes.startswith(b"%PDF"):
        raise DocumentProcessingError("File content is not a valid PDF.")
    if len(file_bytes) > settings.max_upload_mb * 1024 * 1024:
        raise DocumentProcessingError(f"File exceeds the {settings.max_upload_mb} MB limit.")

    raw_dir = Path(settings.data_dir) / "raw"
    raw_dir.mkdir(parents=True, exist_ok=True)
    tmp_path = raw_dir / f"_incoming_{uuid.uuid4().hex}.pdf"
    tmp_path.write_bytes(file_bytes)
    try:
        doc = process_pdf(tmp_path, source_filename=safe_name, provenance=provenance)
    except Exception:
        tmp_path.unlink(missing_ok=True)
        raise
    # Keep the original under its content-derived id (re-uploading the same file overwrites it).
    tmp_path.replace(raw_dir / f"{doc.metadata.document_id}.pdf")

    chunk_store.save_document(doc)
    return doc
