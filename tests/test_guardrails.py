"""Unit tests for FinPulse Deterministic Guardrails (Phase 9).

Validates all 6 core checks across PASS, FLAG, RERUN, and BLOCK behaviors:
1. Accounting identity (Assets ≈ Liabilities + Equity)
2. Market risk coherence (CVaR >= VaR)
3. Evidence groundedness (Source/page citations for numeric claims)
4. Network topological referential integrity
5. Model score & probability boundary validation
6. Pydantic schema strict conformance
7. Central multi-domain aggregation engine
8. FastAPI endpoints
"""

import math
import pytest
from fastapi.testclient import TestClient

from app.guardrails import (
    CentralGuardrailEngine,
    GuardrailAction,
    Severity,
    central_guardrail,
    validate_accounting_identity,
    validate_batch_claims_evidence,
    validate_bounded_score,
    validate_claim_evidence,
    validate_cvar_ge_var,
    validate_network_references,
    validate_pydantic_schema,
    validate_probability,
    validate_probability_distribution,
)
from app.main import app
from app.schemas import EvidenceRef, InstitutionNode


# ============================================================================
# 1. ACCOUNTING GUARDRAIL TESTS
# ============================================================================

def test_accounting_exact_match_passes():
    """Assets exactly equal Liabilities + Equity -> PASS."""
    res = validate_accounting_identity(assets=1000.0, liabilities=600.0, equity=400.0)
    assert res.passed is True
    assert res.action == GuardrailAction.PASS
    assert res.issues == []
    # Ensure financial numbers were not mutated
    assert res.details["assets"] == 1000.0
    assert res.details["liabilities_plus_equity"] == 1000.0


def test_accounting_minor_rounding_passes():
    """Minor rounding difference under tolerance (0.1%) -> PASS."""
    res = validate_accounting_identity(assets=1000.0, liabilities=600.0, equity=400.5)
    assert res.passed is True
    assert res.action == GuardrailAction.PASS


def test_accounting_soft_mismatch_flags():
    """Discrepancy between 0.1% and 5% -> FLAG (soft audit warning)."""
    res = validate_accounting_identity(assets=1000.0, liabilities=600.0, equity=420.0)
    assert res.passed is True
    assert res.action == GuardrailAction.FLAG
    assert len(res.issues) == 1
    assert res.issues[0].severity == Severity.WARNING
    assert "minor discrepancy" in res.issues[0].message


def test_accounting_severe_mismatch_blocks():
    """Discrepancy > 5% -> BLOCK (cannot silently accept or correct balance sheet breach)."""
    res = validate_accounting_identity(assets=1000.0, liabilities=400.0, equity=300.0)
    assert res.passed is False
    assert res.action == GuardrailAction.BLOCK
    assert len(res.issues) == 1
    assert res.issues[0].severity == Severity.ERROR
    assert "violation" in res.issues[0].message
    # Verify no silent correction occurred
    assert res.details["assets"] == 1000.0
    assert res.details["liabilities_plus_equity"] == 700.0


def test_accounting_nan_inf_blocks():
    """NaN or Inf inputs -> BLOCK."""
    res = validate_accounting_identity(assets=float("nan"), liabilities=600.0, equity=400.0)
    assert res.passed is False
    assert res.action == GuardrailAction.BLOCK


# ============================================================================
# 2. MARKET RISK GUARDRAIL TESTS
# ============================================================================

def test_market_risk_cvar_greater_than_var_passes():
    """Expected loss in tail exceeds quantile cutoff -> PASS."""
    res = validate_cvar_ge_var(var=500.0, cvar=650.0)
    assert res.passed is True
    assert res.action == GuardrailAction.PASS
    assert res.issues == []


def test_market_risk_cvar_equal_var_passes():
    """Boundary condition CVaR == VaR -> PASS."""
    res = validate_cvar_ge_var(var=500.0, cvar=500.0)
    assert res.passed is True
    assert res.action == GuardrailAction.PASS


def test_market_risk_within_numerical_epsilon_flags():
    """CVaR slightly below VaR by less than numerical epsilon (1e-4) -> FLAG."""
    res = validate_cvar_ge_var(var=500.0, cvar=499.99995)
    assert res.passed is True
    assert res.action == GuardrailAction.FLAG
    assert len(res.issues) == 1
    assert res.issues[0].severity == Severity.WARNING


def test_market_risk_cvar_below_var_triggers_rerun():
    """Incoherent tail loss CVaR < VaR -> RERUN (stochastic sampling retry)."""
    res = validate_cvar_ge_var(var=500.0, cvar=420.0, allow_rerun=True)
    assert res.passed is False
    assert res.action == GuardrailAction.RERUN
    assert len(res.issues) == 1
    assert "cannot be less than VaR" in res.issues[0].message


def test_market_risk_cvar_below_var_blocks_when_no_rerun():
    """Incoherent tail loss when reruns disabled -> BLOCK."""
    res = validate_cvar_ge_var(var=500.0, cvar=420.0, allow_rerun=False)
    assert res.passed is False
    assert res.action == GuardrailAction.BLOCK


