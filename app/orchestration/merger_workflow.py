"""14-Node LangGraph Comparative Corporate Merger Intelligence Workflow (Phases 4, 5, 6, 7).

Reuses existing FinPulse services without duplicating domain engines:
1. Research Company A (`company_research_service.build_company_research_profile`)
2. Research Company B (`company_research_service.build_company_research_profile`)
3. Process Company A documents (`merger_context_service.get_company_chunks`)
4. Process Company B documents (`merger_context_service.get_company_chunks`)
5. Retrieve company-specific evidence (`merger_context_service.search_company_evidence_verified`)
6. Run existing financial analysis (`validate_accounting_identity` + ratios)
7. Run existing credit-risk analysis (`credit_risk_service.evaluate_credit_risk` + TreeSHAP)
8. Run existing news/sentiment analysis (`nlp_service.analyze_text` FinBERT)
9. Run existing quantitative risk engines (`market_risk_service.run_market_risk_simulation` + `run_var_backtest`)
10. Run existing graph and systemic-risk analysis (`systemic_risk_service` DebtRank + `transaction_service` GraphSAGE)
11. Compare the companies (side-by-side deltas & relative scale)
12. Generate hypothetical combined-company assessment (`compute_pro_forma_merger` + combined PD & VaR/CVaR)
13. Execute existing Pydantic guardrails (`CentralGuardrailEngine` + `validate_context_isolation`)
14. Generate consolidated 14-section due-diligence report (`DueDiligenceReport`)
"""

from __future__ import annotations

import operator
from typing import Annotated, Any, TypedDict

from langgraph.graph import END, START, StateGraph
from pydantic import Field

from app.guardrails import CentralGuardrailEngine
from app.risk.merger.pro_forma import (
    MergerPurchaseAssumptions,
    ProFormaMergerResult,
    compute_pro_forma_merger,
)
from app.schemas.base import (
    DataProvenance,
    FinPulseModel,
    GuardrailAction,
    ValidationResult,
)
from app.schemas.credit_risk import CreditFeatures, CreditRiskEvaluation
from app.schemas.market_risk import (
    MacroScenario,
    MarketRiskParameters,
    MarketRiskSimulationResult,
)
from app.schemas.merger import AnalysisExecutionStatus
from app.schemas.systemic_risk import InitialShock, SystemicRiskRequest
from app.schemas.transaction_network import TransactionAnalysisRequest
from app.services import (
    company_research_service,
    credit_risk_service,
    gemini_service,
    market_risk_service,
    merger_context_service,
    nlp_service,
    systemic_risk_service,
    transaction_service,
)
from app.services.company_research_service import CompanyResearchProfile


class DueDiligenceReport(FinPulseModel):
    """Consolidated 14-section Corporate Merger Due-Diligence Report (Phase 7)."""

    executive_summary: str
    individual_company_analysis: dict[str, Any]
    financial_comparison: list[dict[str, Any]]
    document_findings: dict[str, Any]
    market_and_news_intelligence: dict[str, Any]
    credit_risk: dict[str, Any]
    fraud_and_anomaly_findings: dict[str, Any]
    combined_financial_position: dict[str, Any]
    merger_simulation: dict[str, Any]
    systemic_risk: dict[str, Any]
    stress_testing: dict[str, Any]
    risk_matrix: list[dict[str, Any]]
    final_assessment: str
    sources_and_references: list[dict[str, Any]]
    markdown_report: str


class MergerWorkflowResponse(FinPulseModel):
    """Complete structured output from the 14-step Corporate Merger Intelligence workflow."""

    analysis_id: str
    company_a_id: str
    company_b_id: str
    company_a_name: str
    company_b_name: str
    transaction_type: str
    analysis_period: str
    execution_status: str
    guardrail_action: str
    guardrail_validation: ValidationResult
    company_a_profile: CompanyResearchProfile
    company_b_profile: CompanyResearchProfile
    company_a_credit: CreditRiskEvaluation
    company_b_credit: CreditRiskEvaluation
    combined_credit: CreditRiskEvaluation
    company_a_market: MarketRiskSimulationResult
    company_b_market: MarketRiskSimulationResult
    combined_market: MarketRiskSimulationResult
    pro_forma: ProFormaMergerResult
    report: DueDiligenceReport
    execution_log: list[str] = Field(default_factory=list)


class MergerGraphState(TypedDict, total=False):
    """Typed LangGraph state across the 14 M&A due-diligence nodes."""

    analysis_id: str
    assumptions: dict[str, Any]

    # Step 1 & 2: Research profiles
    profile_a: dict[str, Any]
    profile_b: dict[str, Any]

    # Step 3 & 4: Document chunk processing stats
    doc_stats_a: dict[str, Any]
    doc_stats_b: dict[str, Any]

    # Step 5: Isolated evidence retrieval
    evidence_a: dict[str, Any]
    evidence_b: dict[str, Any]

    # Step 6: Financial analysis & accounting checks
    financial_analysis: dict[str, Any]

    # Step 7: Credit risk (LightGBM + SHAP)
    credit_a: dict[str, Any]
    credit_b: dict[str, Any]

    # Step 8: FinBERT sentiment analysis
    sentiment_a: dict[str, Any]
    sentiment_b: dict[str, Any]

    # Step 9: Quantitative market risk (Monte Carlo VaR/CVaR + Backtest)
    market_a: dict[str, Any]
    market_b: dict[str, Any]
    backtest_a: dict[str, Any]
    backtest_b: dict[str, Any]

    # Step 10: Graph & systemic risk (DebtRank + GraphSAGE)
    systemic_result: dict[str, Any]
    transaction_result: dict[str, Any]

    # Step 11: Side-by-side comparison
    comparison_table: list[dict[str, Any]]

    # Step 12: Hypothetical combined-company assessment
    pro_forma_result: dict[str, Any]
    combined_credit: dict[str, Any]
    combined_market: dict[str, Any]

    # Step 13: Pydantic & deterministic guardrails
    guardrail_validation: dict[str, Any]
    guardrail_action: str

    # Step 14: Consolidated 14-section report
    report: dict[str, Any]
    execution_log: Annotated[list[str], operator.add]


