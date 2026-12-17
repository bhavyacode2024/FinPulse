"""Text normalization for extracted PDF content.

Deliberately conservative: financial numbers, currency symbols and
punctuation inside numbers are never altered.
"""

import re
import unicodedata

# Typographic characters -> plain ASCII equivalents (U+2212 minus matters for negative numbers).
_CHAR_MAP = str.maketrans(
    {
        "\u2212": "-",  # minus sign
        "\u2018": "'",
        "\u2019": "'",
        "\u201c": '"',
        "\u201d": '"',
        "\u00ad": None,  # soft hyphen
        "\u200b": None,  # zero-width space
    }
)
_CONTROL_CHARS = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]")
# "liabil-\nities" -> "liabilities" (only when the next line starts lowercase)
_HYPHEN_LINEBREAK = re.compile(r"(\w)-\n(?=[a-z])")
_PARAGRAPH_BREAK = re.compile(r"\n\s*\n")
_WHITESPACE = re.compile(r"\s+")


def normalize_text(text: str) -> str:
    """Clean text; paragraphs are separated by a blank line, line wraps become spaces."""
    if not text:
        return ""
    text = unicodedata.normalize("NFKC", text)  # also fixes ligatures (fi, fl) and NBSP
    text = text.translate(_CHAR_MAP)
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    text = _CONTROL_CHARS.sub("", text)
    text = _HYPHEN_LINEBREAK.sub(r"\1", text)
    paragraphs = (_WHITESPACE.sub(" ", p).strip() for p in _PARAGRAPH_BREAK.split(text))
    return "\n\n".join(p for p in paragraphs if p)


def normalize_cell(cell: str | None) -> str:
    """Normalize a single table cell to one line."""
    return normalize_text(cell or "").replace("\n\n", " ")
