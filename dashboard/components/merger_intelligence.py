"""Corporate Merger Intelligence Widget, LangGraph Orchestration & 14-Section Report View (Phases 2–7).

Allows users to configure Company A and Company B, upload company-specific regulatory filings,
select the transaction structure and analysis period, configure purchase-accounting & synergy
assumptions, execute the 14-node LangGraph comparative due-diligence workflow, and inspect or
download the consolidated 14-section report.
"""

from __future__ import annotations

from pathlib import Path
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from app.document.extractor import DocumentProcessingError
from app.orchestration.merger_workflow import (
    MergerWorkflowResponse,
    run_merger_intelligence_workflow,
)
from app.risk.merger.pro_forma import MergerPurchaseAssumptions
from app.schemas.base import DataProvenance
from app.schemas.merger import MergerAnalysisContext, TransactionType
from app.services import merger_context_service
from dashboard.theme import (
    badge_calculated,
    badge_model_prediction,
    badge_retrieved_evidence,
    badge_synthetic_data,
    render_guardrail_badge,
)


ANALYSIS_PERIOD_OPTIONS = [
    "FY2024 (Latest Annual / LTM)",
    "FY2023 – FY2024 (2-Year Comparative)",
    "FY2022 – FY2024 (3-Year Historical Trend)",
    "Q1–Q4 2025 (Trailing Quarters)",
]


def _render_company_entity_card(ctx: MergerAnalysisContext, role: str, key_prefix: str = "") -> None:
    entity = ctx.company_a if role == "company_a" else ctx.company_b
    role_title = "Company A (Acquirer / Entity A)" if role == "company_a" else "Company B (Target / Entity B)"
    chunks = merger_context_service.get_company_chunks(ctx, role)  # type: ignore[arg-type]
    items = merger_context_service.extract_company_financials(ctx, role)  # type: ignore[arg-type]

    with st.container(border=True):
        st.markdown(f"##### 🏢 {role_title}: **{entity.company_name}**")
        st.caption(
            f"**Company ID:** `{entity.company_id}` &bull; "
            f"**Ticker:** `{entity.ticker_symbol or 'Unlisted / N/A'}` &bull; "
            f"**Provenance:** `{entity.provenance.value.upper()}`"
        )
        m1, m2, m3 = st.columns(3)
        with m1:
            st.metric("Associated PDFs", len(entity.document_ids))
        with m2:
            st.metric("Isolated Chunks", len(chunks))
        with m3:
            st.metric("Extracted Line Items", len(items))

        if entity.source_filenames:
            st.markdown("**📄 Associated Documents:** " + ", ".join(f"`{f}`" for f in entity.source_filenames))
        else:
            st.info("No PDF filings uploaded for this company yet.")
            sample_pdf = Path("data/synthetic/sample_filing.pdf")
            if sample_pdf.exists():
                if st.button(
                    f"📥 Attach Prototype 10-K to {entity.company_name}",
                    key=f"{key_prefix}mna_attach_proto_{role}_{ctx.analysis_id}",
                ):
                    merger_context_service.attach_company_document(
                        ctx.analysis_id,
                        role,  # type: ignore[arg-type]
                        sample_pdf.read_bytes(),
                        f"{entity.company_id}_prototype_10k.pdf",
                        DataProvenance.PROTOTYPE,
                    )
                    st.rerun()

        if entity.source_associations:
            st.caption("**🔗 Source Associations:** " + " | ".join(entity.source_associations))

        if items:
            rows = [
                {
                    "Metric": k,
                    "Value": it.value,
                    "Unit": it.unit,
                    "Source": f"{it.source_filename} p.{it.page_number}",
                }
                for k, it in items.items()
            ]
            st.dataframe(pd.DataFrame(rows), width="stretch", hide_index=True)