# -------------------- 14 LangGraph Nodes --------------------

def node_01_research_company_a(state: MergerGraphState) -> dict[str, Any]:
    ctx = merger_context_service.get_analysis_context(state["analysis_id"])
    if ctx is None:
        raise ValueError(f"Unknown analysis_id: {state['analysis_id']}")
    prof_a = company_research_service.build_company_research_profile(ctx, "company_a")
    return {
        "profile_a": prof_a.model_dump(),
        "execution_log": [f"[1/14] Researched Company A ({prof_a.company_name}): assets=${prof_a.total_assets_m:,.1f}M."],
    }


def node_02_research_company_b(state: MergerGraphState) -> dict[str, Any]:
    ctx = merger_context_service.get_analysis_context(state["analysis_id"])
    if ctx is None:
        raise ValueError(f"Unknown analysis_id: {state['analysis_id']}")
    prof_b = company_research_service.build_company_research_profile(ctx, "company_b")
    return {
        "profile_b": prof_b.model_dump(),
        "execution_log": [f"[2/14] Researched Company B ({prof_b.company_name}): assets=${prof_b.total_assets_m:,.1f}M."],
    }


def node_03_process_company_a_docs(state: MergerGraphState) -> dict[str, Any]:
    ctx = merger_context_service.get_analysis_context(state["analysis_id"])
    assert ctx is not None
    chunks = merger_context_service.get_company_chunks(ctx, "company_a")
    tables = sum(1 for c in chunks if c.chunk_type.value == "table")
    stats = {
        "company_id": ctx.company_a_id,
        "document_ids": list(ctx.company_a.document_ids),
        "filenames": list(ctx.company_a.source_filenames),
        "num_chunks": len(chunks),
        "num_table_chunks": tables,
    }
    return {
        "doc_stats_a": stats,
        "execution_log": [f"[3/14] Processed Company A filings: {len(chunks)} chunks ({tables} tables)."],
    }


def node_04_process_company_b_docs(state: MergerGraphState) -> dict[str, Any]:
    ctx = merger_context_service.get_analysis_context(state["analysis_id"])
    assert ctx is not None
    chunks = merger_context_service.get_company_chunks(ctx, "company_b")
    tables = sum(1 for c in chunks if c.chunk_type.value == "table")
    stats = {
        "company_id": ctx.company_b_id,
        "document_ids": list(ctx.company_b.document_ids),
        "filenames": list(ctx.company_b.source_filenames),
        "num_chunks": len(chunks),
        "num_table_chunks": tables,
    }
    return {
        "doc_stats_b": stats,
        "execution_log": [f"[4/14] Processed Company B filings: {len(chunks)} chunks ({tables} tables)."],
    }


def node_05_retrieve_company_evidence(state: MergerGraphState) -> dict[str, Any]:
    ctx = merger_context_service.get_analysis_context(state["analysis_id"])
    assert ctx is not None
    q = "balance sheet assets liabilities equity revenue liquidity risk factors"
    ev_a = merger_context_service.search_company_evidence_verified(ctx, "company_a", q, top_k=4)
    ev_b = merger_context_service.search_company_evidence_verified(ctx, "company_b", q, top_k=4)
    return {
        "evidence_a": ev_a.model_dump(),
        "evidence_b": ev_b.model_dump(),
        "execution_log": [
            f"[5/14] Retrieved isolated evidence: Company A={len(ev_a.retrieval.results)} passages, "
            f"Company B={len(ev_b.retrieval.results)} passages."
        ],
    }


def node_06_run_financial_analysis(state: MergerGraphState) -> dict[str, Any]:
    pa = CompanyResearchProfile(**state["profile_a"])
    pb = CompanyResearchProfile(**state["profile_b"])
    fin_summary = {
        "company_a": {
            "accounting_passed": pa.accounting_validation.passed,
            "debt_to_equity": pa.debt_to_equity,
            "current_ratio": pa.current_ratio,
            "interest_coverage": pa.interest_coverage,
            "operating_margin": pa.operating_margin,
            "roe": pa.return_on_equity,
        },
        "company_b": {
            "accounting_passed": pb.accounting_validation.passed,
            "debt_to_equity": pb.debt_to_equity,
            "current_ratio": pb.current_ratio,
            "interest_coverage": pb.interest_coverage,
            "operating_margin": pb.operating_margin,
            "roe": pb.return_on_equity,
        },
    }
    return {
        "financial_analysis": fin_summary,
        "execution_log": [
            f"[6/14] Completed financial ratio & accounting invariant analysis "
            f"(A D/E={pa.debt_to_equity:.2f}x, B D/E={pb.debt_to_equity:.2f}x)."
        ],
    }


