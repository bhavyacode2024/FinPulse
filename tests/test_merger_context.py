"""Unit & API tests for Corporate Merger Intelligence Context & Company Document Isolation (Phase 3)."""

from pathlib import Path
from fastapi.testclient import TestClient

from app.main import app
from app.schemas.base import DataProvenance, GuardrailAction
from app.schemas.merger import AnalysisExecutionStatus, TransactionType
from app.services import merger_context_service


def test_create_and_retrieve_merger_context(isolated_storage):
    ctx = merger_context_service.create_analysis_context(
        company_a_name="Reliance Industries Ltd",
        company_b_name="Tata Consultancy Services Ltd",
        transaction_type=TransactionType.MERGER,
        analysis_period="FY2024 (Latest Annual / LTM)",
        company_a_ticker="RELIANCE.NS",
        company_b_ticker="TCS.NS",
        provenance=DataProvenance.PROTOTYPE,
    )

    assert ctx.analysis_id.startswith("mna_")
    assert ctx.company_a_id.startswith("comp_a_reliance_industries")
    assert ctx.company_b_id.startswith("comp_b_tata_consultancy")
    assert ctx.company_a_id != ctx.company_b_id
    assert ctx.company_a_name == "Reliance Industries Ltd"
    assert ctx.company_b_name == "Tata Consultancy Services Ltd"
    assert ctx.transaction_type == TransactionType.MERGER
    assert ctx.execution_status == AnalysisExecutionStatus.INITIALIZED
    assert ctx.document_associations == {ctx.company_a_id: [], ctx.company_b_id: []}
    assert len(ctx.source_associations[ctx.company_a_id]) >= 1

    fetched = merger_context_service.get_analysis_context(ctx.analysis_id)
    assert fetched is not None
    assert fetched.analysis_id == ctx.analysis_id
    assert fetched.company_a_name == "Reliance Industries Ltd"
    assert fetched.company_b_name == "Tata Consultancy Services Ltd"


def test_strict_company_document_and_retrieval_isolation(isolated_storage):
    ctx = merger_context_service.create_analysis_context(
        company_a_name="Alpha Corp",
        company_b_name="Beta Holdings",
        transaction_type=TransactionType.ACQUISITION,
        provenance=DataProvenance.PROTOTYPE,
    )

    sample_pdf_bytes = Path("data/synthetic/sample_filing.pdf").read_bytes()
    updated_ctx = merger_context_service.attach_company_document(
        analysis_id=ctx.analysis_id,
        role="company_a",
        file_bytes=sample_pdf_bytes,
        filename="alpha_10k.pdf",
        provenance=DataProvenance.PROTOTYPE,
    )

    assert updated_ctx.execution_status == AnalysisExecutionStatus.DOCUMENTS_INDEXED
    assert len(updated_ctx.document_associations[updated_ctx.company_a_id]) == 1
    assert len(updated_ctx.document_associations[updated_ctx.company_b_id]) == 0

    iso_check = merger_context_service.validate_context_isolation(updated_ctx)
    assert iso_check.passed is True
    assert iso_check.action == GuardrailAction.PASS

    # Company A chunks & financials are populated
    chunks_a = merger_context_service.get_company_chunks(updated_ctx, "company_a")
    assert len(chunks_a) > 0
    items_a = merger_context_service.extract_company_financials(updated_ctx, "company_a")
    assert items_a["total_assets"].value == 1000.0

    # Company B chunks & financials must be strictly empty (zero cross-company leakage)
    chunks_b = merger_context_service.get_company_chunks(updated_ctx, "company_b")
    assert chunks_b == []
    items_b = merger_context_service.extract_company_financials(updated_ctx, "company_b")
    assert items_b == {}

    # Company-scoped hybrid search returns hits for Company A and zero hits for Company B
    res_a = merger_context_service.search_company_evidence_verified(
        updated_ctx, "company_a", "Total assets balance sheet", top_k=3
    )
    assert len(res_a.retrieval.results) > 0
    assert res_a.isolation_validation.passed is True
    assert all(r.document_id in updated_ctx.company_a.document_ids for r in res_a.retrieval.results)

    res_b = merger_context_service.search_company_evidence_verified(
        updated_ctx, "company_b", "Total assets balance sheet", top_k=3
    )
    assert len(res_b.retrieval.results) == 0
    assert res_b.isolation_validation.passed is True


