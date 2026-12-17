"""Process a PDF and print every chunk with its page metadata (no storage).

Usage (from project root):
    python -m scripts.process_pdf data/synthetic/sample_filing.pdf [synthetic|prototype|real]
"""

import sys
from pathlib import Path

from app.document.pipeline import process_pdf
from app.schemas.base import DataProvenance


def main() -> None:
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    path = Path(sys.argv[1])
    provenance = DataProvenance(sys.argv[2]) if len(sys.argv) > 2 else DataProvenance.REAL
    doc = process_pdf(path, source_filename=path.name, provenance=provenance)

    print("=== METADATA ===")
    print(doc.metadata.model_dump_json(indent=2))
    for warning in doc.warnings:
        print(f"WARNING: {warning}")
    print("\n=== CHUNKS ===")
    for chunk in doc.chunks:
        print(
            f"\n[{chunk.chunk_id}] file={chunk.source_filename} page={chunk.page_number} "
            f"type={chunk.chunk_type.value} chars={chunk.char_count} provenance={chunk.provenance.value}"
        )
        print(chunk.text)


if __name__ == "__main__":
    main()
