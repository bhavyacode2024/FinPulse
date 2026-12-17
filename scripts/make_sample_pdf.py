"""Generate a small SYNTHETIC sample filing for testing: data/synthetic/sample_filing.pdf.

All names and numbers are invented. This is NOT a real company or filing.
Run from the project root:  python scripts/make_sample_pdf.py
"""

from pathlib import Path

import pymupdf  # PyMuPDF

OUT = Path("data/synthetic/sample_filing.pdf")
PAGE_W, PAGE_H = 595, 842  # A4 in points
MARGIN = 50


def write(page, rect, text, size=10, bold=False):
    font = "hebo" if bold else "helv"
    leftover = page.insert_textbox(rect, text, fontsize=size, fontname=font)
    assert leftover >= 0, f"text did not fit: {text[:40]!r}"


def heading(page, y, text):
    write(page, pymupdf.Rect(MARGIN, y, PAGE_W - MARGIN, y + 24), text, size=13, bold=True)


def paragraph(page, y, height, text):
    write(page, pymupdf.Rect(MARGIN, y, PAGE_W - MARGIN, y + height), text)


def draw_table(page, top, rows, col_widths, row_h=24):
    for r, row in enumerate(rows):
        x = MARGIN
        for c, cell in enumerate(row):
            rect = pymupdf.Rect(x, top + r * row_h, x + col_widths[c], top + (r + 1) * row_h)
            page.draw_rect(rect, color=(0, 0, 0), width=0.8)
            write(page, rect + (5, 6, -5, 0), cell, bold=(r == 0))
            x += col_widths[c]


def main():
    doc = pymupdf.open()
    doc.set_metadata({"title": "Example Corp Annual Report (SYNTHETIC SAMPLE)", "author": "FinPulse test data"})

    p1 = doc.new_page(width=PAGE_W, height=PAGE_H)
    heading(p1, 50, "Example Corp - Annual Report (SYNTHETIC SAMPLE)")
    paragraph(p1, 80, 40, "NOTICE: This document is synthetic test data created for FinPulse. "
                          "Company, figures and risks are fictional and not a real filing.")
    heading(p1, 135, "Item 1A. Risk Factors")
    paragraph(p1, 165, 120,
              "Interest rate risk. Our borrowing costs are linked to benchmark rates. A sustained increase in "
              "interest rates could raise our financing costs and reduce net income.\n\n"
              "Counterparty risk. We hold interbank exposures to several financial institutions. The failure of "
              "a large counterparty could cause credit losses and disrupt our operations.")

    p2 = doc.new_page(width=PAGE_W, height=PAGE_H)
    heading(p2, 50, "Item 8. Consolidated Balance Sheet (USD millions)")
    draw_table(p2, 85, [
        ["Item", "FY2024", "FY2023"],
        ["Total assets", "1,000.0", "950.0"],
        ["Total liabilities", "800.0", "770.0"],
        ["Total equity", "200.0", "180.0"],
    ], col_widths=[200, 120, 120])
    paragraph(p2, 200, 60, "Note 1. Figures are presented in millions of US dollars. "
                           "Total assets equal total liabilities plus total equity in both years.")

    p3 = doc.new_page(width=PAGE_W, height=PAGE_H)
    heading(p3, 50, "Item 7A. Market Risk Disclosures")
    paragraph(p3, 80, 100,
              "We are exposed to equity and rate movements through our investment portfolio. "
              "Management reviews portfolio losses under stress scenarios each quarter. "
              "Results are reported to the risk committee.")

    OUT.parent.mkdir(parents=True, exist_ok=True)
    doc.save(OUT)
    print(f"Wrote {OUT} ({doc.page_count} pages)")


if __name__ == "__main__":
    main()