def node_07_run_credit_risk_analysis(state: MergerGraphState) -> dict[str, Any]:
    pa = CompanyResearchProfile(**state["profile_a"])
    pb = CompanyResearchProfile(**state["profile_b"])

    feat_a = CreditFeatures(
        debt_to_equity=max(0.0, pa.debt_to_equity),
        current_ratio=max(0.0, pa.current_ratio),
        interest_coverage=pa.interest_coverage,
        operating_margin=max(-2.0, min(1.0, pa.operating_margin)),
        total_assets_m=max(1.0, pa.total_assets_m),
        tx_velocity_30m=2.0,
        utility_bill_punctuality=0.95,
        credit_inquiries_last_6m=1,
    )
    feat_b = CreditFeatures(
        debt_to_equity=max(0.0, pb.debt_to_equity),
        current_ratio=max(0.0, pb.current_ratio),
        interest_coverage=pb.interest_coverage,
        operating_margin=max(-2.0, min(1.0, pb.operating_margin)),
        total_assets_m=max(1.0, pb.total_assets_m),
        tx_velocity_30m=2.5,
        utility_bill_punctuality=0.92,
        credit_inquiries_last_6m=2,
    )

    crd_a = credit_risk_service.evaluate_credit_risk(feat_a, provenance=pa.provenance)
    crd_b = credit_risk_service.evaluate_credit_risk(feat_b, provenance=pb.provenance)

    return {
        "credit_a": crd_a.model_dump(),
        "credit_b": crd_b.model_dump(),
        "execution_log": [
            f"[7/14] Evaluated LightGBM + TreeSHAP Credit Risk: "
            f"{pa.company_name}={crd_a.rating_tier} (PD {crd_a.default_probability:.2%}), "
            f"{pb.company_name}={crd_b.rating_tier} (PD {crd_b.default_probability:.2%})."
        ],
    }


def _analyze_entity_sentiment(profile_dict: dict[str, Any], evidence_dict: dict[str, Any]) -> dict[str, Any]:
    texts: list[str] = []
    for item in (evidence_dict.get("retrieval") or {}).get("results") or []:
        if item.get("text"):
            texts.append(item["text"][:400])
    for n in profile_dict.get("news_headlines") or []:
        if n.get("headline"):
            texts.append(n["headline"])

    if not texts:
        return {
            "status": "NO_TEXT_AVAILABLE",
            "label": "neutral",
            "confidence": 0.0,
            "passages_analyzed": 0,
            "note": "No uploaded filing passages or live news headlines available for FinBERT scoring.",
        }

    combined_text = " ".join(texts)[:512]
    res = nlp_service.analyze_text(combined_text)
    return {
        "status": "ANALYZED",
        "label": res.label.value,
        "confidence": round(res.confidence, 4),
        "scores": res.scores,
        "passages_analyzed": len(texts),
    }


def node_08_run_news_sentiment_analysis(state: MergerGraphState) -> dict[str, Any]:
    sent_a = _analyze_entity_sentiment(state["profile_a"], state["evidence_a"])
    sent_b = _analyze_entity_sentiment(state["profile_b"], state["evidence_b"])
    return {
        "sentiment_a": sent_a,
        "sentiment_b": sent_b,
        "execution_log": [
            f"[8/14] Executed FinBERT Sentiment Analysis: "
            f"Company A={sent_a['label'].upper()} ({sent_a['passages_analyzed']} texts), "
            f"Company B={sent_b['label'].upper()} ({sent_b['passages_analyzed']} texts)."
        ],
    }


def node_09_run_quant_risk_engines(state: MergerGraphState) -> dict[str, Any]:
    pa = CompanyResearchProfile(**state["profile_a"])
    pb = CompanyResearchProfile(**state["profile_b"])

    # Scale volatility by leverage so higher-leverage firms exhibit realistic tail risk
    vol_a = min(0.65, max(0.14, 0.16 + 0.03 * pa.debt_to_equity))
    vol_b = min(0.65, max(0.14, 0.16 + 0.03 * pb.debt_to_equity))

    params_a = MarketRiskParameters(
        portfolio_value=max(1.0, pa.total_assets_m * 1_000_000.0),
        confidence_level=0.99,
        time_horizon_days=10,
        num_simulations=20_000,
        base_annual_volatility=vol_a,
        stress_scenario=MacroScenario(rate_shock_bps=100.0, vol_shock_pct=15.0),
        random_seed=42,
        provenance=pa.provenance,
    )
    params_b = MarketRiskParameters(
        portfolio_value=max(1.0, pb.total_assets_m * 1_000_000.0),
        confidence_level=0.99,
        time_horizon_days=10,
        num_simulations=20_000,
        base_annual_volatility=vol_b,
        stress_scenario=MacroScenario(rate_shock_bps=100.0, vol_shock_pct=15.0),
        random_seed=43,
        provenance=pb.provenance,
    )

    mkt_a = market_risk_service.run_market_risk_simulation(params_a)
    mkt_b = market_risk_service.run_market_risk_simulation(params_b)
    bt_a = market_risk_service.run_var_backtest(mkt_a, num_days=250, regime_vol_multiplier=1.0)
    bt_b = market_risk_service.run_var_backtest(mkt_b, num_days=250, regime_vol_multiplier=1.0)

    return {
        "market_a": mkt_a.model_dump(),
        "market_b": mkt_b.model_dump(),
        "backtest_a": bt_a.model_dump(),
        "backtest_b": bt_b.model_dump(),
        "execution_log": [
            f"[9/14] Simulated 10-day 99% Monte Carlo VaR/CVaR & Kupiec backtests "
            f"(A VaR=${mkt_a.var_amount:,.0f}, B VaR=${mkt_b.var_amount:,.0f})."
        ],
    }


def node_10_run_graph_and_systemic_risk(state: MergerGraphState) -> dict[str, Any]:
    net = systemic_risk_service.get_prototype_5node_network()
    sys_req = SystemicRiskRequest(
        network=net,
        shock=InitialShock(shocked_node_id="bank_beta", shock_magnitude=0.85),
    )
    sys_res = systemic_risk_service.run_systemic_risk_simulation(sys_req)

    tx_graph = transaction_service.get_synthetic_dataset()
    tx_res = transaction_service.run_transaction_network_analysis(
        TransactionAnalysisRequest(network=tx_graph)
    )
    return {
        "systemic_result": sys_res.model_dump(),
        "transaction_result": tx_res.model_dump(),
        "execution_log": [
            f"[10/14] Executed DebtRank Systemic Contagion (SVI={sys_res.metrics.systemic_vulnerability_index:.4f}) "
            f"and GraphSAGE AML topology scan ({len(tx_res.flagged_subgraphs)} flagged subgraphs)."
        ],
    }


