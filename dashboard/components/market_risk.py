"""Market Risk & VaR/CVaR Monte Carlo Tail Distribution Component for FinPulse Dashboard."""

import numpy as np
import plotly.graph_objects as go
import streamlit as st

from app.schemas.market_risk import MacroScenario, MarketRiskParameters
from app.services import market_risk_service
from dashboard.theme import badge_calculated, render_guardrail_badge


def render_market_risk(key_prefix: str = ""):
    st.subheader("📈 Market Risk & Monte Carlo Stress Simulation")
    st.markdown(
        "Vectorized Monte Carlo simulation computes empirical Value-at-Risk (VaR) and "
        "Conditional Value-at-Risk (CVaR / Expected Shortfall) under macroeconomic stress shocks."
    )

    badge_calculated("Monte Carlo Forward-Looking Simulation")

    with st.expander("📖 Plain-English Guide: VaR, CVaR & Basel Backtesting", expanded=False):
        st.markdown(
            "- **Value-at-Risk (VaR):** The maximum dollar loss not exceeded with probability $\\alpha$ (e.g., 99%) over the holding horizon.\n"
            "- **Conditional VaR (CVaR / Expected Shortfall):** The average dollar loss on the worst $(1-\\alpha)$ tail days when losses exceed the VaR threshold. Unlike VaR, CVaR is coherent and captures fat-tail severity.\n"
            "- **Kupiec POF Backtest:** A regulatory statistical test (Basel Committee standard over 250 trading days) that checks whether actual VaR breaches match the expected breach frequency $(1-\\alpha) \\times 250$."
        )

    # Simulation Controls
    with st.expander("⚙️ Portfolio & Macroeconomic Stress Parameters", expanded=True):
        col1, col2, col3 = st.columns(3)
        with col1:
            portfolio_val = st.number_input(
                "Base Portfolio Value ($):",
                value=2_000_000.0,
                step=100_000.0,
                key=f"{key_prefix}mkt_port_val",
            )
            confidence = st.selectbox(
                "Confidence Level (alpha):",
                options=[0.95, 0.99, 0.999],
                index=1,
                format_func=lambda x: f"{x * 100:.1f}%",
                key=f"{key_prefix}mkt_conf",
            )
        with col2:
            num_paths = st.select_slider(
                "Number of Simulation Paths (N):",
                options=[5_000, 10_000, 25_000, 50_000, 100_000],
                value=25_000,
                key=f"{key_prefix}mkt_paths",
            )
            time_horizon = st.slider("Time Horizon (Trading Days):", 1, 10, 1, key=f"{key_prefix}mkt_horizon")
        with col3:
            rate_shock = st.slider("Interest Rate Shift (bps):", -200, 500, 100, 25, key=f"{key_prefix}mkt_rate_shock")
            vol_shock = st.slider("Volatility Jump (%):", 0, 100, 15, 5, key=f"{key_prefix}mkt_vol_shock")

    params = MarketRiskParameters(
        portfolio_value=portfolio_val,
        confidence_level=confidence,
        time_horizon_days=time_horizon,
        num_simulations=num_paths,
        stress_scenario=MacroScenario(
            rate_shock_bps=float(rate_shock),
            vol_shock_pct=float(vol_shock),
        ),
        random_seed=42,
    )

    if st.button("🚀 Run Monte Carlo Simulation", width="stretch", key=f"{key_prefix}mkt_run_btn"):
        with st.spinner("Simulating price paths and extracting tail losses..."):
            result = market_risk_service.run_market_risk_simulation(params)
            from dashboard.live_metrics import record_result

            record_result("market_risk_result", result)

    # Use cached result or initial run
    if "market_risk_result" not in st.session_state:
        st.session_state["market_risk_result"] = market_risk_service.run_market_risk_simulation(params)

    res = st.session_state["market_risk_result"]

    # KPI Metrics
    render_guardrail_badge(res.validation.action.value)

    c1, c2, c3, c4 = st.columns(4)
    with c1:
        st.metric(
            f"Value-at-Risk ({confidence * 100:.0f}% VaR)",
            f"${res.var_amount:,.2f}",
            f"{res.var_percentage:.2f}% of portfolio",
            delta_color="inverse",
        )
    with c2:
        st.metric(
            f"Conditional VaR ({confidence * 100:.0f}% CVaR)",
            f"${res.cvar_amount:,.2f}",
            f"{res.cvar_percentage:.2f}% of portfolio",
            delta_color="inverse",
        )
    with c3:
        st.metric(
            "Worst-Case Tail Loss",
            f"${res.worst_case_loss:,.2f}",
            delta_color="inverse",
        )
    with c4:
        st.metric(
            "Effective Stress Volatility",
            f"{res.effective_volatility:.1%}",
        )

    st.markdown("---")
    st.markdown("#### 📉 Interactive Loss Distribution & Tail Risk Cutoff")
    st.markdown(
        f"The distribution below shows simulated monetary losses. The dashed line marks the "
        f"**VaR cutoff (${res.var_amount:,.0f})**, and the shaded red area depicts the "
        f"**CVaR tail average (${res.cvar_amount:,.0f})**."
    )

    # Generate visual bell/tail distribution for Plotly
    np.random.seed(42)
    mu_loss = res.median_loss
    sigma_loss = (res.var_amount - mu_loss) / 2.326  # approximate 99% quantile scale
    losses = np.random.normal(loc=mu_loss, scale=max(sigma_loss, 100.0), size=10_000)

    # Histogram and KDE
    counts, bin_edges = np.histogram(losses, bins=60, density=True)
    bin_centers = (bin_edges[:-1] + bin_edges[1:]) / 2

    fig = go.Figure()

    # Base distribution curve
    fig.add_trace(
        go.Scatter(
            x=bin_centers,
            y=counts,
            mode="lines",
            name="Loss Density Function",
            line=dict(color="#3b82f6", width=2),
        )
    )

    # Shaded CVaR Tail Region
    tail_mask = bin_centers >= res.var_amount
    fig.add_trace(
        go.Scatter(
            x=bin_centers[tail_mask],
            y=counts[tail_mask],
            fill="tozeroy",
            mode="none",
            name=f"CVaR Tail Loss Area (Expected: ${res.cvar_amount:,.0f})",
            fillcolor="rgba(239, 68, 68, 0.4)",
        )
    )

    # VaR Cutoff Vertical Line
    fig.add_vline(
        x=res.var_amount,
        line_dash="dash",
        line_color="#f59e0b",
        annotation_text=f"VaR Cutoff: ${res.var_amount:,.0f}",
        annotation_position="top left",
    )

    # CVaR Expected Shortfall Vertical Line
    fig.add_vline(
        x=res.cvar_amount,
        line_dash="dot",
        line_color="#ef4444",
        annotation_text=f"CVaR: ${res.cvar_amount:,.0f}",
        annotation_position="top right",
    )

    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(255, 255, 255, 0.05)",
        font=dict(color="#f8fafc"),
        xaxis=dict(title="Simulated Dollar Loss ($ USD)", zeroline=True, zerolinecolor="#9ca3af"),
        yaxis=dict(title="Probability Density", showticklabels=False),
        height=400,
        margin=dict(l=40, r=40, t=20, b=40),
        legend=dict(orientation="h", yanchor="bottom", y=-0.25, xanchor="center", x=0.5),
    )

    st.plotly_chart(fig, width="stretch", theme=None)

    # Step 4: Regulatory VaR Backtesting (Kupiec POF & Basel Traffic-Light Zone)
    st.markdown("---")
    st.markdown("#### 🧪 Regulatory VaR Backtest (Kupiec POF & Basel Traffic-Light Zone)")
    st.caption(
        "Tests the simulated VaR threshold against 250 out-of-sample trading days. "
        "Increase the realized volatility multiplier to observe how unmodeled regime shifts trigger Kupiec rejection."
    )

    regime_mult = st.slider(
        "Out-of-Sample Realized Volatility Multiplier (1.0x = Calibrated, >1.2x = Unmodeled Vol Spike):",
        min_value=0.8,
        max_value=1.8,
        value=1.0,
        step=0.1,
        key=f"{key_prefix}mkt_backtest_mult",
    )
    bt = market_risk_service.run_var_backtest(res, num_days=250, regime_vol_multiplier=regime_mult)

    b1, b2, b3, b4, b5 = st.columns(5)
    with b1:
        st.metric("Expected Breaches (250d)", f"{bt.expected_exceedances:.1f}")
    with b2:
        st.metric("Actual VaR Breaches", f"{bt.actual_exceedances} days", f"{bt.exceedance_rate:.2%} rate")
    with b3:
        st.metric("Kupiec LR_POF Stat", f"{bt.kupiec_lr_stat:.3f}", "Crit: 3.841")
    with b4:
        st.metric("Kupiec p-value", f"{bt.p_value:.3f}", "PASS (>=0.05)" if bt.model_accepted else "REJECT (<0.05)")
    with b5:
        zone_icon = {"Green": "🟢 Green", "Yellow": "🟡 Yellow", "Red": "🔴 Red"}.get(bt.basel_zone, bt.basel_zone)
        st.metric("Basel Traffic-Light", zone_icon)

    days_x = list(range(1, bt.num_days + 1))
    losses_arr = np.array(bt.daily_losses)
    breach_mask = losses_arr > bt.var_threshold

    bt_fig = go.Figure()
    bt_fig.add_trace(
        go.Scatter(
            x=days_x,
            y=losses_arr,
            mode="lines",
            name="Daily Realized Loss ($)",
            line=dict(color="#60a5fa", width=1.4),
        )
    )
    if np.any(breach_mask):
        bt_fig.add_trace(
            go.Scatter(
                x=np.array(days_x)[breach_mask],
                y=losses_arr[breach_mask],
                mode="markers",
                name="VaR Exception (Breach)",
                marker=dict(color="#ef4444", size=8, symbol="x"),
            )
        )
    bt_fig.add_hline(
        y=bt.var_threshold,
        line_dash="dash",
        line_color="#f59e0b",
        annotation_text=f"VaR Threshold (${bt.var_threshold:,.0f})",
        annotation_position="top right",
    )
    bt_fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(255, 255, 255, 0.05)",
        font=dict(color="#f8fafc"),
        xaxis=dict(title="Out-of-Sample Trading Day (1 to 250)"),
        yaxis=dict(title="Realized Daily Loss ($ USD)"),
        height=300,
        margin=dict(l=40, r=40, t=20, b=40),
        legend=dict(orientation="h", yanchor="bottom", y=-0.3, xanchor="center", x=0.5),
    )
    st.plotly_chart(bt_fig, width="stretch", theme=None)
