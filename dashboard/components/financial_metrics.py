"""Financial Metrics & Accounting Invariant Component for FinPulse Dashboard."""

import plotly.graph_objects as go
import streamlit as st

from app.guardrails import validate_accounting_identity
from dashboard.theme import badge_calculated, render_guardrail_badge


def render_financial_metrics(key_prefix: str = ""):
    st.subheader("📊 Financial Metrics & Balance Sheet Integrity")
    st.markdown(
        "Audits fundamental accounting relationships without silently altering data. "
        "Verifies the invariant: $\\text{Assets} \\approx \\text{Liabilities} + \\text{Equity}$."
    )

    badge_calculated("Deterministic Accounting Equation")

    col1, col2, col3 = st.columns(3)
    with col1:
        assets_input = st.number_input(
            "Reported Total Assets ($M):",
            value=1250.0,
            step=50.0,
            key=f"{key_prefix}fin_metrics_assets",
        )
    with col2:
        liabilities_input = st.number_input(
            "Reported Total Liabilities ($M):",
            value=780.0,
            step=50.0,
            key=f"{key_prefix}fin_metrics_liab",
        )
    with col3:
        equity_input = st.number_input(
            "Reported Total Equity ($M):",
            value=470.0,
            step=50.0,
            key=f"{key_prefix}fin_metrics_equity",
        )

    # Evaluate live guardrail
    audit_res = validate_accounting_identity(
        assets=assets_input,
        liabilities=liabilities_input,
        equity=equity_input,
    )

    render_guardrail_badge(audit_res.action.value)

    if audit_res.issues:
        for issue in audit_res.issues:
            if issue.severity.value == "error":
                st.error(f"🛑 {issue.message}")
            else:
                st.warning(f"⚠️ {issue.message}")
    else:
        st.success("✅ Balance sheet equation strictly satisfied: Assets == Liabilities + Equity.")

    # Visual Balance Breakdown using Plotly
    right_side = liabilities_input + equity_input
    diff = abs(assets_input - right_side)

    fig = go.Figure(
        data=[
            go.Bar(
                name="Assets",
                x=["Balance Sheet Equation"],
                y=[assets_input],
                marker_color="#3b82f6",
                text=[f"${assets_input:,.1f}M"],
                textposition="auto",
            ),
            go.Bar(
                name="Liabilities",
                x=["Balance Sheet Equation"],
                y=[liabilities_input],
                marker_color="#f59e0b",
                text=[f"${liabilities_input:,.1f}M"],
                textposition="auto",
            ),
            go.Bar(
                name="Equity",
                x=["Balance Sheet Equation"],
                y=[equity_input],
                marker_color="#10b981",
                text=[f"${equity_input:,.1f}M"],
                textposition="auto",
            ),
        ]
    )

    fig.update_layout(
        barmode="group",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(255, 255, 255, 0.05)",
        font=dict(color="#f8fafc"),
        height=320,
        margin=dict(l=40, r=40, t=20, b=40),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
    )

    st.plotly_chart(fig, width="stretch", theme=None)