def node_11_compare_companies(state: MergerGraphState) -> dict[str, Any]:
    pa = CompanyResearchProfile(**state["profile_a"])
    pb = CompanyResearchProfile(**state["profile_b"])
    ca = state["credit_a"]
    cb = state["credit_b"]
    ma = state["market_a"]
    mb = state["market_b"]

    rows = [
        {
            "Metric": "Total Assets ($M)",
            "Company A": f"${pa.total_assets_m:,.2f}M",
            "Company B": f"${pb.total_assets_m:,.2f}M",
            "Relative / Delta": f"{pa.total_assets_m / max(pb.total_assets_m, 1.0):.2f}x scale",
            "Source / Classification": f"A: {pa.field_provenance.get('total_assets', 'N/A')} | B: {pb.field_provenance.get('total_assets', 'N/A')}",
        },
        {
            "Metric": "Total Liabilities ($M)",
            "Company A": f"${pa.total_liabilities_m:,.2f}M",
            "Company B": f"${pb.total_liabilities_m:,.2f}M",
            "Relative / Delta": f"${pa.total_liabilities_m - pb.total_liabilities_m:+,.2f}M",
            "Source / Classification": f"A: {pa.field_provenance.get('total_liabilities', 'N/A')} | B: {pb.field_provenance.get('total_liabilities', 'N/A')}",
        },
        {
            "Metric": "Shareholders' Equity ($M)",
            "Company A": f"${pa.total_equity_m:,.2f}M",
            "Company B": f"${pb.total_equity_m:,.2f}M",
            "Relative / Delta": f"${pa.total_equity_m - pb.total_equity_m:+,.2f}M",
            "Source / Classification": f"A: {pa.field_provenance.get('total_equity', 'N/A')} | B: {pb.field_provenance.get('total_equity', 'N/A')}",
        },
        {
            "Metric": "Revenue ($M)",
            "Company A": f"${pa.revenue_m:,.2f}M",
            "Company B": f"${pb.revenue_m:,.2f}M",
            "Relative / Delta": f"${pa.revenue_m + pb.revenue_m:,.2f}M combined base",
            "Source / Classification": f"A: {pa.field_provenance.get('revenue', 'N/A')} | B: {pb.field_provenance.get('revenue', 'N/A')}",
        },
        {
            "Metric": "Debt-to-Equity Ratio",
            "Company A": f"{pa.debt_to_equity:.2f}x",
            "Company B": f"{pb.debt_to_equity:.2f}x",
            "Relative / Delta": f"{pa.debt_to_equity - pb.debt_to_equity:+.2f}x",
            "Source / Classification": "CALCULATED_RATIO",
        },
        {
            "Metric": "Current Ratio (Liquidity)",
            "Company A": f"{pa.current_ratio:.2f}x",
            "Company B": f"{pb.current_ratio:.2f}x",
            "Relative / Delta": f"{pa.current_ratio - pb.current_ratio:+.2f}x",
            "Source / Classification": "CALCULATED_RATIO",
        },
        {
            "Metric": "LightGBM Credit Rating & PD",
            "Company A": f"{ca['rating_tier']} ({ca['default_probability']:.2%})",
            "Company B": f"{cb['rating_tier']} ({cb['default_probability']:.2%})",
            "Relative / Delta": f"{(ca['default_probability'] - cb['default_probability']) * 100:+.2f} pp PD",
            "Source / Classification": "MODEL_PREDICTION (LightGBM + TreeSHAP)",
        },
        {
            "Metric": "99% 10-Day Stressed VaR (%)",
            "Company A": f"{ma['var_percentage']:.2f}% (${ma['var_amount']:,.0f})",
            "Company B": f"{mb['var_percentage']:.2f}% (${mb['var_amount']:,.0f})",
            "Relative / Delta": f"{ma['var_percentage'] - mb['var_percentage']:+.2f}%",
            "Source / Classification": "SIMULATED_SCENARIO (20k Monte Carlo paths)",
        },
    ]
    return {
        "comparison_table": rows,
        "execution_log": ["[11/14] Built side-by-side financial, credit, and tail-risk comparison matrix."],
    }


