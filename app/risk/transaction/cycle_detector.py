"""Circular transaction detection module for identifying round-tripping and layering loops."""

import networkx as nx

from app.risk.transaction.graph_builder import build_transaction_digraph
from app.schemas.transaction_network import CircularPath, TransactionGraphData


def detect_circular_transactions(
    network_data: TransactionGraphData,
    max_cycle_length: int = 5,
    min_cycle_length: int = 2,
) -> list[CircularPath]:
    """Identify closed directed transaction cycles indicative of layering or round-tripping.

    Parameters:
    -----------
    network_data : TransactionGraphData
        Network accounts and transactions.
    max_cycle_length : int
        Maximum number of hops in a cycle (prevents combinatorial explosion).
    min_cycle_length : int
        Minimum number of hops in a cycle (typically 2 for bilateral round-trip or 3 for multi-hop ring).

    Returns:
    --------
    list[CircularPath]
        Detected circular transaction paths with metrics and involved transactions.
    """
    g = build_transaction_digraph(network_data)
    detected_cycles: list[CircularPath] = []
    seen_canonical_cycles: set[tuple[str, ...]] = set()

    # NetworkX simple_cycles finds elementary circuits using Johnson's algorithm
    try:
        raw_cycles = list(nx.simple_cycles(g))
    except Exception:
        raw_cycles = []

    for cycle in raw_cycles:
        n_hops = len(cycle)
        if n_hops < min_cycle_length or n_hops > max_cycle_length:
            continue

        # Canonical representation to avoid reporting rotation duplicates
        # e.g., (A, B, C) and (B, C, A) represent the same loop
        min_idx = cycle.index(min(cycle))
        canonical = tuple(cycle[min_idx:] + cycle[:min_idx])
        if canonical in seen_canonical_cycles:
            continue
        seen_canonical_cycles.add(canonical)

        # Trace closed loop: [A, B, C, A]
        closed_loop = list(canonical) + [canonical[0]]

        # Gather edge attributes along the cycle
        total_vol = 0.0
        edge_amounts = []
        cycle_tx_ids = []

        for i in range(len(closed_loop) - 1):
            u, v = closed_loop[i], closed_loop[i + 1]
            if g.has_edge(u, v):
                edge_data = g.get_edge_data(u, v)
                w = edge_data.get("weight", 0.0)
                total_vol += w
                edge_amounts.append(w)
                cycle_tx_ids.extend(edge_data.get("transaction_ids", []))

        bottleneck = min(edge_amounts) if edge_amounts else 0.0

        detected_cycles.append(
            CircularPath(
                cycle_accounts=closed_loop,
                cycle_length=n_hops,
                total_volume=round(total_vol, 2),
                min_amount=round(bottleneck, 2),
                transaction_ids=cycle_tx_ids,
                description=(
                    f"Directed {n_hops}-hop circular transaction cycle detected: "
                    f"Round-tripping loop of ${total_vol:,.2f} USD requires investigation."
                ),
            )
        )

    # Sort cycles by total volume descending
    detected_cycles.sort(key=lambda c: c.total_volume, reverse=True)
    return detected_cycles
