"""PDF extraction: PyMuPDF for text blocks, pdfplumber for tables.

Page numbers are 1-based and preserved on every extracted page. Text that lies
inside a detected table is removed from the page text so numbers are not
duplicated between a text chunk and a table chunk.
"""

from pathlib import Path

import pymupdf  # PyMuPDF
import pdfplumber

from app.document.normalizer import normalize_cell, normalize_text
from app.schemas.document import ExtractedDocument, ExtractedPage, ExtractedTable


class DocumentProcessingError(Exception):
    """Raised when a file is not a readable PDF."""


def _extract_tables(plumber_page) -> list[ExtractedTable]:
    tables: list[ExtractedTable] = []
    for table in plumber_page.find_tables():
        rows = [[normalize_cell(c) for c in row] for row in table.extract()]
        rows = [row for row in rows if any(row)]  # drop fully empty rows
        # A real table has a header plus at least one row, and 2+ columns.
        if len(rows) >= 2 and max(len(r) for r in rows) >= 2:
            tables.append(ExtractedTable(rows=rows, bbox=tuple(table.bbox)))
    return tables


def _inside(x: float, y: float, bbox: tuple[float, float, float, float]) -> bool:
    x0, top, x1, bottom = bbox
    return x0 <= x <= x1 and top <= y <= bottom


def _text_outside_tables(pymupdf_page, table_bboxes: list[tuple]) -> str:
    """Normalized text blocks in reading order, skipping blocks inside tables."""
    paragraphs = []
    for x0, y0, x1, y1, text, _block_no, block_type in pymupdf_page.get_text("blocks", sort=True):
        if block_type != 0:  # 0 = text block, 1 = image block
            continue
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        if any(_inside(cx, cy, bbox) for bbox in table_bboxes):
            continue
        cleaned = normalize_text(text)
        if cleaned:
            paragraphs.append(cleaned)
    return "\n\n".join(paragraphs)


def _clean(value: str | None) -> str | None:
    return value.strip() or None if value else None


def extract_pdf(pdf_path: Path | str) -> ExtractedDocument:
    """Extract normalized text and tables for every page of a PDF."""
    pages: list[ExtractedPage] = []
    try:
        with pymupdf.open(pdf_path) as doc, pdfplumber.open(pdf_path) as plumber:
            info = doc.metadata or {}
            for index, pymupdf_page in enumerate(doc):
                tables = _extract_tables(plumber.pages[index])
                text = _text_outside_tables(pymupdf_page, [t.bbox for t in tables])
                pages.append(ExtractedPage(page_number=index + 1, text=text, tables=tables))
            num_pages = doc.page_count
    except Exception as exc:  # corrupt / encrypted / not a PDF
        raise DocumentProcessingError(f"Could not read PDF: {exc}") from exc

    return ExtractedDocument(
        num_pages=num_pages,
        pdf_title=_clean(info.get("title")),
        pdf_author=_clean(info.get("author")),
        pdf_creation_date=_clean(info.get("creationDate")),
        pages=pages,
    )