def node_12_generate_combined_assessment(state: MergerGraphState) -> dict[str, Any]:
    pa = CompanyResearchProfile(**state["profile_a"])
    pb = CompanyResearchProfile(**state["profile_b"])
    assump = MergerPurchaseAssumptions(**(state.get("assumptions") or {}))

    pf = compute_pro_forma_merger(
        a_assets_m=pa.total_assets_m,
        a_liab_m=pa.total_liabilities_m,
        a_equity_m=pa.total_equity_m,
        b_assets_m=pb.total_assets_m,
        b_liab_m=pb.total_liabilities_m,
        b_equity_m=pb.total_equity_m,
        a_revenue_m=pa.revenue_m,
        b_revenue_m=pb.revenue_m,
        a_ebit_m=pa.ebit_m,
        b_ebit_m=pb.ebit_m,
        assumptions=assump,
        limitations=pa.limitations + pb.limitations,
    )

    # Evaluate Credit Risk of the Pro-Forma Combined Entity
    pf_curr_assets = max(10.0, pa.current_assets_m + pb.current_assets_m - pf.cash_used_m - pf.integration_cost_m)
    pf_curr_liab = max(10.0, pa.current_liabilities_m + pb.current_liabilities_m)
    pf_curr_ratio = round(pf_curr_assets / pf_curr_liab, 4)
    pf_debt = pa.total_debt_m + pb.total_debt_m + pf.new_acquisition_debt_m
    pf_icr = round(pf.standalone_combined_ebit_m / max(pf_debt * 0.055, 1.0), 4)
    pf_op_margin = round(
        max(-1.5, min(0.95, pf.standalone_combined_ebit_m / max(pf.standalone_combined_revenue_m, 1.0))), 4
    )

    comb_feat = CreditFeatures(
        debt_to_equity=max(0.0, pf.pro_forma_debt_to_equity),
        current_ratio=max(0.0, pf_curr_ratio),
        interest_coverage=pf_icr,
        operating_margin=pf_op_margin,
        total_assets_m=max(1.0, pf.pro_forma_assets_m),
        tx_velocity_30m=2.2,
        utility_bill_punctuality=0.94,
        credit_inquiries_last_6m=2,
    )
    comb_crd = credit_risk_service.evaluate_credit_risk(comb_feat, provenance=DataProvenance.PROTOTYPE)

    # Evaluate Monte Carlo Market Risk of the Pro-Forma Combined Entity
    comb_vol = min(0.65, max(0.14, 0.15 + 0.028 * pf.pro_forma_debt_to_equity))
    comb_mkt_params = MarketRiskParameters(
        portfolio_value=max(1.0, pf.pro_forma_assets_m * 1_000_000.0),
        confidence_level=0.99,
        time_horizon_days=10,
        num_simulations=20_000,
        base_annual_volatility=comb_vol,
        stress_scenario=MacroScenario(rate_shock_bps=100.0, vol_shock_pct=15.0),
        random_seed=44,
        provenance=DataProvenance.PROTOTYPE,
    )
    comb_mkt = market_risk_service.run_market_risk_simulation(comb_mkt_params)

    return {
        "pro_forma_result": pf.model_dump(),
        "combined_credit": comb_crd.model_dump(),
        "combined_market": comb_mkt.model_dump(),
        "execution_log": [
            f"[12/14] Modeled IFRS 3 / ASC 805 Pro-Forma Combined Entity: "
            f"Pro-Forma Assets=${pf.pro_forma_assets_m:,.1f}M, Goodwill=${pf.goodwill_created_m:,.1f}M, "
            f"Combined Rating={comb_crd.rating_tier} (PD {comb_crd.default_probability:.2%})."
        ],
    }


def node_13_execute_pydantic_guardrails(state: MergerGraphState) -> dict[str, Any]:
    ctx = merger_context_service.get_analysis_context(state["analysis_id"])
    assert ctx is not None
    pa = CompanyResearchProfile(**state["profile_a"])
    pb = CompanyResearchProfile(**state["profile_b"])
    pf = ProFormaMergerResult(**state["pro_forma_result"])
    ma = state["market_a"]
    mb = state["market_b"]
    mc = state["combined_market"]
    ca = state["credit_a"]
    cb = state["credit_b"]
    cc = state["combined_credit"]

    checks: list[ValidationResult] = [
        merger_context_service.validate_context_isolation(ctx),
        pa.accounting_validation,
        pb.accounting_validation,
        pf.accounting_validation,
        CentralGuardrailEngine.check_market_risk(ma["var_amount"], ma["cvar_amount"]),
        CentralGuardrailEngine.check_market_risk(mb["var_amount"], mb["cvar_amount"]),
        CentralGuardrailEngine.check_market_risk(mc["var_amount"], mc["cvar_amount"]),
        CentralGuardrailEngine.check_probability(ca["default_probability"], "company_a_pd"),
        CentralGuardrailEngine.check_probability(cb["default_probability"], "company_b_pd"),
        CentralGuardrailEngine.check_probability(cc["default_probability"], "combined_pd"),
    ]
    overall = CentralGuardrailEngine.aggregate_verdicts(checks)
    return {
        "guardrail_validation": overall.model_dump(),
        "guardrail_action": overall.action.value,
        "execution_log": [
            f"[13/14] Executed 10 Pydantic & deterministic guardrail checks across both companies and pro-forma entity: "
            f"verdict={overall.action.value} (passed={overall.passed})."
        ],
    }


