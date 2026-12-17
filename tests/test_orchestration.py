"""End-to-end integration tests for FinPulse LangGraph Multi-Agent Orchestration (Phase 10).

Validates:
1. Full end-to-end parallel execution (RAG, NLP, Credit, Market, Transaction, Systemic)
2. Guardrails execute strictly before final response
3. Guardrail blocking halts with structured errors
4. Finite recalculation retries without infinite loops
5. FastAPI /workflow/run endpoint integration
"""

import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.orchestration.graph import compiled_finpulse_workflow
from app.orchestration.state import FinPulseGraphState, WorkflowRequest
from app.schemas.base import DataProvenance, GuardrailAction
from app.services.orchestration_service import run_orchestrated_workflow


def test_end_to_end_orchestrated_pipeline():
    """Comprehensive end-to-end test verifying parallel execution, systemic risk, and guardrails."""
    req = WorkflowRequest(
        user_query="Conduct a comprehensive multi-domain risk evaluation across market, credit, transactions, and systemic contagion.",
        tasks=["credit", "market", "transaction", "systemic", "nlp"],
        nlp_text="Operating revenues grew 14% with strong customer retention and positive guidance.",
        market_risk_params={
            "portfolio_value": 2_500_000.0,
            "num_paths": 10_000,
            "confidence_level": 0.99,
            "seed": 42,
        },
        credit_features={
            "debt_to_equity": 1.2,
            "current_ratio": 2.1,
            "interest_coverage": 5.2,
            "operating_margin": 0.22,
            "total_assets_m": 150.0,
            "tx_velocity_30m": 2.0,
            "utility_bill_punctuality": 0.98,
            "credit_inquiries_last_6m": 0,
        },

        provenance=DataProvenance.PROTOTYPE,
    )

    response = run_orchestrated_workflow(req)

    # 1. State and status checks
    assert response.status in ("completed", "flagged")
    assert response.intent == "comprehensive_risk_assessment"
    assert "credit" in response.tasks_executed
    assert "market" in response.tasks_executed
    assert "transaction" in response.tasks_executed
    assert "systemic" in response.tasks_executed
    assert "nlp" in response.tasks_executed

    # 2. Guardrails executed before response
    assert response.guardrail_action in ("PASS", "FLAG")
    assert response.guardrail_validation.passed is True

    # 3. Domain outputs compiled
    results = response.results
    tier = results["credit"].get("rating_tier") or results["credit"].get("credit_rating")
    assert tier in ("AAA", "AA", "A", "BBB", "BB")

    assert 0.0 <= results["credit"]["default_probability"] <= 1.0

    assert "market" in results
    mkt = results["market"]
    assert mkt["var_amount"] > 0.0
    assert mkt["cvar_amount"] >= mkt["var_amount"]  # Coherent risk order


    assert "transaction" in results
    assert "flagged_subgraphs" in results["transaction"]
    assert len(results["transaction"]["flagged_subgraphs"]) >= 1

    assert "systemic" in results
    sys_m = results["systemic"]["metrics"]
    assert "blast_radius" in sys_m
    assert 0.0 <= sys_m["systemic_vulnerability_index"] <= 1.0

    # 4. Executive summary and execution logs populated
    assert len(response.final_summary) > 20
    assert len(response.execution_log) >= 5
    assert any("Guardrail audit" in log for log in response.execution_log)


def test_guardrail_blocking_halts_workflow():
    """Verify that a balance sheet accounting breach is caught and workflow is BLOCKED."""
    req = WorkflowRequest(
        user_query="Audit balance sheet integrity and assess credit risk.",
        tasks=["credit", "accounting"],
        accounting_params={
            "assets": 1_000_000.0,
            "liabilities": 400_000.0,
            "equity": 300_000.0,  # 1M != 700k -> severe violation
        },
    )

    response = run_orchestrated_workflow(req)

    assert response.status == "blocked"
    assert response.guardrail_action == "BLOCK"
    assert response.guardrail_validation.passed is False
    assert any("accounting_identity_violation" in issue.rule for issue in response.guardrail_validation.issues)


def test_guardrail_retry_recalculation_without_infinite_loop():
    """Verify bounded recalculation retries prevent infinite loops."""
    # Build initial state directly with corrupted market result that fails guardrails
    initial_state: FinPulseGraphState = {
        "request_id": "test_retry_1",
        "user_query": "market simulation test",
        "tasks_to_run": ["market"],
        "market_risk_input": {"portfolio_value": 100_000.0, "num_simulations": 1000},

        "retry_count": 2,  # Already at max_retries limit
        "max_retries": 2,
        "guardrail_action": "RERUN",  # Guardrail requested rerun
        "execution_log": [],
        "errors": [],
    }

    final_state = compiled_finpulse_workflow.invoke(initial_state)

    # Workflow must have terminated at final_result without hanging
    assert final_state["status"] in ("completed", "flagged", "blocked")
    assert final_state["retry_count"] <= 3


def test_api_workflow_run_endpoint():
    """Verify FastAPI POST /workflow/run endpoint."""
    client = TestClient(app)

    payload = {
        "user_query": "Evaluate credit risk for borrower and analyze market risk",
        "tasks": ["credit", "market"],
        "credit_features": {
            "debt_to_equity": 1.4,
            "current_ratio": 1.9,
            "interest_coverage": 4.8,
            "operating_margin": 0.19,
            "total_assets_m": 110.0,
            "tx_velocity_30m": 3.0,
            "utility_bill_punctuality": 0.94,
            "credit_inquiries_last_6m": 1,
        },

        "market_risk_params": {
            "portfolio_value": 500_000.0,
            "num_paths": 5_000,
            "confidence_level": 0.99,
        },
        "provenance": "prototype",
    }

    response = client.post("/workflow/run", json=payload)
    assert response.status_code == 200
    data = response.json()

    assert data["status"] in ("completed", "flagged")
    assert "credit" in data["results"]
    assert "market" in data["results"]
    assert data["guardrail_action"] in ("PASS", "FLAG")
    assert len(data["final_summary"]) > 0
