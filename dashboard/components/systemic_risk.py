"""Systemic Risk & DebtRank Interbank Contagion Component for FinPulse Dashboard."""

import networkx as nx
import plotly.graph_objects as go
import streamlit as st

from app.risk.systemic.debtrank import build_network_graph
from app.schemas.base import DataProvenance
from app.schemas.systemic_risk import InitialShock, SystemicRiskRequest
from app.services import systemic_risk_service
from dashboard.theme import badge_calculated, badge_synthetic_data


def render_systemic_risk(key_prefix: str = ""):
    st.subheader("🌐 Systemic Risk & Interbank Contagion Network")
    st.markdown(
        "DebtRank propagation engine (Battiston et al., 2012) models bilateral counterparty exposures "
        "and simulates recursive equity distress cascades across the interbank network."
    )

    badge_calculated("DebtRank Contagion Dynamics")
    badge_synthetic_data("5-Bank Synthetic Prototype Network")

    # Load default prototype network
    network_data = systemic_risk_service.get_prototype_5node_network()
    node_options = [n.id for n in network_data.nodes]
    node_name_map = {n.id: n.name for n in network_data.nodes}

    # Shock Controls
    col1, col2 = st.columns(2)
    with col1:
        shock_node = st.selectbox(
            "Initially Shocked Institution:",
            options=node_options,
            format_func=lambda x: f"{node_name_map[x]} ({x})",
            index=1,  # bank_beta
            key=f"{key_prefix}sys_shock_node",
        )
    with col2:
        shock_mag = st.slider(
            "Initial Equity Distress Shock (h_0):",
            min_value=0.1,
            max_value=1.0,
            value=1.0,
            step=0.1,
            help="1.0 represents a complete default / insolvency of the initial bank.",
            key=f"{key_prefix}sys_shock_mag",
        )

    # Run Simulation
    req = SystemicRiskRequest(
        network=network_data,
        shock=InitialShock(shocked_node_id=shock_node, shock_magnitude=shock_mag),
        provenance=DataProvenance.PROTOTYPE,
    )
    res = systemic_risk_service.run_systemic_risk_simulation(req)
    from dashboard.live_metrics import record_result

    record_result("systemic_risk_result", res)

    # Display Macroprudential KPIs
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        st.metric(
            "Secondary Blast Radius",
            f"{res.metrics.blast_radius} Banks",
            help="Count of secondary bank defaults triggered by the initial failure.",
        )
    with c2:
        st.metric(
            "Systemic Vulnerability Index (SVI)",
            f"{res.metrics.systemic_vulnerability_index:.4f}",
            help="Equity-weighted net distress induced across counterparties in [0.0, 1.0].",
        )
    with c3:
        st.metric(
            "Total Capital Loss",
            f"${res.metrics.total_network_loss:,.1f}M",
            f"{res.metrics.loss_percentage:.1f}% system wiped out",
            delta_color="inverse",
        )
    with c4:
        st.metric(
            "Contagion Rounds",
            f"{res.metrics.total_rounds} Iterations",
        )

    st.markdown("---")

    # Round Scrubber
    st.markdown("#### 🔄 Round-by-Round Contagion Visualizer")
    max_round_idx = len(res.rounds) - 1
    selected_round_num = st.slider(
        "Simulation Round:",
        min_value=0,
        max_value=max_round_idx,
        value=max_round_idx,
        format="Round %d",
        key=f"{key_prefix}sys_round_scrubber",
    )

    current_round = res.rounds[selected_round_num]
    distress_at_round = current_round.node_distress

    st.info(
        f"**Round {current_round.round_number}:** Newly affected: `{current_round.newly_affected_nodes or 'None'}` | "
        f"Newly defaulted: `{current_round.newly_defaulted_nodes or 'None'}` | "
        f"Round loss: `${current_round.round_capital_loss:,.1f}M`"
    )

    # Build NetworkX and Plotly Graph
    g = build_network_graph(network_data)
    pos = nx.circular_layout(g)

    # Edge traces
    edge_x = []
    edge_y = []
    edge_text = []

    for u, v, data in g.edges(data=True):
        x0, y0 = pos[u]
        x1, y1 = pos[v]
        edge_x.extend([x0, x1, None])
        edge_y.extend([y0, y1, None])
        edge_text.append(f"{u} -> {v}: ${data['exposure']:.1f}M (Impact: {data['impact_coefficient']:.2f})")

    edge_trace = go.Scatter(
        x=edge_x,
        y=edge_y,
        line=dict(width=2.0, color="rgba(255, 248, 238, 0.42)"),
        hoverinfo="none",
        mode="lines",
    )

    # Node traces
    node_x = []
    node_y = []
    node_colors = []
    node_sizes = []
    node_hover = []
    node_labels = []

    for n in g.nodes():
        x, y = pos[n]
        node_x.append(x)
        node_y.append(y)

        h_val = distress_at_round.get(n, 0.0)
        # Interpolate color from green (0.0) to red (1.0)
        node_colors.append(h_val)

        cap = g.nodes[n]["capital_buffer"]
        node_sizes.append(max(24, int(cap / 3)))
        node_labels.append(n)
        node_hover.append(
            f"<b>{g.nodes[n]['name']} ({n})</b><br>"
            f"Tier-1 Capital: ${cap:,.1f}M<br>"
            f"Distress h(t): {h_val:.2%}<br>"
            f"Loss: ${h_val * cap:,.1f}M"
        )

    node_trace = go.Scatter(
        x=node_x,
        y=node_y,
        mode="markers+text",
        text=node_labels,
        textposition="top center",
        textfont=dict(color="#ffffff", size=12),
        hovertext=node_hover,
        hoverinfo="text",
        marker=dict(
            showscale=True,
            colorscale="Reds",
            color=node_colors,
            cmin=0.0,
            cmax=1.0,
            size=node_sizes,
            colorbar=dict(
                thickness=15,
                title=dict(text="Equity Distress (h)", side="right", font=dict(color="#f8fafc")),
                tickfont=dict(color="#f8fafc"),
                xanchor="left",
            ),
            line_width=2,
            line_color="#ffffff",
        ),
    )

    fig = go.Figure(
        data=[edge_trace, node_trace],
        layout=go.Layout(
            showlegend=False,
            hovermode="closest",
            margin=dict(b=28, l=28, r=28, t=36),
            xaxis=dict(showgrid=False, zeroline=False, showticklabels=False, range=[-1.35, 1.35]),
            yaxis=dict(showgrid=False, zeroline=False, showticklabels=False, range=[-1.35, 1.35]),
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(255, 255, 255, 0.04)",
            font=dict(color="#f8fafc"),
            height=460,
        ),
    )

    st.plotly_chart(fig, width="stretch", theme=None)