def node_14_generate_due_diligence_report(state: MergerGraphState) -> dict[str, Any]:
    ctx = merger_context_service.get_analysis_context(state["analysis_id"])
    assert ctx is not None
    pa = CompanyResearchProfile(**state["profile_a"])
    pb = CompanyResearchProfile(**state["profile_b"])
    pf = ProFormaMergerResult(**state["pro_forma_result"])
    ca = state["credit_a"]
    cb = state["credit_b"]
    cc = state["combined_credit"]
    ma = state["market_a"]
    mb = state["market_b"]
    mc = state["combined_market"]
    sa = state["sentiment_a"]
    sb = state["sentiment_b"]
    sys_r = state["systemic_result"]
    tx_r = state["transaction_result"]
    gv = ValidationResult(**state["guardrail_validation"])

    # Optional Gemini executive summary enhancement when configured
    default_exec_summary = (
        f"Comparative {ctx.transaction_type.value} due-diligence analysis (`{ctx.analysis_id}`) between "
        f"**{ctx.company_a_name}** (`{ctx.company_a_id}`) and **{ctx.company_b_name}** (`{ctx.company_b_id}`) "
        f"for reporting period **{ctx.analysis_period}**. Standalone credit assessment grades {ctx.company_a_name} "
        f"at **{ca['rating_tier']}** (PD {ca['default_probability']:.2%}) and {ctx.company_b_name} at "
        f"**{cb['rating_tier']}** (PD {cb['default_probability']:.2%}). Under purchase-accounting assumptions "
        f"({pf.assumptions.acquisition_premium_pct:.1f}% acquisition premium, {pf.assumptions.debt_funding_pct:.0f}% debt / "
        f"{pf.assumptions.cash_funding_pct:.0f}% cash / {pf.assumptions.stock_funding_pct:.0f}% stock funding), "
        f"the combined pro-forma entity carries **${pf.pro_forma_assets_m:,.2f}M** in assets, "
        f"**${pf.goodwill_created_m:,.2f}M** in goodwill, a pro-forma Debt-to-Equity ratio of **{pf.pro_forma_debt_to_equity:.2f}x**, "
        f"and a post-transaction credit rating of **{cc['rating_tier']}** (PD {cc['default_probability']:.2%}). "
        f"Deterministic guardrail verdict: **{gv.action.value}**."
    )
    ai_summary = None
    if gemini_service.is_gemini_configured():
        ai_summary = gemini_service.generate_cro_briefing(
            {
                "transaction_type": ctx.transaction_type.value,
                "company_a": {"name": pa.company_name, "rating": ca["rating_tier"], "pd": ca["default_probability"], "dte": pa.debt_to_equity},
                "company_b": {"name": pb.company_name, "rating": cb["rating_tier"], "pd": cb["default_probability"], "dte": pb.debt_to_equity},
                "pro_forma": {
                    "assets_m": pf.pro_forma_assets_m,
                    "goodwill_m": pf.goodwill_created_m,
                    "dte": pf.pro_forma_debt_to_equity,
                    "combined_rating": cc["rating_tier"],
                    "combined_pd": cc["default_probability"],
                },
                "guardrail_verdict": gv.action.value,
            }
        )
    exec_summary = ai_summary or default_exec_summary

    risk_matrix = [
        {
            "Risk Domain": "Balance Sheet & Leverage Risk",
            "Company A": f"D/E {pa.debt_to_equity:.2f}x",
            "Company B": f"D/E {pb.debt_to_equity:.2f}x",
            "Combined Pro-Forma": f"D/E {pf.pro_forma_debt_to_equity:.2f}x",
            "Severity": "HIGH" if pf.pro_forma_debt_to_equity > 2.5 else "MEDIUM" if pf.pro_forma_debt_to_equity > 1.5 else "LOW",
        },
        {
            "Risk Domain": "Counterparty Credit Default Risk (LightGBM)",
            "Company A": f"{ca['rating_tier']} ({ca['default_probability']:.2%})",
            "Company B": f"{cb['rating_tier']} ({cb['default_probability']:.2%})",
            "Combined Pro-Forma": f"{cc['rating_tier']} ({cc['default_probability']:.2%})",
            "Severity": cc["risk_category"].upper(),
        },
        {
            "Risk Domain": "Market Tail Risk (99% 10d Stressed VaR)",
            "Company A": f"${ma['var_amount']:,.0f} ({ma['var_percentage']:.2f}%)",
            "Company B": f"${mb['var_amount']:,.0f} ({mb['var_percentage']:.2f}%)",
            "Combined Pro-Forma": f"${mc['var_amount']:,.0f} ({mc['var_percentage']:.2f}%)",
            "Severity": "HIGH" if mc["var_percentage"] > 8.0 else "MEDIUM",
        },
        {
            "Risk Domain": "Purchase Accounting & Goodwill Dilution",
            "Company A": "Acquirer / Partner A",
            "Company B": f"Target Equity Eliminated: ${pf.target_equity_eliminated_m:,.1f}M",
            "Combined Pro-Forma": f"Goodwill Created: ${pf.goodwill_created_m:,.1f}M",
            "Severity": "HIGH" if pf.goodwill_created_m > 0.3 * pf.pro_forma_equity_m else "LOW",
        },
    ]

    all_sources = pa.citations + pb.citations
    for role_label, entity in (("Company A", ctx.company_a), ("Company B", ctx.company_b)):
        for src_str in entity.source_associations:
            all_sources.append(
                {
                    "company_id": entity.company_id,
                    "company_name": entity.company_name,
                    "role": role_label,
                    "source": src_str,
                    "reporting_period": ctx.analysis_period,
                }
            )

    final_assessment = (
        f"Based on quantitative due diligence for **{ctx.company_a_name}** and **{ctx.company_b_name}** "
        f"({ctx.transaction_type.value}, period `{ctx.analysis_period}`), the pro-forma combined entity achieves "
        f"a credit rating of **{cc['rating_tier']}** (PD **{cc['default_probability']:.2%}**) vs standalone ratings "
        f"of **{ca['rating_tier']}** and **{cb['rating_tier']}**. "
        f"All purchase-accounting invariants (Assets = Liabilities + Equity) and risk ordering invariants (CVaR >= VaR) "
        f"returned guardrail verdict **{gv.action.value}**. "
        + (
            f"Note: {len(pa.limitations) + len(pb.limitations)} data limitation(s) were recorded where specific line items "
            "were modeled as explicit benchmark assumptions."
            if (pa.limitations or pb.limitations)
            else "All financial line items were grounded in uploaded regulatory filings."
        )
    )

    md_lines = [
        f"# Corporate Merger Intelligence Due-Diligence Report (`{ctx.analysis_id}`)",
        f"**Transaction Structure:** {ctx.transaction_type.value} | **Analysis Period:** {ctx.analysis_period} | **Guardrail Verdict:** {gv.action.value}",
        "",
        "## 1. Executive Summary",
        exec_summary,
        "",
        "## 2. Individual Company Analysis",
        f"- **Company A ({pa.company_name}, `{pa.company_id}`):** Assets ${pa.total_assets_m:,.2f}M, Liabilities ${pa.total_liabilities_m:,.2f}M, Equity ${pa.total_equity_m:,.2f}M, Rating {ca['rating_tier']} (PD {ca['default_probability']:.2%}).",
        f"- **Company B ({pb.company_name}, `{pb.company_id}`):** Assets ${pb.total_assets_m:,.2f}M, Liabilities ${pb.total_liabilities_m:,.2f}M, Equity ${pb.total_equity_m:,.2f}M, Rating {cb['rating_tier']} (PD {cb['default_probability']:.2%}).",
        "",
        "## 3. Financial Comparison",
        f"- Scale ratio (Company A / Company B Assets): {pa.total_assets_m / max(pb.total_assets_m, 1.0):.2f}x",
        f"- Standalone Debt-to-Equity: {pa.company_name} = {pa.debt_to_equity:.2f}x vs {pb.company_name} = {pb.debt_to_equity:.2f}x",
        "",
        "## 4. Document Findings & Isolation Audit",
        f"- Company A Indexed Chunks: {state['doc_stats_a']['num_chunks']} ({state['doc_stats_a']['num_table_chunks']} tables)",
        f"- Company B Indexed Chunks: {state['doc_stats_b']['num_chunks']} ({state['doc_stats_b']['num_table_chunks']} tables)",
        "",
        "## 5. Market and News Intelligence",
        f"- Company A FinBERT Tone: {sa['label'].upper()} | Company B FinBERT Tone: {sb['label'].upper()}",
        "",
        "## 6. Credit Risk (LightGBM & TreeSHAP)",
        f"- Company A Top Risk Drivers: {', '.join(ca.get('top_risk_drivers') or ['None'])}",
        f"- Company B Top Risk Drivers: {', '.join(cb.get('top_risk_drivers') or ['None'])}",
        "",
        "## 7. Fraud and Anomaly Findings (GraphSAGE & Network Cycles)",
        f"- Flagged Subgraphs: {len(tx_r.get('flagged_subgraphs', []))} | Circular Patterns: {len(tx_r.get('circular_patterns', []))}",
        "",
        "## 8. Combined Financial Position (IFRS 3 / ASC 805 Purchase Accounting)",
        f"- Naive Sum Assets: ${pf.naive_combined_assets_m:,.2f}M vs Pro-Forma Assets: ${pf.pro_forma_assets_m:,.2f}M",
        f"- Purchase Consideration: ${pf.purchase_consideration_m:,.2f}M | Goodwill Created: ${pf.goodwill_created_m:,.2f}M | Target Equity Eliminated: ${pf.target_equity_eliminated_m:,.2f}M",
        f"- Pro-Forma Liabilities: ${pf.pro_forma_liabilities_m:,.2f}M | Pro-Forma Equity: ${pf.pro_forma_equity_m:,.2f}M",
        "",
        "## 9. Merger Synergy Simulation (Separately Modeled Assumptions)",
        f"- Standalone Combined EBIT: ${pf.standalone_combined_ebit_m:,.2f}M -> Synergy-Adjusted EBIT: ${pf.synergy_adjusted_ebit_m:,.2f}M (Net Year-1 Impact after ${pf.integration_cost_m:,.1f}M integration cost: ${pf.net_year1_synergy_impact_m:+,.2f}M)",
        "",
        "## 10. Systemic Risk (DebtRank Contagion)",
        f"- Systemic Vulnerability Index (SVI): {sys_r['metrics']['systemic_vulnerability_index']:.4f} | Secondary Defaults: {sys_r['metrics']['blast_radius']} banks",
        "",
        "## 11. Stress Testing (Monte Carlo VaR / CVaR & Kupiec Backtest)",
        f"- Combined Pro-Forma 99% 10-Day VaR: ${mc['var_amount']:,.2f} ({mc['var_percentage']:.2f}%) | CVaR: ${mc['cvar_amount']:,.2f}",
        "",
        "## 12. Risk Matrix",
        *[f"- **{r['Risk Domain']}**: A={r['Company A']} | B={r['Company B']} | Combined={r['Combined Pro-Forma']} [{r['Severity']}]" for r in risk_matrix],
        "",
        "## 13. Final Assessment & Limitations",
        final_assessment,
        *[f"  - *Limitation:* {lim}" for lim in (pa.limitations + pb.limitations)],
        "",
        "## 14. Sources and References",
        *[f"- {s}" for s in all_sources],
    ]

    report_obj = DueDiligenceReport(
        executive_summary=exec_summary,
        individual_company_analysis={
            "company_a": state["profile_a"],
            "company_b": state["profile_b"],
        },
        financial_comparison=state["comparison_table"],
        document_findings={
            "company_a_stats": state["doc_stats_a"],
            "company_b_stats": state["doc_stats_b"],
            "company_a_evidence": state["evidence_a"],
            "company_b_evidence": state["evidence_b"],
        },
        market_and_news_intelligence={
            "company_a_quote": pa.market_quote.model_dump() if pa.market_quote else None,
            "company_b_quote": pb.market_quote.model_dump() if pb.market_quote else None,
            "company_a_sentiment": sa,
            "company_b_sentiment": sb,
        },
        credit_risk={
            "company_a": ca,
            "company_b": cb,
            "combined_pro_forma": cc,
        },
        fraud_and_anomaly_findings={
            "flagged_subgraphs": len(tx_r.get("flagged_subgraphs", [])),
            "circular_patterns": len(tx_r.get("circular_patterns", [])),
            "compliance_summary": tx_r.get("compliance_summary", ""),
        },
        combined_financial_position=pf.model_dump(),
        merger_simulation={
            "assumptions": pf.assumptions.model_dump(),
            "standalone_combined_revenue_m": pf.standalone_combined_revenue_m,
            "synergy_adjusted_revenue_m": pf.synergy_adjusted_revenue_m,
            "standalone_combined_ebit_m": pf.standalone_combined_ebit_m,
            "synergy_adjusted_ebit_m": pf.synergy_adjusted_ebit_m,
            "net_year1_synergy_impact_m": pf.net_year1_synergy_impact_m,
        },
        systemic_risk=sys_r.get("metrics", {}),
        stress_testing={
            "company_a_market": ma,
            "company_b_market": mb,
            "combined_market": mc,
            "company_a_backtest": state["backtest_a"],
            "company_b_backtest": state["backtest_b"],
        },
        risk_matrix=risk_matrix,
        final_assessment=final_assessment,
        sources_and_references=all_sources,
        markdown_report="\n".join(md_lines),
    )

    return {
        "report": report_obj.model_dump(),
        "execution_log": ["[14/14] Generated 14-section Consolidated Corporate Merger Due-Diligence Report."],
    }