def _render_due_diligence_results(res: MergerWorkflowResponse, key_prefix: str = "") -> None:
    st.markdown("---")
    st.markdown("### 📊 Consolidated Corporate Merger Due-Diligence Report (14 Sections)")
    render_guardrail_badge(res.guardrail_action)
    badge_calculated(f"Analysis ID: {res.analysis_id} | Period: {res.analysis_period} | Structure: {res.transaction_type}")

    rep = res.report
    pf = res.pro_forma

    # Section 1: Executive Summary
    st.markdown("#### 1. Executive Summary")
    st.info(rep.executive_summary)

    # Top KPI strip comparing Company A, Company B, and Combined Pro-Forma
    k1, k2, k3, k4 = st.columns(4)
    with k1:
        st.metric(
            f"{res.company_a_name} Rating / PD",
            res.company_a_credit.rating_tier,
            f"PD: {res.company_a_credit.default_probability:.2%}",
            delta_color="inverse",
        )
    with k2:
        st.metric(
            f"{res.company_b_name} Rating / PD",
            res.company_b_credit.rating_tier,
            f"PD: {res.company_b_credit.default_probability:.2%}",
            delta_color="inverse",
        )
    with k3:
        st.metric(
            "Pro-Forma Combined Rating / PD",
            res.combined_credit.rating_tier,
            f"PD: {res.combined_credit.default_probability:.2%}",
            delta_color="inverse",
        )
    with k4:
        st.metric(
            "Goodwill Created (IFRS 3 / ASC 805)",
            f"${pf.goodwill_created_m:,.2f}M",
            f"Purchase Price: ${pf.purchase_consideration_m:,.1f}M",
        )

    # Section 2 & 3: Individual Company Analysis & Side-by-Side Financial Comparison
    st.markdown("#### 2 & 3. Individual Company Profiles & Side-by-Side Financial Comparison")
    badge_retrieved_evidence("Every metric displays its exact provenance (ACTUAL_FILING vs ASSUMED_BENCHMARK)")
    st.dataframe(pd.DataFrame(rep.financial_comparison), width="stretch", hide_index=True)

    # Visual Comparison Chart: Standalone vs Naive Sum vs Purchase-Accounting Pro-Forma
    fig_bs = go.Figure(
        data=[
            go.Bar(
                name="Total Assets ($M)",
                x=[res.company_a_name, res.company_b_name, "Naive Sum (Reference)", "Pro-Forma Combined (Purchase Acct)"],
                y=[pf.company_a_assets_m, pf.company_b_assets_m, pf.naive_combined_assets_m, pf.pro_forma_assets_m],
                marker_color="#38bdf8",
            ),
            go.Bar(
                name="Total Liabilities ($M)",
                x=[res.company_a_name, res.company_b_name, "Naive Sum (Reference)", "Pro-Forma Combined (Purchase Acct)"],
                y=[pf.company_a_liabilities_m, pf.company_b_liabilities_m, pf.naive_combined_liabilities_m, pf.pro_forma_liabilities_m],
                marker_color="#f59e0b",
            ),
            go.Bar(
                name="Shareholders' Equity ($M)",
                x=[res.company_a_name, res.company_b_name, "Naive Sum (Reference)", "Pro-Forma Combined (Purchase Acct)"],
                y=[pf.company_a_equity_m, pf.company_b_equity_m, pf.naive_combined_equity_m, pf.pro_forma_equity_m],
                marker_color="#10b981",
            ),
        ]
    )
    fig_bs.update_layout(
        barmode="group",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(255, 255, 255, 0.05)",
        font=dict(color="#f8fafc"),
        height=340,
        margin=dict(l=40, r=40, t=20, b=40),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
    )
    st.plotly_chart(fig_bs, width="stretch", theme=None)

    # Sections 4, 5, 6, 7 in structured expanders
    col_left, col_right = st.columns(2)
    with col_left:
        with st.expander("📄 4. Document Findings & Isolated Evidence", expanded=True):
            dfind = rep.document_findings
            st.markdown(
                f"- **{res.company_a_name}:** `{dfind['company_a_stats']['num_chunks']}` chunks "
                f"(`{dfind['company_a_stats']['num_table_chunks']}` tables)\n"
                f"- **{res.company_b_name}:** `{dfind['company_b_stats']['num_chunks']}` chunks "
                f"(`{dfind['company_b_stats']['num_table_chunks']}` tables)"
            )
            for label, ev_key in ((res.company_a_name, "company_a_evidence"), (res.company_b_name, "company_b_evidence")):
                results = ((dfind.get(ev_key) or {}).get("retrieval") or {}).get("results") or []
                if results:
                    st.caption(f"Top retrieved passage for **{label}**:")
                    top_r = results[0]
                    st.markdown(f"> *\"{top_r['text'][:180]}...\"* (`{top_r['source_filename']}` p.{top_r['page_number']})")

        with st.expander("📰 5. Market & News Intelligence (FinBERT)", expanded=True):
            mnews = rep.market_and_news_intelligence
            sa = mnews["company_a_sentiment"]
            sb = mnews["company_b_sentiment"]
            st.markdown(
                f"- **{res.company_a_name} FinBERT Sentiment:** `{sa['label'].upper()}` "
                f"(passages analyzed: {sa['passages_analyzed']})\n"
                f"- **{res.company_b_name} FinBERT Sentiment:** `{sb['label'].upper()}` "
                f"(passages analyzed: {sb['passages_analyzed']})"
            )
            for q_label, q_key in ((res.company_a_name, "company_a_quote"), (res.company_b_name, "company_b_quote")):
                q_obj = mnews.get(q_key)
                if q_obj:
                    st.markdown(
                        f"- **{q_label} Market Quote (`{q_obj['symbol']}`):** {q_obj['currency']} {q_obj['price']:,.2f} "
                        f"({q_obj['change_pct']:+.2f}%) — *{q_obj['source']} ({'DELAYED' if q_obj['is_delayed'] else 'LIVE'}, {q_obj['as_of']})*"
                    )

    with col_right:
        with st.expander("💳 6. Credit Risk (LightGBM + TreeSHAP)", expanded=True):
            badge_model_prediction("LightGBM PD + TreeSHAP Top Drivers")
            st.markdown(
                f"- **{res.company_a_name}:** Grade **{res.company_a_credit.rating_tier}** (Score {res.company_a_credit.credit_score}, PD {res.company_a_credit.default_probability:.2%}) "
                f"| Drivers: `{', '.join(res.company_a_credit.top_risk_drivers) or 'None'}`\n"
                f"- **{res.company_b_name}:** Grade **{res.company_b_credit.rating_tier}** (Score {res.company_b_credit.credit_score}, PD {res.company_b_credit.default_probability:.2%}) "
                f"| Drivers: `{', '.join(res.company_b_credit.top_risk_drivers) or 'None'}`\n"
                f"- **Combined Pro-Forma:** Grade **{res.combined_credit.rating_tier}** (Score {res.combined_credit.credit_score}, PD {res.combined_credit.default_probability:.2%})"
            )

        with st.expander("🕵️ 7. Fraud & Anomaly Findings (GraphSAGE & Cycles)", expanded=True):
            fa = rep.fraud_and_anomaly_findings
            st.markdown(
                f"- **Flagged Suspicious Subgraphs:** `{fa['flagged_subgraphs']}`\n"
                f"- **Circular Transaction Loops:** `{fa['circular_patterns']}`\n"
                f"- **Compliance Summary:** {fa['compliance_summary']}"
            )

    # Section 8 & 9: Combined Financial Position (Purchase Accounting) & Synergy Simulation
    st.markdown("#### 8 & 9. Hypothetical Combined Financial Position & Merger Synergy Simulation")
    badge_synthetic_data("Purchase Accounting & Synergies are modeled as explicit, separate assumptions")
    pa_df = pd.DataFrame(
        [
            {
                "Line Item ($M)": "Total Assets",
                res.company_a_name: pf.company_a_assets_m,
                res.company_b_name: pf.company_b_assets_m,
                "Naive Sum (Unadjusted)": pf.naive_combined_assets_m,
                "Purchase Accounting Adjustments": round(pf.pro_forma_assets_m - pf.naive_combined_assets_m, 2),
                "Pro-Forma Combined": pf.pro_forma_assets_m,
            },
            {
                "Line Item ($M)": "Total Liabilities",
                res.company_a_name: pf.company_a_liabilities_m,
                res.company_b_name: pf.company_b_liabilities_m,
                "Naive Sum (Unadjusted)": pf.naive_combined_liabilities_m,
                "Purchase Accounting Adjustments": round(pf.pro_forma_liabilities_m - pf.naive_combined_liabilities_m, 2),
                "Pro-Forma Combined": pf.pro_forma_liabilities_m,
            },
            {
                "Line Item ($M)": "Shareholders' Equity",
                res.company_a_name: pf.company_a_equity_m,
                res.company_b_name: pf.company_b_equity_m,
                "Naive Sum (Unadjusted)": pf.naive_combined_equity_m,
                "Purchase Accounting Adjustments": round(pf.pro_forma_equity_m - pf.naive_combined_equity_m, 2),
                "Pro-Forma Combined": pf.pro_forma_equity_m,
            },
        ]
    )
    st.dataframe(pa_df, width="stretch", hide_index=True)
    st.caption(
        f"**Purchase Accounting Breakdown:** Purchase Price = `${pf.purchase_consideration_m:,.2f}M` "
        f"(Cash Used `${pf.cash_used_m:,.2f}M`, New Debt `${pf.new_acquisition_debt_m:,.2f}M`, "
        f"New Stock Issued `${pf.new_equity_issued_m:,.2f}M`) | Identifiable Net Asset Step-Up = `${pf.identifiable_asset_step_up_m:,.2f}M` | "
        f"Goodwill Created = `${pf.goodwill_created_m:,.2f}M` | Target Historical Equity Eliminated = `-${pf.target_equity_eliminated_m:,.2f}M` | "
        f"Integration Cost = `-${pf.integration_cost_m:,.2f}M`."
    )
    st.caption(
        f"**Separately Modeled Synergy Scenario:** Standalone Combined Revenue `${pf.standalone_combined_revenue_m:,.2f}M` "
        f"→ Synergy-Adjusted `${pf.synergy_adjusted_revenue_m:,.2f}M` | Standalone Combined EBIT `${pf.standalone_combined_ebit_m:,.2f}M` "
        f"→ Synergy-Adjusted `${pf.synergy_adjusted_ebit_m:,.2f}M` (Net Year-1 Synergy Impact after integration costs: `${pf.net_year1_synergy_impact_m:+,.2f}M`)."
    )

    # Section 10, 11, 12: Systemic Risk, Stress Testing, and Risk Matrix
    st.markdown("#### 10, 11 & 12. Systemic Risk, Monte Carlo Stress Testing & Consolidated Risk Matrix")
    st.dataframe(pd.DataFrame(rep.risk_matrix), width="stretch", hide_index=True)

    # Section 13 & 14: Final Assessment, Limitations & Sources
    st.markdown("#### 13. Final Assessment & Data Limitations")
    st.success(rep.final_assessment)
    all_lims = res.company_a_profile.limitations + res.company_b_profile.limitations
    if all_lims:
        with st.expander(f"⚠️ View Recorded Data & Disclosure Limitations ({len(all_lims)})", expanded=False):
            for lim in all_lims:
                st.markdown(f"- {lim}")

    with st.expander("📚 14. Sources, Citations & Reporting-Period References", expanded=False):
        if rep.sources_and_references:
            st.dataframe(pd.DataFrame(rep.sources_and_references), width="stretch", hide_index=True)

    with st.expander("🖥️ LangGraph 14-Step Execution Audit Log", expanded=False):
        st.code("\n".join(res.execution_log), language="text")

    st.download_button(
        label="📥 Download Consolidated 14-Section Due-Diligence Report (.md)",
        data=rep.markdown_report,
        file_name=f"{res.analysis_id}_due_diligence_report.md",
        mime="text/markdown",
        width="stretch",
        key=f"{key_prefix}mna_download_md_{res.analysis_id}",
    )