# ============================================================================
# 3. EVIDENCE GUARDRAIL TESTS
# ============================================================================

def test_evidence_valid_citation_passes():
    """Claim with valid document_id and page number -> PASS."""
    ev = EvidenceRef(document_id="sec_10k_2023.pdf", page=42, quote="Revenue was $500M")
    res = validate_claim_evidence("total_revenue", 500.0, ev)
    assert res.passed is True
    assert res.action == GuardrailAction.PASS
    assert res.issues == []


def test_evidence_none_citation_blocks():
    """Missing citation on numeric claim -> BLOCK."""
    res = validate_claim_evidence("net_income", 120.0, None)
    assert res.passed is False
    assert res.action == GuardrailAction.BLOCK
    assert "no document evidence" in res.issues[0].message


def test_evidence_empty_doc_or_missing_page_blocks():
    """Empty doc or missing page -> BLOCK."""
    ev_bad_doc = EvidenceRef(document_id="   ", page=12)
    res1 = validate_claim_evidence("eps", 4.5, ev_bad_doc)
    assert res1.passed is False
    assert res1.action == GuardrailAction.BLOCK

    ev_no_page = EvidenceRef(document_id="sec_10k.pdf", page=None)
    res2 = validate_claim_evidence("eps", 4.5, ev_no_page)
    assert res2.passed is False
    assert res2.action == GuardrailAction.BLOCK


def test_evidence_missing_quote_flags_when_required():
    """Missing exact quote when require_quote is True -> FLAG."""
    ev = EvidenceRef(document_id="sec_10k.pdf", page=15, quote=None)
    res = validate_claim_evidence("ebitda", 75.0, ev, require_quote=True)
    assert res.passed is True
    assert res.action == GuardrailAction.FLAG
    assert res.issues[0].rule == "missing_verbatim_quote"


def test_batch_claims_evidence():
    """Batch evidence validation aggregates correctly."""
    claims = [
        {"claim_name": "rev", "claim_value": 100, "evidence": EvidenceRef(document_id="doc1", page=1)},
        {"claim_name": "cogs", "claim_value": 60, "evidence": None},
    ]
    res = validate_batch_claims_evidence(claims)
    assert res.passed is False
    assert res.action == GuardrailAction.BLOCK


# ============================================================================
# 4. NETWORK GUARDRAIL TESTS
# ============================================================================

def test_network_valid_topology_passes():
    """All edge endpoints exist in defined nodes -> PASS."""
    nodes = ["bank_a", "bank_b", "bank_c"]
    edges = [("bank_a", "bank_b"), ("bank_b", "bank_c")]
    res = validate_network_references(nodes, edges, additional_referenced_nodes=["bank_a"])
    assert res.passed is True
    assert res.action == GuardrailAction.PASS


def test_network_dangling_edge_blocks():
    """Edge referencing unknown node -> BLOCK."""
    nodes = ["bank_a", "bank_b"]
    edges = [("bank_a", "ghost_bank")]
    res = validate_network_references(nodes, edges)
    assert res.passed is False
    assert res.action == GuardrailAction.BLOCK
    assert "dangling_edge_target" in res.issues[0].rule


def test_network_self_loop_forbidden_blocks():
    """Self-loop (A, A) when allow_self_loops=False -> BLOCK."""
    nodes = ["bank_a", "bank_b"]
    edges = [("bank_a", "bank_a")]
    res = validate_network_references(nodes, edges, allow_self_loops=False)
    assert res.passed is False
    assert res.action == GuardrailAction.BLOCK
    assert "illegal_self_loop" in res.issues[0].rule


def test_network_dangling_referenced_node_blocks():
    """Auxiliary node (e.g. shock target) not in defined nodes -> BLOCK."""
    nodes = ["bank_a", "bank_b"]
    edges = [("bank_a", "bank_b")]
    res = validate_network_references(nodes, edges, additional_referenced_nodes=["unknown_bank"])
    assert res.passed is False
    assert res.action == GuardrailAction.BLOCK
    assert "dangling_node_reference" in res.issues[0].rule


# ============================================================================
# 5. MODEL GUARDRAIL TESTS
# ============================================================================

def test_probability_in_bounds_passes():
    """Probability in [0, 1] -> PASS."""
    res = validate_probability(0.82)
    assert res.passed is True
    assert res.action == GuardrailAction.PASS


def test_probability_out_of_bounds_blocks():
    """Negative or > 1 probability -> BLOCK."""
    res_neg = validate_probability(-0.05)
    assert res_neg.passed is False
    assert res_neg.action == GuardrailAction.BLOCK

    res_high = validate_probability(1.25)
    assert res_high.passed is False
    assert res_high.action == GuardrailAction.BLOCK

    res_nan = validate_probability(float("nan"))
    assert res_nan.passed is False
    assert res_nan.action == GuardrailAction.BLOCK


def test_probability_distribution_sum_flags_on_drift():
    """Probability distribution drifting beyond tolerance -> FLAG."""
    dist = {"positive": 0.60, "negative": 0.20, "neutral": 0.10}  # sums to 0.90 (diff 0.10)
    res = validate_probability_distribution(dist, tolerance=0.02)
    assert res.passed is True
    assert res.action == GuardrailAction.FLAG
    assert "probability_distribution_sum" in res.issues[0].rule


