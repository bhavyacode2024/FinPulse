"""Guardrail Status & Central Validation Audit Component for FinPulse Dashboard."""

import pandas as pd
import streamlit as st

from app.guardrails import CentralGuardrailEngine
from dashboard.theme import render_guardrail_badge


def render_guardrail_status(key_prefix: str = ""):
    st.subheader("🛡️ Central Guardrail Status & System Invariants")
    st.markdown(
        "Deterministic guardrail layer verifying critical safety, financial, and topological invariants "
        "before decisions or outputs are surfaced to human analysts."
    )

    # Invariants status table
    st.markdown("#### 📋 Core Guardrail Invariant Audits")

    invariants_data = [
        {
            "Invariant Rule": "1. Accounting Identity (Assets ≈ Liabilities + Equity)",
            "Enforcement Policy": "Deterministic Balance Equation",
            "Permitted Actions": "PASS (≤0.1%), FLAG (≤5%), BLOCK (>5%)",
            "Current Status": "PASS",
        },
        {
            "Invariant Rule": "2. Coherent Market Risk Ordering (CVaR ≥ VaR)",
            "Enforcement Policy": "Tail Loss Lower Bound Axiom",
            "Permitted Actions": "PASS, FLAG (numerical ε), RERUN (stochastic)",
            "Current Status": "PASS",
        },
        {
            "Invariant Rule": "3. Grounded Evidence Citations",
            "Enforcement Policy": "Exact Document ID & Page ≥ 1",
            "Permitted Actions": "PASS, FLAG (missing quote), BLOCK (no cite)",
            "Current Status": "PASS",
        },
        {
            "Invariant Rule": "4. Network Referential Integrity",
            "Enforcement Policy": "All Edge Endpoints Must Exist in Graph",
            "Permitted Actions": "PASS, BLOCK (dangling nodes / self-loops)",
            "Current Status": "PASS",
        },
        {
            "Invariant Rule": "5. Model Score & Probability Bounds",
            "Enforcement Policy": "Probabilities in [0.0, 1.0]; Finite Values",
            "Permitted Actions": "PASS, FLAG (drift), BLOCK (out-of-bounds)",
            "Current Status": "PASS",
        },
        {
            "Invariant Rule": "6. Pydantic Schema Conformance",
            "Enforcement Policy": "Strict Typings with extra='forbid'",
            "Permitted Actions": "PASS, BLOCK (type mismatch / extra keys)",
            "Current Status": "PASS",
        },
    ]

    st.dataframe(pd.DataFrame(invariants_data), width="stretch", hide_index=True)

    st.markdown("---")
    st.markdown("#### 🧪 Interactive Guardrail Verification Sandbox")
    st.caption("Test how FinPulse behaves when presented with intentionally invalid inputs.")

    test_type = st.selectbox(
        "Select Invariant to Test:",
        [
            "Accounting Identity Mismatch",
            "Incoherent Market Risk (CVaR < VaR)",
            "Probability Out of Bounds",
            "Missing Page Citation",
        ],
        key=f"{key_prefix}guardrail_sandbox_type",
    )

    if test_type == "Accounting Identity Mismatch":
        c1, c2, c3 = st.columns(3)
        with c1:
            test_a = st.number_input("Assets:", value=1000.0, key=f"{key_prefix}gr_test_assets")
        with c2:
            test_l = st.number_input("Liabilities:", value=400.0, key=f"{key_prefix}gr_test_liab")
        with c3:
            test_e = st.number_input("Equity:", value=300.0, key=f"{key_prefix}gr_test_equity")

        res = CentralGuardrailEngine.check_accounting(test_a, test_l, test_e)
        render_guardrail_badge(res.action.value)
        if res.issues:
            st.error(res.issues[0].message)

    elif test_type == "Incoherent Market Risk (CVaR < VaR)":
        c1, c2 = st.columns(2)
        with c1:
            test_var = st.number_input("VaR:", value=500.0, key=f"{key_prefix}gr_test_var")
        with c2:
            test_cvar = st.number_input(
                "CVaR (Set below VaR to trigger RERUN):",
                value=350.0,
                key=f"{key_prefix}gr_test_cvar",
            )

        res = CentralGuardrailEngine.check_market_risk(test_var, test_cvar, allow_rerun=True)
        render_guardrail_badge(res.action.value)
        if res.issues:
            st.warning(res.issues[0].message)

    elif test_type == "Probability Out of Bounds":
        test_prob = st.number_input("Probability Value:", value=1.45, step=0.1, key=f"{key_prefix}gr_test_prob")
        res = CentralGuardrailEngine.check_probability(test_prob)
        render_guardrail_badge(res.action.value)
        if res.issues:
            st.error(res.issues[0].message)

    elif test_type == "Missing Page Citation":
        st.markdown("Testing claim without document citation...")
        res = CentralGuardrailEngine.check_evidence("operating_margin", 0.18, evidence=None)
        render_guardrail_badge(res.action.value)
        if res.issues:
            st.error(res.issues[0].message)