def test_merger_context_api_endpoints(isolated_storage):
    client = TestClient(app)
    resp = client.post(
        "/merger/context",
        json={
            "company_a_name": "Microsoft Corp",
            "company_b_name": "Activision Blizzard",
            "company_a_ticker": "MSFT",
            "company_b_ticker": "ATVI",
            "transaction_type": "Acquisition",
            "analysis_period": "FY2024 (Latest Annual / LTM)",
            "provenance": "prototype",
        },
    )
    assert resp.status_code == 201
    data = resp.json()
    analysis_id = data["analysis_id"]
    assert data["transaction_type"] == "Acquisition"

    # Fetch by ID
    get_resp = client.get(f"/merger/context/{analysis_id}")
    assert get_resp.status_code == 200
    assert get_resp.json()["company_a_name"] == "Microsoft Corp"

    # Upload PDF for Company B via API
    pdf_bytes = Path("data/synthetic/sample_filing.pdf").read_bytes()
    up_resp = client.post(
        f"/merger/context/{analysis_id}/upload",
        data={"role": "company_b", "provenance": "prototype"},
        files={"file": ("atvi_10k.pdf", pdf_bytes, "application/pdf")},
    )
    assert up_resp.status_code == 200
    up_data = up_resp.json()
    assert len(up_data["company_a"]["document_ids"]) == 0
    assert len(up_data["company_b"]["document_ids"]) == 1

    # Check isolation endpoint
    iso_resp = client.get(f"/merger/context/{analysis_id}/isolation-check")
    assert iso_resp.status_code == 200
    assert iso_resp.json()["passed"] is True

    # Scoped search endpoint: Company A has 0 docs, Company B has 1 doc
    sr_a = client.post(
        f"/merger/context/{analysis_id}/search",
        json={"role": "company_a", "query": "Total assets", "top_k": 3},
    )
    assert sr_a.status_code == 200
    assert sr_a.json()["retrieval"]["results"] == []

    sr_b = client.post(
        f"/merger/context/{analysis_id}/search",
        json={"role": "company_b", "query": "Total assets", "top_k": 3},
    )
    assert sr_b.status_code == 200
    assert len(sr_b.json()["retrieval"]["results"]) > 0


def test_pro_forma_purchase_accounting_and_14_step_langgraph_workflow(isolated_storage):
    from app.orchestration.merger_workflow import run_merger_intelligence_workflow
    from app.risk.merger.pro_forma import MergerPurchaseAssumptions, compute_pro_forma_merger

    # 1. Verify standalone vs purchase-accounting pro-forma math & accounting identity
    pf = compute_pro_forma_merger(
        a_assets_m=1000.0,
        a_liab_m=600.0,
        a_equity_m=400.0,
        b_assets_m=500.0,
        b_liab_m=300.0,
        b_equity_m=200.0,
        a_revenue_m=800.0,
        b_revenue_m=400.0,
        a_ebit_m=120.0,
        b_ebit_m=60.0,
        assumptions=MergerPurchaseAssumptions(
            acquisition_premium_pct=25.0,
            cash_funding_pct=20.0,
            debt_funding_pct=50.0,
            stock_funding_pct=30.0,
            identifiable_asset_step_up_pct=5.0,
            integration_cost_m=10.0,
            annual_cost_synergy_m=25.0,
            annual_revenue_synergy_m=20.0,
        ),
    )
    # Naive sum is 1500M assets, 600M equity; Pro-Forma eliminates B's 200M equity and creates goodwill
    assert pf.naive_combined_assets_m == 1500.0
    assert pf.pro_forma_assets_m != pf.naive_combined_assets_m
    assert pf.goodwill_created_m > 0.0
    assert pf.accounting_validation.passed is True
    assert abs(pf.pro_forma_assets_m - (pf.pro_forma_liabilities_m + pf.pro_forma_equity_m)) < 1e-4

    # 2. Verify full 14-step LangGraph workflow & 14-section report via FastAPI endpoint
    client = TestClient(app)
    create_resp = client.post(
        "/merger/context",
        json={
            "company_a_name": "Alpha Acquirer Corp",
            "company_b_name": "Beta Target Inc",
            "company_a_ticker": "AAPL",
            "company_b_ticker": "MSFT",
            "transaction_type": "Merger",
            "analysis_period": "FY2024 (Latest Annual / LTM)",
            "provenance": "prototype",
        },
    )
    analysis_id = create_resp.json()["analysis_id"]

    # Attach sample PDF only to Company A so we test both ACTUAL_FILING (A) and ASSUMED_BENCHMARK (B)
    pdf_bytes = Path("data/synthetic/sample_filing.pdf").read_bytes()
    client.post(
        f"/merger/context/{analysis_id}/upload",
        data={"role": "company_a", "provenance": "prototype"},
        files={"file": ("alpha_filing.pdf", pdf_bytes, "application/pdf")},
    )

    wf_resp = client.post(
        f"/merger/context/{analysis_id}/analyze",
        json={
            "acquisition_premium_pct": 20.0,
            "cash_funding_pct": 30.0,
            "debt_funding_pct": 40.0,
            "stock_funding_pct": 30.0,
            "identifiable_asset_step_up_pct": 5.0,
            "integration_cost_m": 15.0,
            "annual_cost_synergy_m": 20.0,
            "annual_revenue_synergy_m": 10.0,
        },
    )
    assert wf_resp.status_code == 200
    wf_data = wf_resp.json()

    assert len(wf_data["execution_log"]) == 14
    assert wf_data["company_a_profile"]["total_assets_m"] == 1000.0
    assert "ACTUAL_FILING" in wf_data["company_a_profile"]["field_provenance"]["total_assets"]
    assert "ASSUMED_BENCHMARK" in wf_data["company_b_profile"]["field_provenance"]["total_assets"]
    assert len(wf_data["company_b_profile"]["limitations"]) > 0

    rep = wf_data["report"]
    required_14_sections = [
        "executive_summary",
        "individual_company_analysis",
        "financial_comparison",
        "document_findings",
        "market_and_news_intelligence",
        "credit_risk",
        "fraud_and_anomaly_findings",
        "combined_financial_position",
        "merger_simulation",
        "systemic_risk",
        "stress_testing",
        "risk_matrix",
        "final_assessment",
        "sources_and_references",
    ]
    for sec in required_14_sections:
        assert sec in rep and rep[sec] is not None
    assert "## 14. Sources and References" in rep["markdown_report"]
