"""Suspicious connectivity analysis for topological financial crime detection."""

from collections import defaultdict
import networkx as nx

from app.risk.transaction.graph_builder import (
    build_shared_identifier_graph,
    build_transaction_digraph,
)
from app.schemas.transaction_network import (
    SuspiciousConnectivity,
    TransactionGraphData,
)


def analyze_suspicious_connectivity(
    network_data: TransactionGraphData,
    fan_out_threshold: int = 4,
    fan_in_threshold: int = 4,
    pass_through_ratio_tolerance: float = 0.15,
    min_pass_through_vol: float = 1000.0,
) -> SuspiciousConnectivity:
    """Analyze transaction network topology for structuring, funnels, pass-throughs, and identifier sharing.

    Parameters:
    -----------
    network_data : TransactionGraphData
        Network payload.
    fan_out_threshold : int
        Minimum outgoing counterparty degree to flag as potential smurfing/structuring.
    fan_in_threshold : int
        Minimum incoming counterparty degree to flag as potential funnel aggregator.
    pass_through_ratio_tolerance : float
        Tolerance for matching in-flow and out-flow (|in - out| / max(in, out) < tol).
    min_pass_through_vol : float
        Minimum volume required to consider pass-through suspicious.

    Returns:
    --------
    SuspiciousConnectivity
        Identified entities and clusters.
    """
    g_tx = build_transaction_digraph(network_data)
    g_shared = build_shared_identifier_graph(network_data)

    high_fan_out: list[str] = []
    high_fan_in: list[str] = []
    pass_through: list[str] = []

    # Volume tallies
    in_volumes = defaultdict(float)
    out_volumes = defaultdict(float)

    for tx in network_data.transactions:
        in_volumes[tx.target_account_id] += tx.amount
        out_volumes[tx.source_account_id] += tx.amount

    for node in network_data.nodes:
        acc_id = node.account_id
        out_deg = g_tx.out_degree(acc_id) if g_tx.has_node(acc_id) else 0
        in_deg = g_tx.in_degree(acc_id) if g_tx.has_node(acc_id) else 0

        if out_deg >= fan_out_threshold:
            high_fan_out.append(acc_id)

        if in_deg >= fan_in_threshold:
            high_fan_in.append(acc_id)

        # Check for rapid pass-through: in-flow ~= out-flow with meaningful volume
        in_v = in_volumes[acc_id]
        out_v = out_volumes[acc_id]
        if in_v >= min_pass_through_vol and out_v >= min_pass_through_vol:
            max_v = max(in_v, out_v)
            diff_ratio = abs(in_v - out_v) / max_v
            if diff_ratio <= pass_through_ratio_tolerance and in_deg >= 1 and out_deg >= 1:
                pass_through.append(acc_id)

    # Connected components in the shared identifier network (clusters >= 2)
    shared_clusters: list[list[str]] = []
    for component in nx.connected_components(g_shared):
        if len(component) >= 2:
            shared_clusters.append(sorted(list(component)))

    # Sort clusters by size descending
    shared_clusters.sort(key=len, reverse=True)

    return SuspiciousConnectivity(
        high_fan_out_accounts=sorted(high_fan_out),
        high_fan_in_accounts=sorted(high_fan_in),
        shared_identifier_clusters=shared_clusters,
        rapid_pass_through_accounts=sorted(pass_through),
    )
