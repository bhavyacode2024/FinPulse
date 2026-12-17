from fastapi import APIRouter, File, Form, HTTPException, UploadFile

from app.document.extractor import DocumentProcessingError
from app.schemas.base import DataProvenance
from app.schemas.document import DocumentChunk, DocumentMetadata, UploadResponse
from app.services import chunk_store, document_service

router = APIRouter(prefix="/documents", tags=["documents"])


@router.post("/upload", response_model=UploadResponse)
def upload_document(
    file: UploadFile = File(...),
    provenance: DataProvenance = Form(DataProvenance.REAL),
) -> UploadResponse:
    """Upload a PDF. Set provenance to `synthetic` or `prototype` for non-real data."""
    try:
        doc = document_service.ingest_pdf(file.file.read(), file.filename or "", provenance)
    except DocumentProcessingError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    return UploadResponse(metadata=doc.metadata, warnings=doc.warnings)


@router.get("", response_model=list[DocumentMetadata])
def list_documents() -> list[DocumentMetadata]:
    return chunk_store.list_documents()


@router.get("/{document_id}/chunks", response_model=list[DocumentChunk])
def get_document_chunks(document_id: str, page: int | None = None) -> list[DocumentChunk]:
    if chunk_store.get_document(document_id) is None:
        raise HTTPException(status_code=404, detail="Document not found.")
    return chunk_store.get_chunks(document_id, page_number=page)