def test_bounded_credit_score():
    """Credit score bounds checking."""
    res_ok = validate_bounded_score(720.0, 300.0, 850.0, "credit_score")
    assert res_ok.passed is True

    res_bad = validate_bounded_score(150.0, 300.0, 850.0, "credit_score")
    assert res_bad.passed is False
    assert res_bad.action == GuardrailAction.BLOCK


# ============================================================================
# 6. SCHEMA GUARDRAIL TESTS
# ============================================================================

def test_schema_valid_dict_passes():
    """Dictionary conforming to Pydantic model -> PASS with validated instance."""
    payload = {
        "id": "bank_x",
        "name": "Bank X",
        "capital_buffer": 50.0,
    }
    res, instance = validate_pydantic_schema(payload, InstitutionNode)
    assert res.passed is True
    assert res.action == GuardrailAction.PASS
    assert instance is not None
    assert instance.id == "bank_x"


def test_schema_missing_required_field_blocks():
    """Missing required field in dict -> BLOCK."""
    payload = {"id": "bank_x", "name": "Bank X"}  # missing capital_buffer
    res, instance = validate_pydantic_schema(payload, InstitutionNode)
    assert res.passed is False
    assert res.action == GuardrailAction.BLOCK
    assert instance is None
    assert any("capital_buffer" in i.message for i in res.issues)


def test_schema_extra_unknown_field_blocks():
    """Unknown field when extra='forbid' -> BLOCK."""
    payload = {
        "id": "bank_x",
        "name": "Bank X",
        "capital_buffer": 50.0,
        "unexpected_field": "unwanted",
    }
    res, instance = validate_pydantic_schema(payload, InstitutionNode)
    assert res.passed is False
    assert res.action == GuardrailAction.BLOCK


# ============================================================================
# 7. CENTRAL AGGREGATOR TESTS
# ============================================================================

def test_central_aggregator_hierarchy():
    """Verify BLOCK overrides RERUN, which overrides FLAG, which overrides PASS."""
    pass_res = validate_accounting_identity(100.0, 60.0, 40.0)
    flag_res = validate_accounting_identity(100.0, 60.0, 42.0)
    rerun_res = validate_cvar_ge_var(100.0, 80.0, allow_rerun=True)
    block_res = validate_probability(-1.0)

    # All pass -> PASS
    res_pass = CentralGuardrailEngine.aggregate_verdicts([pass_res, pass_res])
    assert res_pass.action == GuardrailAction.PASS

    # Pass + Flag -> FLAG
    res_flag = CentralGuardrailEngine.aggregate_verdicts([pass_res, flag_res])
    assert res_flag.action == GuardrailAction.FLAG

    # Flag + Rerun -> RERUN
    res_rerun = CentralGuardrailEngine.aggregate_verdicts([pass_res, flag_res, rerun_res])
    assert res_rerun.action == GuardrailAction.RERUN

    # Rerun + Block -> BLOCK
    res_block = CentralGuardrailEngine.aggregate_verdicts([pass_res, flag_res, rerun_res, block_res])
    assert res_block.action == GuardrailAction.BLOCK


# ============================================================================
# 8. API ENDPOINT TESTS
# ============================================================================

def test_api_guardrails_accounting():
    client = TestClient(app)
    response = client.post(
        "/guardrails/validate/accounting",
        json={"assets": 1000.0, "liabilities": 600.0, "equity": 400.0},
    )
    assert response.status_code == 200
    assert response.json()["action"] == "PASS"

    response_bad = client.post(
        "/guardrails/validate/accounting",
        json={"assets": 1000.0, "liabilities": 300.0, "equity": 200.0},
    )
    assert response_bad.status_code == 200
    assert response_bad.json()["action"] == "BLOCK"


def test_api_guardrails_market_risk():
    client = TestClient(app)
    res = client.post("/guardrails/validate/market-risk", json={"var": 100.0, "cvar": 120.0})
    assert res.status_code == 200
    assert res.json()["action"] == "PASS"

    res_rerun = client.post("/guardrails/validate/market-risk", json={"var": 100.0, "cvar": 80.0})
    assert res_rerun.status_code == 200
    assert res_rerun.json()["action"] == "RERUN"


def test_api_guardrails_evidence():
    client = TestClient(app)
    res = client.post(
        "/guardrails/validate/evidence",
        json={
            "claim_name": "net_revenue",
            "claim_value": 1500000.0,
            "evidence": {"document_id": "report.pdf", "page": 5},
        },
    )
    assert res.status_code == 200
    assert res.json()["action"] == "PASS"


def test_api_guardrails_network():
    client = TestClient(app)
    res = client.post(
        "/guardrails/validate/network",
        json={
            "defined_nodes": ["a", "b"],
            "edges": [["a", "b"]],
            "referenced_nodes": ["a"],
        },
    )
    assert res.status_code == 200
    assert res.json()["action"] == "PASS"
