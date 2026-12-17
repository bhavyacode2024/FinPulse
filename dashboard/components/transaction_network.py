"""Transaction Network & AML Graph Intelligence Component for FinPulse Dashboard."""

import networkx as nx
import plotly.graph_objects as go
import streamlit as st

from app.risk.transaction.graph_builder import build_transaction_digraph
from app.schemas.base import DataProvenance
from app.schemas.transaction_network import TransactionAnalysisRequest
from app.services import transaction_service
from dashboard.theme import badge_model_prediction, badge_synthetic_data


def render_transaction_network(key_prefix: str = ""):
    st.subheader("🕵️ Transaction Flow Network & AML Topology")
    st.markdown(
        "Inductive GraphSAGE neural embeddings combined with algorithmic cycle and connectivity analysis "
        "detect closed layering loops, structuring/smurfing, and shared identifier syndicates."
    )

    badge_model_prediction("GraphSAGE Inductive Anomaly Scoring")
    badge_synthetic_data("Synthetic Transaction Benchmark Dataset")

    # Fetch synthetic dataset
    dataset = transaction_service.get_synthetic_dataset()

    # Controls
    col1, col2 = st.columns(2)
    with col1:
        max_hops = st.slider("Maximum Circular Loop Hops:", 3, 6, 5, key=f"{key_prefix}tx_max_hops")
    with col2:
        use_sage = st.checkbox("Include Inductive GraphSAGE Embeddings", value=True, key=f"{key_prefix}tx_use_sage")

    # Run analysis
    req = TransactionAnalysisRequest(
        network=dataset,
        max_cycle_length=max_hops,
        use_graphsage=use_sage,
        provenance=DataProvenance.SYNTHETIC,
    )
    res = transaction_service.run_transaction_network_analysis(req)
    from dashboard.live_metrics import record_result

    record_result("transaction_result", res)

    # Top metrics
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        st.metric("Total Accounts", res.total_accounts)
    with c2:
        st.metric("Total Transfers", res.total_transactions)
    with c3:
        st.metric("Circular Loops Detected", len(res.circular_patterns))
    with c4:
        st.metric("Flagged Subgraphs", len(res.flagged_subgraphs))

    st.markdown("---")

    # Plotly Graph Visualization of Fund Flows
    st.markdown("#### 🌐 Interactive Fund Flow Topologies")
    g_tx = build_transaction_digraph(dataset)
    pos = nx.spring_layout(g_tx, seed=42, k=0.8)

    edge_x = []
    edge_y = []
    for u, v in g_tx.edges():
        x0, y0 = pos[u]
        x1, y1 = pos[v]
        edge_x.extend([x0, x1, None])
        edge_y.extend([y0, y1, None])

    edge_trace = go.Scatter(
        x=edge_x,
        y=edge_y,
        line=dict(width=1.8, color="rgba(255, 248, 238, 0.38)"),
        hoverinfo="none",
        mode="lines",
    )

    node_x = []
    node_y = []
    node_scores = []
    node_hover = []
    node_text = []

    for n in g_tx.nodes():
        x, y = pos[n]
        node_x.append(x)
        node_y.append(y)
        score = res.account_anomaly_scores.get(n, 0.0)
        node_scores.append(score)
        node_text.append(n)
        node_hover.append(f"Account: <b>{n}</b><br>GraphSAGE Anomaly Score: <b>{score:.4f}</b>")

    node_trace = go.Scatter(
        x=node_x,
        y=node_y,
        mode="markers+text",
        text=node_text,
        textposition="top center",
        textfont=dict(color="#ffffff", size=11),
        hovertext=node_hover,
        hoverinfo="text",
        marker=dict(
            showscale=True,
            colorscale="Plasma",
            color=node_scores,
            cmin=0.0,
            cmax=1.0,
            size=20,
            colorbar=dict(
                thickness=15,
                title=dict(text="Anomaly Score", side="right", font=dict(color="#f8fafc")),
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
            xaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
            yaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(255, 255, 255, 0.04)",
            font=dict(color="#f8fafc"),
            height=460,
        ),
    )

    st.plotly_chart(fig, width="stretch", theme=None)

    # Flagged Subgraphs List
    st.markdown("#### 🚨 Explainable Flagged Subgraphs for Human Investigator Review")
    st.caption("All alerts follow non-conclusive compliance phrasing; never labelled as confirmed fraud.")

    for sg in res.flagged_subgraphs:
        with st.container(border=True):
            s1, s2, s3 = st.columns([2, 1, 1])
            with s1:
                st.markdown(f"**ID:** `{sg.subgraph_id}` | **Pattern:** `{sg.pattern_type.value}`")
            with s2:
                st.markdown(f"**Score:** `{sg.anomaly_score:.3f}`")
            with s3:
                st.markdown(f"<span style='color:#f59e0b; font-weight:600;'>{sg.status.value.upper()}</span>", unsafe_allow_html=True)

            st.markdown(f"**Accounts Involved:** `{', '.join(sg.involved_accounts)}`")
            st.markdown(f"📌 **Auditable Explanation:** {sg.explanation}")
            st.info(f"💡 **Recommended Investigator Action:** {sg.investigator_action}")
