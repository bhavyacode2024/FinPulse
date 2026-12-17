"""Tests for RAG-Based Quant Programming Service & PDF Line-Item Extraction."""

from pathlib import Path

from app.document.financials import extract_financial_items
from app.schemas.base import DataProvenance, GuardrailAction
from app.services import chunk_store, document_service, retrieval_service
from app.services.rag_programming_service import QUANT_TEMPLATES, rag_programming_service


def test_quant_templates_defined():
    assert "altman_z" in QUANT_TEMPLATES
    assert "covenant_stress" in QUANT_TEMPLATES
    assert "dupont_roe" in QUANT_TEMPLATES
    assert "heavy_tail_var" in QUANT_TEMPLATES


def test_synthesize_grounded_code_empty_store_flags_assumptions(isolated_storage):
    retrieval_service.reset_cache()
    res = rag_programming_service.synthesize_grounded_code("altman_z")
    assert res.task_name == "Altman Z-Score Distress Predictor"
    assert "z_score" in res.synthesized_code
    assert any("No documents are indexed" in n or "not found" in n for n in res.notes)


def test_extract_financial_items_and_grounded_synthesis_from_sample_pdf(isolated_storage):
    retrieval_service.reset_cache()
    pdf_bytes = Path("data/synthetic/sample_filing.pdf").read_bytes()
    document_service.ingest_pdf(pdf_bytes, "sample_filing.pdf", DataProvenance.PROTOTYPE)

    items = extract_financial_items(chunk_store.get_all_chunks())
    assert "total_assets" in items
    assert items["total_assets"].value == 1000.0
    assert items["total_assets"].page_number == 2
    assert items["total_liabilities"].value == 800.0
    assert items["total_equity"].value == 200.0

    res = rag_programming_service.synthesize_grounded_code("dupont_roe")
    assert "sample_filing.pdf p.2" in res.synthesized_code
    assert len(res.citations) > 0

    custom_res = rag_programming_service.synthesize_grounded_code(
        template_key=None, custom_query="compute balance sheet solvency ratios"
    )
    assert "liabilities_to_equity" in custom_res.synthesized_code
    out = rag_programming_service.execute_code_sandbox(custom_res.synthesized_code)
    assert out.success is True
    assert out.metrics["liabilities_to_equity"] == 4.0
    assert out.metrics["accounting_identity_gap"] == 0.0

    retrieval_service.reset_cache()


def test_execute_code_sandbox_success():
    sample_code = """
import numpy as np
assets = 1000.0
liab = 600.0
equity = assets - liab
ratio = assets / liab
print(f"Equity: {equity}")
__result__ = {"equity": equity, "ratio": ratio}
"""
    output = rag_programming_service.execute_code_sandbox(sample_code)
    assert output.success is True
    assert output.guardrail_action == GuardrailAction.PASS
    assert output.metrics["equity"] == 400.0
    assert "Equity: 400.0" in output.stdout


def test_execute_code_sandbox_blocks_unsafe_imports():
    bad_import_code = """
import os
__result__ = {"cwd": 1.0}
"""
    output = rag_programming_service.execute_code_sandbox(bad_import_code)
    assert output.success is False
    assert output.guardrail_action == GuardrailAction.BLOCK
    assert "not allowed in the sandbox" in (output.error or "")


def test_execute_code_sandbox_nan_guardrail_block():
    bad_code = """
import math
val = float('nan')
__result__ = {"bad_metric": val}
"""
    output = rag_programming_service.execute_code_sandbox(bad_code)
    assert output.success is True
    assert output.guardrail_action == GuardrailAction.BLOCK
    assert "non-finite" in output.guardrail_message


def test_execute_code_sandbox_runtime_error():
    err_code = """
x = 10 / 0
"""
    output = rag_programming_service.execute_code_sandbox(err_code)
    assert output.success is False
    assert output.guardrail_action == GuardrailAction.BLOCK
    assert "division by zero" in output.error


def test_gemini_service_endpoint_routing_and_safe_fallback():
    from app.services import gemini_service

    # Verify AQ. keys route to Vertex AI Express endpoint first
    urls = gemini_service._candidate_endpoints("gemini-2.5-flash", "AQ.test_key")
    assert "aiplatform.googleapis.com" in urls[0]

    # Verify AIza keys route to Google AI Studio endpoint first
    urls_studio = gemini_service._candidate_endpoints("gemini-2.5-flash", "AIza_test_key")
    assert "generativelanguage.googleapis.com" in urls_studio[0]

    # Verify synthesize_grounded_code with use_gemini=True falls back cleanly offline
    res = rag_programming_service.synthesize_grounded_code("altman_z", use_gemini=True)
    assert "z_score" in res.synthesized_code
