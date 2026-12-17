"""Split extracted pages into DocumentChunks.

Rules (kept simple on purpose):
- A chunk never spans two pages, so page_number is always exact.
- Text chunks pack whole paragraphs up to `max_chars`; oversized paragraphs are
  split on sentences, then on words.
- Each table becomes its own chunk(s); large tables split by rows with the header repeated.
"""

import re

from app.schemas.base import DataProvenance
from app.schemas.document import ChunkType, DocumentChunk, ExtractedPage

DEFAULT_MAX_CHARS = 1000
_SENTENCE_SPLIT = re.compile(r"(?<=[.!?])\s+")


def _split_long_paragraph(paragraph: str, max_chars: int) -> list[str]:
    pieces: list[str] = []
    current = ""
    for sentence in _SENTENCE_SPLIT.split(paragraph):
        while len(sentence) > max_chars:  # single sentence too long: cut on a space
            cut = sentence.rfind(" ", 0, max_chars)
            if cut <= 0:
                cut = max_chars
            head, sentence = sentence[:cut].strip(), sentence[cut:].strip()
            if current:
                pieces.append(current)
                current = ""
            pieces.append(head)
        if not sentence:
            continue
        candidate = f"{current} {sentence}".strip()
        if len(candidate) <= max_chars:
            current = candidate
        else:
            if current:
                pieces.append(current)
            current = sentence
    if current:
        pieces.append(current)
    return pieces


def _pack_paragraphs(text: str, max_chars: int) -> list[str]:
    chunks: list[str] = []
    current = ""
    for paragraph in (p for p in text.split("\n\n") if p):
        pieces = [paragraph] if len(paragraph) <= max_chars else _split_long_paragraph(paragraph, max_chars)
        for piece in pieces:
            candidate = f"{current}\n\n{piece}" if current else piece
            if len(candidate) <= max_chars:
                current = candidate
            else:
                chunks.append(current)
                current = piece
    if current:
        chunks.append(current)
    return chunks


def _row_text(row: list[str]) -> str:
    return " | ".join(row)


def _split_table_rows(rows: list[list[str]], max_chars: int) -> list[list[list[str]]]:
    header = rows[0]
    groups: list[list[list[str]]] = []
    current = [header]
    size = len(_row_text(header))
    for row in rows[1:]:
        row_len = len(_row_text(row)) + 1
        if len(current) > 1 and size + row_len > max_chars:
            groups.append(current)
            current, size = [header], len(_row_text(header))
        current.append(row)
        size += row_len
    groups.append(current)
    return groups


def chunk_pages(
    document_id: str,
    source_filename: str,
    pages: list[ExtractedPage],
    provenance: DataProvenance,
    max_chars: int = DEFAULT_MAX_CHARS,
) -> list[DocumentChunk]:
    chunks: list[DocumentChunk] = []

    def add(page_number: int, chunk_type: ChunkType, text: str, table_rows=None) -> None:
        index = len(chunks)
        chunks.append(
            DocumentChunk(
                chunk_id=f"{document_id}-p{page_number:03d}-c{index:03d}",
                document_id=document_id,
                source_filename=source_filename,
                page_number=page_number,
                chunk_index=index,
                chunk_type=chunk_type,
                text=text,
                table_rows=table_rows,
                char_count=len(text),
                provenance=provenance,
            )
        )

    for page in pages:
        for text in _pack_paragraphs(page.text, max_chars):
            add(page.page_number, ChunkType.TEXT, text)
        for table in page.tables:
            for rows in _split_table_rows(table.rows, max_chars):
                add(page.page_number, ChunkType.TABLE, "\n".join(_row_text(r) for r in rows), rows)
    return chunks
