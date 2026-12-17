"""Table extraction and normalization utilities for financial documents."""

from app.document.chunker import _split_table_rows, _row_text
from app.document.extractor import _extract_tables
from app.document.normalizer import normalize_cell
from app.schemas.document import ExtractedTable

__all__ = [
    "ExtractedTable",
    "normalize_cell",
    "extract_tables",
    "split_table_rows",
    "row_text",
]

extract_tables = _extract_tables
split_table_rows = _split_table_rows
row_text = _row_text
