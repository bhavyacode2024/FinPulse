"""FinPulse Interactive Decision-Support Dashboard.

Built on Streamlit & Plotly integrating the full 10-phase FinPulse engine:
1. Executive Overview
2. Document Evidence
3. Financial Metrics
4. Credit Risk
5. Market Risk
6. VaR/CVaR Distribution
7. Systemic Risk
8. Contagion Network
9. Fraud/Transaction Network
10. Guardrail Status
11. Evidence/Sources
"""

import os
import sys
from pathlib import Path

os.environ.setdefault("KMP_DUPLICATE_LIB_OK", "TRUE")
os.environ.setdefault("OMP_NUM_THREADS", "1")
import lightgbm as _lgb  # noqa: F401, E402

# Disambiguate sys.path: ensure root directory precedes dashboard/ so
# 'app' imports the top-level 'app/' package rather than this 'dashboard/app.py' script.
_ROOT_DIR = str(Path(__file__).resolve().parent.parent)
_DASHBOARD_DIR = str(Path(__file__).resolve().parent)
while _DASHBOARD_DIR in sys.path:
    sys.path.remove(_DASHBOARD_DIR)
if _ROOT_DIR not in sys.path:
    sys.path.insert(0, _ROOT_DIR)
sys.path.append(_DASHBOARD_DIR)

import streamlit as st

import importlib
import dashboard.theme as _theme_mod
import dashboard.components.live_broadcast as _lb_mod
importlib.reload(_lb_mod)
import dashboard.components.credit_risk as _cr_mod
import dashboard.components.document_evidence as _de_mod
import dashboard.components.executive_overview as _exec_mod
import dashboard.components.financial_metrics as _fm_mod
import dashboard.components.guardrail_status as _gs_mod
import dashboard.components.market_risk as _mr_mod
import dashboard.components.market_ticker as _mt_mod
import dashboard.components.merger_intelligence as _mi_mod
import dashboard.components.rag_programming as _rp_mod
import dashboard.components.sidebar_upload as _su_mod
import dashboard.components.sources_evidence as _se_mod
import dashboard.components.systemic_risk as _sr_mod
import dashboard.components.transaction_network as _tn_mod

for _m in (
    _theme_mod,
    _lb_mod,
    _exec_mod,
    _cr_mod,
    _de_mod,
    _fm_mod,
    _gs_mod,
    _mr_mod,
    _mi_mod,
    _rp_mod,
    _su_mod,
    _se_mod,
    _sr_mod,
    _tn_mod,
):
    importlib.reload(_m)

apply_theme = _theme_mod.apply_theme
render_telemetry_banner = _theme_mod.render_telemetry_banner
render_executive_overview = _exec_mod.render_executive_overview
render_credit_risk = _cr_mod.render_credit_risk
render_document_evidence = _de_mod.render_document_evidence
render_financial_metrics = _fm_mod.render_financial_metrics
render_guardrail_status = _gs_mod.render_guardrail_status
render_market_risk = _mr_mod.render_market_risk
render_market_ticker = _mt_mod.render_market_ticker
render_merger_intelligence = _mi_mod.render_merger_intelligence
render_rag_programming = _rp_mod.render_rag_programming
render_sidebar_live_broadcast = _lb_mod.render_sidebar_live_broadcast
render_sidebar_upload_widget = _su_mod.render_sidebar_upload_widget
render_sources_evidence = _se_mod.render_sources_evidence
render_systemic_risk = _sr_mod.render_systemic_risk
render_transaction_network = _tn_mod.render_transaction_network

