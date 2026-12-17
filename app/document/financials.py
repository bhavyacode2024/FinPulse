"""Extract key financial line items from indexed document chunks.

Works on the chunks already produced by the PDF pipeline: table chunks
("Label | FY2024 | FY2023") and plain text lines ("Total assets: 1,000.0").
Every extracted value keeps its source filename, page number, chunk id and the
exact source line, so downstream numbers stay traceable to the document.
"""

from dataclasses import dataclass
import re

from app.schemas.document import DocumentChunk

# canonical key -> accepted label spellings (lower-case, matched at the start of the label)
LINE_ITEM_SYNONYMS: dict[str, list[str]] = {
    "total_assets": ["total assets"],
    "total_liabilities": ["total liabilities"],
    "total_equity": [
        "total equity",
        "total stockholders' equity",
        "total stockholders equity",
        "total shareholders' equity",
        "total shareholders equity",
    ],
    "current_assets": ["total current assets", "current assets"],
    "current_liabilities": ["total current liabilities", "current liabilities"],
    "retained_earnings": ["retained earnings"],
    "ebit": ["operating income", "operating profit", "income from operations", "ebit"],
    "net_income": ["net income", "net earnings", "profit for the year"],
    "revenue": ["total revenue", "total net revenue", "net revenue", "net sales", "revenues", "revenue"],
    "interest_expense": ["interest expense"],
    "total_debt": ["total debt", "total borrowings", "long-term debt"],
    "depreciation": ["depreciation and amortization", "depreciation & amortization", "depreciation"],
}

_NUMBER = re.compile(r"^\(?-?\$?\s*\d[\d,]*(?:\.\d+)?\)?%?$")
_UNIT = re.compile(r"\b(millions?|thousands?|billions?)\b", re.IGNORECASE)


@dataclass
class ExtractedItem:
    key: str
    label: str
    value: float
    unit: str
    source_filename: str
    page_number: int
    chunk_id: str
    quote: str


def _parse_number(token: str) -> float | None:
    token = token.strip().rstrip("%")
    if not _NUMBER.match(token):
        return None
    negative = token.startswith("(") and token.endswith(")") or token.startswith("-")
    cleaned = re.sub(r"[^\d.]", "", token)
    if not cleaned:
        return None
    value = float(cleaned)
    return -value if negative else value


def _split_line(line: str) -> tuple[str, str | None]:
    """Return (label, first numeric token) for table rows and 'Label: value' text lines."""
    if "|" in line:
        cells = [c.strip() for c in line.split("|")]
        label, rest = cells[0], cells[1:]
    elif ":" in line:
        label, _, tail = line.partition(":")
        rest = tail.split()
    else:
        parts = line.rsplit(None, 1)
        if len(parts) != 2:
            return line, None
        label, rest = parts[0], [parts[1]]
    for cell in rest:
        if _parse_number(cell) is not None:
            return label.strip(), cell
    return label.strip(), None


def _match_key(label: str) -> str | None:
    norm = label.lower().strip(" :.")
    if not norm or "per share" in norm:
        return None
    for key, synonyms in LINE_ITEM_SYNONYMS.items():
        for syn in synonyms:
            if norm == syn or norm.startswith(syn + " "):
                if key == "total_liabilities" and ("equity" in norm or " and " in norm):
                    continue
                return key
    return None


def _detect_unit(chunks: list[DocumentChunk], page: int, filename: str) -> str:
    for c in chunks:
        if c.page_number == page and c.source_filename == filename:
            m = _UNIT.search(c.text)
            if m:
                return f"USD {m.group(1).lower().rstrip('s')}s"
    return "units as reported"


def extract_financial_items(chunks: list[DocumentChunk]) -> dict[str, ExtractedItem]:
    """Return the first occurrence (document order) of each known line item."""
    found: dict[str, ExtractedItem] = {}
    for chunk in chunks:
        for raw_line in chunk.text.splitlines():
            line = raw_line.strip()
            if not line:
                continue
            label, number_token = _split_line(line)
            if number_token is None:
                continue
            key = _match_key(label)
            if key is None or key in found:
                continue
            value = _parse_number(number_token)
            if value is None:
                continue
            found[key] = ExtractedItem(
                key=key,
                label=label,
                value=value,
                unit=_detect_unit(chunks, chunk.page_number, chunk.source_filename),
                source_filename=chunk.source_filename,
                page_number=chunk.page_number,
                chunk_id=chunk.chunk_id,
                quote=line,
            )
    return found