def render_merger_intelligence(key_prefix: str = "") -> None:
    st.subheader("🤝 Corporate Merger Intelligence & Due-Diligence Workbench")
    st.markdown(
        "Configure two corporations, upload company-specific regulatory filings, select the transaction "
        "structure and reporting period, and execute the **14-step LangGraph Comparative Due-Diligence Workflow**."
    )
    badge_retrieved_evidence("Strict company-level separation of documents, chunks, and retrieval filters")

    with st.expander("⚙️ Configure Corporate Merger / Due-Diligence Parameters", expanded=True):
        col_a, col_b = st.columns(2)

        with col_a:
            st.markdown("#### 🏛️ Company A (Acquirer / Partner A)")
            comp_a_name = st.text_input(
                "1. Company A Name:",
                value="Reliance Industries Ltd",
                placeholder="Enter Company A legal or group name",
                key=f"{key_prefix}mna_comp_a_name",
            )
            comp_a_ticker = st.text_input(
                "Company A Ticker Symbol (optional):",
                value="RELIANCE.NS",
                placeholder="e.g., AAPL, MSFT, RELIANCE.NS",
                key=f"{key_prefix}mna_comp_a_ticker",
            )
            comp_a_files = st.file_uploader(
                "3. Company A Document Upload (10-K / Annual Report PDF):",
                type=["pdf"],
                accept_multiple_files=True,
                help="Uploaded PDFs are bound exclusively to Company A's retrieval scope.",
                key=f"{key_prefix}mna_comp_a_files",
            )

        with col_b:
            st.markdown("#### 🎯 Company B (Target / Partner B)")
            comp_b_name = st.text_input(
                "2. Company B Name:",
                value="Tata Consultancy Services Ltd",
                placeholder="Enter Company B legal or group name",
                key=f"{key_prefix}mna_comp_b_name",
            )
            comp_b_ticker = st.text_input(
                "Company B Ticker Symbol (optional):",
                value="TCS.NS",
                placeholder="e.g., NVDA, JPM, TCS.NS",
                key=f"{key_prefix}mna_comp_b_ticker",
            )
            comp_b_files = st.file_uploader(
                "4. Company B Document Upload (10-K / Annual Report PDF):",
                type=["pdf"],
                accept_multiple_files=True,
                help="Uploaded PDFs are bound exclusively to Company B's retrieval scope.",
                key=f"{key_prefix}mna_comp_b_files",
            )

        st.markdown("---")
        c_tx, c_per, c_prov = st.columns([1.2, 1.2, 0.8])
        with c_tx:
            tx_type_str = st.selectbox(
                "5. Transaction Type Selection:",
                options=[t.value for t in TransactionType],
                index=0,
                key=f"{key_prefix}mna_tx_type",
            )
        with c_per:
            period_str = st.selectbox(
                "6. Analysis Period Selection:",
                options=ANALYSIS_PERIOD_OPTIONS,
                index=0,
                key=f"{key_prefix}mna_period",
            )
        with c_prov:
            prov_str = st.selectbox(
                "Data Provenance:",
                options=[p.value for p in DataProvenance],
                index=0,
                key=f"{key_prefix}mna_provenance",
            )

        with st.expander("🧮 Purchase Accounting & Synergy Assumptions (Modeled Separately)", expanded=False):
            a1, a2, a3, a4 = st.columns(4)
            with a1:
                acq_prem = st.number_input("Acquisition Premium (%):", 0.0, 200.0, 20.0, 5.0, key=f"{key_prefix}mna_prem")
                step_up = st.number_input("Net Asset Step-Up (%):", 0.0, 50.0, 5.0, 1.0, key=f"{key_prefix}mna_step")
            with a2:
                cash_pct = st.number_input("Cash Funding (%):", 0.0, 100.0, 30.0, 10.0, key=f"{key_prefix}mna_cash")
                debt_pct = st.number_input("New Debt Funding (%):", 0.0, 100.0, 40.0, 10.0, key=f"{key_prefix}mna_debt")
            with a3:
                stock_pct = st.number_input("Stock Consideration (%):", 0.0, 100.0, 30.0, 10.0, key=f"{key_prefix}mna_stock")
                integ_cost = st.number_input("Integration Cost ($M):", 0.0, 1000.0, 15.0, 5.0, key=f"{key_prefix}mna_integ")
            with a4:
                cost_syn = st.number_input("Annual Cost Synergy ($M):", 0.0, 1000.0, 20.0, 5.0, key=f"{key_prefix}mna_csyn")
                rev_syn = st.number_input("Annual Revenue Synergy ($M):", 0.0, 1000.0, 10.0, 5.0, key=f"{key_prefix}mna_rsyn")

        assumptions = MergerPurchaseAssumptions(
            acquisition_premium_pct=acq_prem,
            cash_funding_pct=cash_pct,
            debt_funding_pct=debt_pct,
            stock_funding_pct=stock_pct,
            identifiable_asset_step_up_pct=step_up,
            integration_cost_m=integ_cost,
            annual_cost_synergy_m=cost_syn,
            annual_revenue_synergy_m=rev_syn,
        )

        initiate_clicked = st.button(
            "🚀 7. Initiate Analysis",
            width="stretch",
            key=f"{key_prefix}mna_initiate_btn",
        )

    state_key = f"{key_prefix}active_merger_analysis_id"
    result_state_key = f"{key_prefix}active_merger_workflow_result"

    if initiate_clicked:
        if not comp_a_name.strip() or not comp_b_name.strip():
            st.error("Please provide valid names for both Company A and Company B.")
        elif comp_a_name.strip().lower() == comp_b_name.strip().lower():
            st.error("Company A and Company B must be two distinct corporations.")
        else:
            with st.spinner("Initializing isolated Merger Analysis Context and executing 14-step LangGraph Due-Diligence workflow..."):
                ctx = merger_context_service.create_analysis_context(
                    company_a_name=comp_a_name,
                    company_b_name=comp_b_name,
                    transaction_type=TransactionType(tx_type_str),
                    analysis_period=period_str,
                    company_a_ticker=comp_a_ticker,
                    company_b_ticker=comp_b_ticker,
                    provenance=DataProvenance(prov_str),
                )
                for f_a in comp_a_files or []:
                    try:
                        ctx = merger_context_service.attach_company_document(
                            ctx.analysis_id,
                            "company_a",
                            f_a.getvalue(),
                            f_a.name,
                            DataProvenance(prov_str),
                        )
                    except DocumentProcessingError as exc:
                        st.error(f"Company A PDF error ({f_a.name}): {exc}")

                for f_b in comp_b_files or []:
                    try:
                        ctx = merger_context_service.attach_company_document(
                            ctx.analysis_id,
                            "company_b",
                            f_b.getvalue(),
                            f_b.name,
                            DataProvenance(prov_str),
                        )
                    except DocumentProcessingError as exc:
                        st.error(f"Company B PDF error ({f_b.name}): {exc}")

                st.session_state[state_key] = ctx.analysis_id
                wf_res = run_merger_intelligence_workflow(ctx.analysis_id, assumptions=assumptions)
                st.session_state[result_state_key] = wf_res
                st.success(
                    f"✅ Completed 14-step Corporate Merger Due-Diligence (`{ctx.analysis_id}`) for "
                    f"**{ctx.company_a_name}** + **{ctx.company_b_name}** ({ctx.transaction_type.value})."
                )

    recent_contexts = merger_context_service.list_analysis_contexts(limit=15)
    active_ctx: MergerAnalysisContext | None = None

    if recent_contexts:
        ctx_map = {c.analysis_id: c for c in recent_contexts}
        default_id = st.session_state.get(state_key)
        options = list(ctx_map.keys())
        idx = options.index(default_id) if default_id in options else 0
        selected_id = st.selectbox(
            "🗂️ Active / Saved Merger Analysis Contexts:",
            options=options,
            index=idx,
            format_func=lambda aid: (
                f"{aid} — {ctx_map[aid].company_a_name} × {ctx_map[aid].company_b_name} "
                f"[{ctx_map[aid].transaction_type.value} | {ctx_map[aid].execution_status.value.upper()}]"
            ),
            key=f"{key_prefix}mna_saved_context_select",
        )
        active_ctx = ctx_map[selected_id]

    if active_ctx is not None:
        st.markdown("---")
        st.markdown("#### 🗂️ Company-Specific Analysis Context & Isolation Audit")
        isolation_val = merger_context_service.validate_context_isolation(active_ctx)
        render_guardrail_badge(isolation_val.action.value)
        badge_calculated(f"Analysis ID: {active_ctx.analysis_id} | Status: {active_ctx.execution_status.value.upper()}")

        for issue in isolation_val.issues:
            st.warning(f"⚠️ [{issue.rule}] {issue.message}")

        k1, k2, k3, k4 = st.columns(4)
        with k1:
            st.metric("Analysis ID", active_ctx.analysis_id)
        with k2:
            st.metric("Transaction Structure", active_ctx.transaction_type.value)
        with k3:
            st.metric("Analysis Period", active_ctx.analysis_period.split(" (")[0])
        with k4:
            st.metric("Execution Status", active_ctx.execution_status.value.upper())

        ca_col, cb_col = st.columns(2)
        with ca_col:
            _render_company_entity_card(active_ctx, "company_a", key_prefix=key_prefix)
        with cb_col:
            _render_company_entity_card(active_ctx, "company_b", key_prefix=key_prefix)

        if st.button(
            f"⚡ Re-Run 14-Step Due-Diligence Workflow on `{active_ctx.analysis_id}`",
            width="stretch",
            key=f"{key_prefix}mna_rerun_wf_btn_{active_ctx.analysis_id}",
        ):
            with st.spinner("Executing 14-node LangGraph Corporate Merger Due-Diligence workflow..."):
                st.session_state[result_state_key] = run_merger_intelligence_workflow(
                    active_ctx.analysis_id, assumptions=assumptions
                )
                st.rerun()

        wf_result: MergerWorkflowResponse | None = st.session_state.get(result_state_key)
        if wf_result and wf_result.analysis_id == active_ctx.analysis_id:
            _render_due_diligence_results(wf_result, key_prefix=key_prefix)