def build_merger_workflow_graph() -> StateGraph:
    """Assemble the 14-node LangGraph StateGraph for Corporate Merger Intelligence."""
    builder = StateGraph(MergerGraphState)

    builder.add_node("research_company_a", node_01_research_company_a)
    builder.add_node("research_company_b", node_02_research_company_b)
    builder.add_node("process_company_a_docs", node_03_process_company_a_docs)
    builder.add_node("process_company_b_docs", node_04_process_company_b_docs)
    builder.add_node("retrieve_company_evidence", node_05_retrieve_company_evidence)
    builder.add_node("run_financial_analysis", node_06_run_financial_analysis)
    builder.add_node("run_credit_risk_analysis", node_07_run_credit_risk_analysis)
    builder.add_node("run_news_sentiment_analysis", node_08_run_news_sentiment_analysis)
    builder.add_node("run_quant_risk_engines", node_09_run_quant_risk_engines)
    builder.add_node("run_graph_and_systemic_risk", node_10_run_graph_and_systemic_risk)
    builder.add_node("compare_companies", node_11_compare_companies)
    builder.add_node("generate_combined_assessment", node_12_generate_combined_assessment)
    builder.add_node("execute_pydantic_guardrails", node_13_execute_pydantic_guardrails)
    builder.add_node("generate_due_diligence_report", node_14_generate_due_diligence_report)

    builder.add_edge(START, "research_company_a")
    builder.add_edge("research_company_a", "research_company_b")
    builder.add_edge("research_company_b", "process_company_a_docs")
    builder.add_edge("process_company_a_docs", "process_company_b_docs")
    builder.add_edge("process_company_b_docs", "retrieve_company_evidence")
    builder.add_edge("retrieve_company_evidence", "run_financial_analysis")
    builder.add_edge("run_financial_analysis", "run_credit_risk_analysis")
    builder.add_edge("run_credit_risk_analysis", "run_news_sentiment_analysis")
    builder.add_edge("run_news_sentiment_analysis", "run_quant_risk_engines")
    builder.add_edge("run_quant_risk_engines", "run_graph_and_systemic_risk")
    builder.add_edge("run_graph_and_systemic_risk", "compare_companies")
    builder.add_edge("compare_companies", "generate_combined_assessment")
    builder.add_edge("generate_combined_assessment", "execute_pydantic_guardrails")
    builder.add_edge("execute_pydantic_guardrails", "generate_due_diligence_report")
    builder.add_edge("generate_due_diligence_report", END)

    return builder