# Page Configuration
st.set_page_config(
    page_title="FinPulse | Financial Document Intelligence & Systemic Risk",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Apply Custom Epistemic Theme
apply_theme()


def main():
    # Sidebar Branding & Navigation
    st.sidebar.title("⚡ FinPulse")
    st.sidebar.caption("Decision-Support AI for Financial Intelligence & Systemic Risk")
    st.sidebar.markdown("---")

    navigation_options = [
        "1. Executive Overview",
        "2. Document Evidence",
        "3. Financial Metrics",
        "4. Credit Risk (LightGBM/SHAP)",
        "5. Market Risk & VaR/CVaR",
        "6. Systemic Risk & Contagion",
        "7. Fraud / Transaction Network",
        "8. Guardrail Status & Invariants",
        "9. Evidence & Sources Audit Trail",
        "10. RAG Quant Programming",
        "11. Corporate Merger Intelligence",
        "Panoramic View (All Tabs)",
    ]

    benchmark_labels = {
        "1. Executive Overview": "1. Executive Overview  [Aladdin Radar]",
        "2. Document Evidence": "2. Document Evidence  [Goldman SecDB SEC]",
        "3. Financial Metrics": "3. Financial Metrics  [Goldman SecDB Balance]",
        "4. Credit Risk (LightGBM/SHAP)": "4. Credit Risk  [JPMorgan Underwriting]",
        "5. Market Risk & VaR/CVaR": "5. Market Risk & VaR  [BlackRock Aladdin]",
        "6. Systemic Risk & Contagion": "6. Systemic Risk  [JPMorgan Interbank]",
        "7. Fraud / Transaction Network": "7. Transaction Network  [JioFinance / UPI]",
        "8. Guardrail Status & Invariants": "8. Guardrail Invariants  [Goldman SecDB]",
        "9. Evidence Audit  [Goldman SecDB Trace]": "9. Evidence Audit  [Goldman SecDB Trace]",
        "9. Evidence & Sources Audit Trail": "9. Evidence Audit  [Goldman SecDB Trace]",
        "10. RAG Quant Programming": "10. RAG Quant Programming  [Morgan Stanley / SecDB]",
        "11. Corporate Merger Intelligence": "11. Corporate Merger Intelligence  [M&A Advisory]",
        "Panoramic View (All Tabs)": "Panoramic View  [Unified Benchmarks]",
    }

    benchmark_details = {
        "1. Executive Overview": {
            "benchmark": "BlackRock Aladdin Benchmark",
            "domain": "Cross-Asset Enterprise Risk Radar",
            "description": "Multi-domain risk cockpit integrating market tail risk, counterparty PD, systemic blast radius, and transaction alerts into a unified executive view.",
            "badge_color": "#38bdf8",
        },
        "2. Document Evidence": {
            "benchmark": "Goldman Sachs SecDB Benchmark",
            "domain": "SEC Regulatory Filing Intelligence",
            "description": "Hybrid BM25 + FAISS retrieval extracting grounded footnote tables and FinBERT sentiment with exact page coordinates.",
            "badge_color": "#c084fc",
        },
        "3. Financial Metrics": {
            "benchmark": "Goldman Sachs SecDB Benchmark",
            "domain": "Deterministic Accounting Invariants",
            "description": "Real-time balance sheet equation verification (Assets = Liabilities + Equity) with zero tolerance for mathematical inconsistencies.",
            "badge_color": "#34d399",
        },
        "4. Credit Risk (LightGBM/SHAP)": {
            "benchmark": "JPMorgan Chase Benchmark",
            "domain": "Corporate Counterparty Underwriting",
            "description": "LightGBM probability of default (PD) with exact TreeSHAP attributions exposing drivers and mitigators across financial & alternative data.",
            "badge_color": "#818cf8",
        },
        "5. Market Risk & VaR/CVaR": {
            "benchmark": "BlackRock Aladdin Benchmark",
            "domain": "Portfolio Market Tail Risk (VaR / CVaR)",
            "description": "100,000 Monte Carlo paths simulating 99% 1-day Value-at-Risk and Expected Shortfall under macro rate and inflation shocks.",
            "badge_color": "#38bdf8",
        },
        "6. Systemic Risk & Contagion": {
            "benchmark": "JPMorgan Chase / Fed CCAR Benchmark",
            "domain": "Macroprudential Contagion & Capital Blast",
            "description": "DebtRank recursive stress algorithm tracking interbank domino insolvencies through Tier-1 capital depletion across the counterparty network.",
            "badge_color": "#f87171",
        },
        "7. Fraud / Transaction Network": {
            "benchmark": "JioFinance / UPI Payment Benchmark",
            "domain": "Real-Time Payment Flow & AML Topology",
            "description": "GraphSAGE inductive embeddings & cycle algorithms identifying circular layering loops, structuring (smurfing), and mule syndicates.",
            "badge_color": "#fbbf24",
        },
        "8. Guardrail Status & Invariants": {
            "benchmark": "Goldman Sachs SecDB Benchmark",
            "domain": "Strict Multi-Tier Safety Guardrails",
            "description": "Deterministic safety tripwires: automatically halts workflows on NaN/infinity, probability boundary breaches, or ungrounded citations.",
            "badge_color": "#34d399",
        },
        "9. Evidence & Sources Audit Trail": {
            "benchmark": "Goldman Sachs SecDB Benchmark",
            "domain": "Cryptographic Regulatory Auditability",
            "description": "Traceability matrix connecting high-stakes numeric conclusions back to primary regulatory filings and audited PDF page coordinates.",
            "badge_color": "#c084fc",
        },
        "10. RAG Quant Programming": {
            "benchmark": "Morgan Stanley DevX / SecDB Benchmark",
            "domain": "RAG-Grounded Financial Engineering & Code Sandbox",
            "description": "Synthesizes and executes Python quant models (Altman Z-Score, Covenant Stress, DuPont ROE, Cornish-Fisher) grounded in SEC filings and checked by safety guardrails.",
            "badge_color": "#06b6d4",
        },
        "11. Corporate Merger Intelligence": {
            "benchmark": "Goldman Sachs / JPMorgan M&A Advisory Benchmark",
            "domain": "Comparative Corporate Due-Diligence & M&A Context",
            "description": "Two-company comparative due-diligence workbench with strict per-company document isolation, transaction structure selection, and source traceability.",
            "badge_color": "#14b8a6",
        },
        "Panoramic View (All Tabs)": {
            "benchmark": "Unified Institutional Suite",
            "domain": "Multi-Engine Quantitative Synthesis",
            "description": "Concurrent execution across BlackRock Aladdin, JPMorgan, Goldman Sachs SecDB, JioFinance/UPI, and Morgan Stanley DevX benchmarks.",
            "badge_color": "#a855f7",
        },
    }

    selected_view = st.sidebar.radio(
        "Navigate Dashboard Views:",
        navigation_options,
        index=0,
        format_func=lambda opt: benchmark_labels.get(opt, opt),
    )

    # Active Benchmark Standards Card (Frosted Glass)
    active_bench = benchmark_details.get(selected_view)
    if active_bench:
        st.sidebar.markdown("---")
        st.sidebar.markdown(f"### 🏛️ {active_bench['benchmark']}")
        st.sidebar.caption(f"**Target Domain:** {active_bench['domain']}")
        st.sidebar.markdown(
            f"<div style='background: rgba(255, 255, 255, 0.10); border: 1px solid rgba(255,255,255,0.24); "
            f"border-left: 4px solid #10b981; border-radius: 14px; padding: 11px 13px; font-size: 0.76rem; "
            f"color: #f8fafc; line-height: 1.45; box-shadow: 0 6px 18px rgba(0, 0, 0, 0.25);'>"
            f"{active_bench['description']}</div>",
            unsafe_allow_html=True,
        )

    # Global Bloomberg Live Financial Broadcast Sidebar Widget & PDF Ingestion Widget
    st.sidebar.markdown("---")
    render_sidebar_live_broadcast(key_prefix="global_sidebar_")
    st.sidebar.markdown("---")
    render_sidebar_upload_widget(key_prefix="global_sidebar_")

    st.sidebar.markdown("---")
    st.sidebar.markdown("### 🏷️ Epistemic Legend")
    st.sidebar.markdown("🟢 **Calculated Result** (Deterministic math)")
    st.sidebar.markdown("🔵 **Model Prediction** (AI / ML inference)")
    st.sidebar.markdown("🟣 **Retrieved Evidence** (Verified document)")
    st.sidebar.markdown("🟡 **Synthetic Prototype** (Benchmark data)")
    st.sidebar.markdown("🛑 **Guardrail Alert** (Safety check)")

    st.sidebar.markdown("---")
    st.sidebar.caption("B.Tech Final-Year Capstone Project | Final Prototype")

    # Status banner driven by real state (indexed docs, latest VaR settings)
    from dashboard import live_metrics

    _mkt = st.session_state.get("market_risk_result")
    render_telemetry_banner(
        docs_indexed=live_metrics.indexed_document_count(),
        confidence=_mkt.confidence_level if _mkt else None,
        horizon_days=_mkt.time_horizon_days if _mkt else None,
        active_view=selected_view,
    )

    # Routing based on selected view
    if selected_view == "1. Executive Overview":
        render_executive_overview()
    elif selected_view == "2. Document Evidence":
        render_document_evidence()
    elif selected_view == "3. Financial Metrics":
        render_financial_metrics()
    elif selected_view == "4. Credit Risk (LightGBM/SHAP)":
        render_credit_risk()
    elif selected_view == "5. Market Risk & VaR/CVaR":
        render_market_risk()
    elif selected_view == "6. Systemic Risk & Contagion":
        render_systemic_risk()
    elif selected_view == "7. Fraud / Transaction Network":
        render_transaction_network()
    elif selected_view == "8. Guardrail Status & Invariants":
        render_guardrail_status()
    elif selected_view == "9. Evidence & Sources Audit Trail":
        render_sources_evidence()
    elif selected_view == "10. RAG Quant Programming":
        render_rag_programming()
    elif selected_view == "11. Corporate Merger Intelligence":
        render_merger_intelligence()
    elif selected_view == "Panoramic View (All Tabs)":
        tabs = st.tabs([
            "Overview",
            "Doc Evidence",
            "Financial Metrics",
            "Credit Risk",
            "Market Risk",
            "Systemic Risk",
            "Transaction Network",
            "Guardrails",
            "Sources",
            "RAG Programming",
            "Merger Intelligence",
        ])

        with tabs[0]:
            render_executive_overview(key_prefix="pano_")
        with tabs[1]:
            render_document_evidence(key_prefix="pano_")
        with tabs[2]:
            render_financial_metrics(key_prefix="pano_")
        with tabs[3]:
            render_credit_risk(key_prefix="pano_")
        with tabs[4]:
            render_market_risk(key_prefix="pano_")
        with tabs[5]:
            render_systemic_risk(key_prefix="pano_")
        with tabs[6]:
            render_transaction_network(key_prefix="pano_")
        with tabs[7]:
            render_guardrail_status(key_prefix="pano_")
        with tabs[8]:
            render_sources_evidence(key_prefix="pano_")
        with tabs[9]:
            render_rag_programming(key_prefix="pano_")
        with tabs[10]:
            render_merger_intelligence(key_prefix="pano_")

    # Global bottom floating pill dock across all views
    _theme_mod.render_glass_dock(active_view=selected_view)

    # Fixed bottom horizontal scrolling market & news ticker bar
    import importlib
    import app.config as _cfg_pkg
    import app.config.settings as _settings_mod
    import app.services.market_ticker_service as _mts_mod
    import dashboard.components.market_ticker as _mt_mod

    if not hasattr(_settings_mod.get_settings(), "ticker_cache_ttl_seconds"):
        _settings_mod.get_settings.cache_clear()
        importlib.reload(_settings_mod)
        importlib.reload(_cfg_pkg)
        importlib.reload(_mts_mod)
        importlib.reload(_mt_mod)
    _mt_mod.render_market_ticker()


if __name__ == "__main__":
    main()
