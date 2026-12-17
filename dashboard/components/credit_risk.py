"""Credit Risk Evaluation & TreeSHAP Explainability Component for FinPulse Dashboard."""

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from app.schemas.base import DataProvenance
from app.schemas.credit_risk import CreditFeatures
from app.services import credit_risk_service
from dashboard.theme import badge_calculated, badge_model_prediction, badge_synthetic_data


def render_credit_risk(key_prefix: str = ""):
    st.subheader("💳 Credit Risk Engine & SHAP Explainability")
    st.markdown(
        "LightGBM gradient-boosted decision trees evaluate counterparty default probability "
        "paired with exact TreeSHAP local attributions to expose key drivers and mitigators."
    )

    badge_model_prediction("LightGBM Probability of Default (PD) & Rating Grade")
    badge_synthetic_data("Trained on synthetic benchmark loan data")

    with st.expander("📖 Plain-English Guide: How Credit Risk & TreeSHAP Work", expanded=False):
        st.markdown(
            "- **Probability of Default (PD):** The estimated likelihood (0% to 100%) that a borrower fails to repay debt over the assessment horizon.\n"
            "- **Credit Rating Tier (`AAA` to `D`):** Institutional grade mapped from PD (`AAA`/`AA`/`A`/`BBB` are investment-grade; `BB` and below are high-yield/distressed).\n"
            "- **TreeSHAP Attributions:** Game-theoretic decomposition showing exactly how much each financial ratio or transaction velocity signal pushed this borrower's risk up (red) or down (green).\n"
            "- **Out-of-Sample Validation (ROC-AUC & F1):** Measures how accurately the classifier separates defaulting from non-defaulting borrowers on held-out test data."
        )

    # Feature input controls
    with st.expander("⚙️ Counterparty Financial & Alternative Features", expanded=True):
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            debt_to_equity = st.slider("Debt-to-Equity Ratio:", 0.1, 5.0, 1.4, 0.1, key=f"{key_prefix}cr_debt_equity")
            current_ratio = st.slider("Current Ratio:", 0.5, 4.0, 1.8, 0.1, key=f"{key_prefix}cr_current_ratio")
        with col2:
            interest_coverage = st.slider("Interest Coverage (EBIT/Int):", 0.5, 10.0, 4.5, 0.5, key=f"{key_prefix}cr_interest_cov")
            operating_margin = st.slider("Operating Margin:", -0.20, 0.50, 0.18, 0.02, key=f"{key_prefix}cr_op_margin")
        with col3:
            total_assets_m = st.number_input("Total Assets ($M):", value=120.0, step=10.0, key=f"{key_prefix}cr_total_assets")
            tx_velocity_30m = st.slider("Rolling Tx Velocity (30m):", 0.0, 10.0, 2.5, 0.5, key=f"{key_prefix}cr_tx_velocity")
        with col4:
            utility_punctuality = st.slider("Utility Bill Punctuality:", 0.0, 1.0, 0.95, 0.05, key=f"{key_prefix}cr_util_punct")
            credit_inquiries = st.slider("Credit Inquiries (Last 6M):", 0, 10, 1, key=f"{key_prefix}cr_credit_inq")

    features = CreditFeatures(
        debt_to_equity=debt_to_equity,
        current_ratio=current_ratio,
        interest_coverage=interest_coverage,
        operating_margin=operating_margin,
        total_assets_m=total_assets_m,
        tx_velocity_30m=tx_velocity_30m,
        utility_bill_punctuality=utility_punctuality,
        credit_inquiries_last_6m=credit_inquiries,
    )

    # Run inference
    with st.spinner("Calculating LightGBM inference and TreeSHAP attributions..."):
        eval_result = credit_risk_service.evaluate_credit_risk(
            features, provenance=DataProvenance.PROTOTYPE
        )
    from dashboard.live_metrics import record_result

    record_result("credit_eval_result", eval_result)

    # Display Metrics Card
    st.markdown("#### 🎯 Model Prediction Assessment")
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        st.metric("Credit Rating Grade", eval_result.rating_tier)
    with c2:
        st.metric("Probability of Default (PD)", f"{eval_result.default_probability:.2%}")
    with c3:
        st.metric("Internal Credit Score", f"{eval_result.credit_score} / 850")
    with c4:
        st.metric("Risk Category", eval_result.risk_category)

    # Plotly SHAP Waterfall / Feature Contributions
    st.markdown("#### 🔍 TreeSHAP Feature Attributions (Local Explainability)")
    st.markdown(
        "Positive values (Red) push default risk higher; negative values (Green) mitigate risk."
    )

    attribs = eval_result.shap_attributions
    feat_names = [a.feature_name for a in attribs]
    shap_vals = [a.shap_value for a in attribs]
    colors = ["#ef4444" if val > 0 else "#10b981" for val in shap_vals]

    fig = go.Figure(
        go.Bar(
            x=shap_vals,
            y=feat_names,
            orientation="h",
            marker=dict(color=colors),
            text=[f"{val:+.3f}" for val in shap_vals],
            textposition="auto",
        )
    )

    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(255, 255, 255, 0.05)",
        font=dict(color="#f8fafc"),
        xaxis=dict(title="SHAP Impact on Default Log-Odds", zeroline=True, zerolinecolor="#9ca3af"),
        yaxis=dict(autorange="reversed"),
        height=380,
        margin=dict(l=40, r=40, t=20, b=40),
    )

    st.plotly_chart(fig, width="stretch", theme=None)

    # Step 3: Out-of-Sample Model Validation & Benchmark Diagnostics
    st.markdown("---")
    st.markdown("#### 📊 Model Validation & Out-of-Sample Benchmark Diagnostics")
    badge_calculated("Evaluated on held-out test split (20% stratified holdout)")
    metrics = credit_risk_service.get_model_evaluation_metrics()

    m1, m2, m3, m4, m5 = st.columns(5)
    with m1:
        st.metric("ROC-AUC Score", f"{metrics.roc_auc:.3f}")
    with m2:
        st.metric("F1 Score", f"{metrics.f1_score:.3f}")
    with m3:
        st.metric("Precision", f"{metrics.precision:.2%}")
    with m4:
        st.metric("Recall (Sensitivity)", f"{metrics.recall:.2%}")
    with m5:
        st.metric("Overall Accuracy", f"{metrics.accuracy:.2%}", f"n = {metrics.num_samples} holdout")

    cm = metrics.confusion_matrix
    cm_col, imp_col = st.columns(2)
    with cm_col:
        st.markdown("##### Holdout Confusion Matrix")
        cm_df = pd.DataFrame(
            [
                {
                    "Actual Class": "Non-Default (0)",
                    "Predicted Non-Default (0)": f"{cm.true_negative} (TN)",
                    "Predicted Default (1)": f"{cm.false_positive} (FP)",
                },
                {
                    "Actual Class": "Default (1)",
                    "Predicted Non-Default (0)": f"{cm.false_negative} (FN)",
                    "Predicted Default (1)": f"{cm.true_positive} (TP)",
                },
            ]
        )
        st.dataframe(cm_df, width="stretch", hide_index=True)
    with imp_col:
        st.markdown("##### Global Feature Gain Importance")
        if eval_result.global_feature_importance:
            imp_df = pd.DataFrame(
                [
                    {"Feature": k, "Normalized Gain": round(v, 4)}
                    for k, v in sorted(
                        eval_result.global_feature_importance.items(),
                        key=lambda item: item[1],
                        reverse=True,
                    )
                ]
            )
            st.dataframe(imp_df, width="stretch", hide_index=True)