compiled_merger_workflow = build_merger_workflow_graph().compile()


def run_merger_intelligence_workflow(
    analysis_id: str,
    assumptions: MergerPurchaseAssumptions | None = None,
) -> MergerWorkflowResponse:
    """Execute the full 14-step LangGraph Corporate Merger Intelligence workflow for `analysis_id`."""
    ctx = merger_context_service.get_analysis_context(analysis_id)
    if ctx is None:
        raise ValueError(f"Merger analysis context '{analysis_id}' not found.")

    merger_context_service.update_execution_status(analysis_id, AnalysisExecutionStatus.RUNNING)

    initial_state: MergerGraphState = {
        "analysis_id": analysis_id,
        "assumptions": (assumptions or MergerPurchaseAssumptions()).model_dump(),
        "execution_log": [],
    }

    final_state = compiled_merger_workflow.invoke(initial_state)

    g_action = final_state.get("guardrail_action", "PASS")
    final_status = (
        AnalysisExecutionStatus.BLOCKED
        if g_action == "BLOCK"
        else AnalysisExecutionStatus.FLAGGED
        if g_action == "FLAG"
        else AnalysisExecutionStatus.COMPLETED
    )
    updated_ctx = merger_context_service.update_execution_status(analysis_id, final_status)

    return MergerWorkflowResponse(
        analysis_id=updated_ctx.analysis_id,
        company_a_id=updated_ctx.company_a_id,
        company_b_id=updated_ctx.company_b_id,
        company_a_name=updated_ctx.company_a_name,
        company_b_name=updated_ctx.company_b_name,
        transaction_type=updated_ctx.transaction_type.value,
        analysis_period=updated_ctx.analysis_period,
        execution_status=updated_ctx.execution_status.value,
        guardrail_action=g_action,
        guardrail_validation=ValidationResult(**final_state["guardrail_validation"]),
        company_a_profile=CompanyResearchProfile(**final_state["profile_a"]),
        company_b_profile=CompanyResearchProfile(**final_state["profile_b"]),
        company_a_credit=CreditRiskEvaluation(**final_state["credit_a"]),
        company_b_credit=CreditRiskEvaluation(**final_state["credit_b"]),
        combined_credit=CreditRiskEvaluation(**final_state["combined_credit"]),
        company_a_market=MarketRiskSimulationResult(**final_state["market_a"]),
        company_b_market=MarketRiskSimulationResult(**final_state["market_b"]),
        combined_market=MarketRiskSimulationResult(**final_state["combined_market"]),
        pro_forma=ProFormaMergerResult(**final_state["pro_forma_result"]),
        report=DueDiligenceReport(**final_state["report"]),
        execution_log=final_state.get("execution_log") or [],
    )
