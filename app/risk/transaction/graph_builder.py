"""Graph builder and feature extraction for transaction network intelligence."""

from collections import defaultdict
import networkx as nx
import numpy as np
import torch

from app.schemas.transaction_network import TransactionGraphData


def build_transaction_digraph(network_data: TransactionGraphData) -> nx.DiGraph:
    """Construct a directed NetworkX graph representing fund flows between accounts.

    Edges u -> v represent transactions from sender u to receiver v, with aggregated
    amounts, transaction counts, and list of transaction IDs.
    """
    g = nx.DiGraph()

    for node in network_data.nodes:
        g.add_node(
            node.account_id,
            account_type=node.account_type,
            risk_tier=node.risk_tier,
            declared_monthly_volume=node.declared_monthly_volume,
            device_id=node.device_id,
            ip_address=node.ip_address,
            phone_number=node.phone_number,
        )

    # Aggregate transactions along directed pairs
    edge_txs = defaultdict(list)
    for tx in network_data.transactions:
        edge_txs[(tx.source_account_id, tx.target_account_id)].append(tx)

    for (u, v), tx_list in edge_txs.items():
        total_vol = sum(t.amount for t in tx_list)
        tx_ids = [t.transaction_id for t in tx_list]
        g.add_edge(
            u,
            v,
            weight=total_vol,
            tx_count=len(tx_list),
            transaction_ids=tx_ids,
        )

    return g


def build_shared_identifier_graph(network_data: TransactionGraphData) -> nx.Graph:
    """Construct an undirected graph where edges represent shared devices, IPs, or phone numbers."""
    g = nx.Graph()

    for node in network_data.nodes:
        g.add_node(node.account_id)

    def record_link(u: str, v: str, id_type: str, id_val: str):
        if g.has_edge(u, v):
            data = g.get_edge_data(u, v)
            types = set(data.get("identifier_types", [data.get("identifier_type")]))
            types.add(id_type)
            vals = set(data.get("identifier_values", [data.get("identifier_value")]))
            vals.add(id_val)
            g[u][v]["identifier_types"] = sorted(list(types))
            g[u][v]["identifier_values"] = sorted(list(vals))
        else:
            g.add_edge(
                u,
                v,
                identifier_type=id_type,
                identifier_value=id_val,
                identifier_types=[id_type],
                identifier_values=[id_val],
            )

    # 1. From explicit shared identifier links
    for link in network_data.shared_identifiers:
        record_link(
            link.account_id_1,
            link.account_id_2,
            link.identifier_type,
            link.identifier_value,
        )

    # 2. From node attributes (e.g. matching device_id, ip_address, phone_number)
    devices = defaultdict(list)
    ips = defaultdict(list)
    phones = defaultdict(list)

    for node in network_data.nodes:
        if node.device_id:
            devices[node.device_id].append(node.account_id)
        if node.ip_address:
            ips[node.ip_address].append(node.account_id)
        if node.phone_number:
            phones[node.phone_number].append(node.account_id)

    def add_clique_edges(group_dict: dict[str, list[str]], id_type: str):
        for val, acc_list in group_dict.items():
            if len(acc_list) > 1:
                for i in range(len(acc_list)):
                    for j in range(i + 1, len(acc_list)):
                        record_link(acc_list[i], acc_list[j], id_type, val)

    add_clique_edges(devices, "device_id")
    add_clique_edges(ips, "ip_address")
    add_clique_edges(phones, "phone_number")

    return g



def extract_node_feature_matrix(
    network_data: TransactionGraphData,
) -> tuple[torch.Tensor, list[str], dict[str, list[str]]]:
    """Extract structural and financial feature vectors for each account node.

    Features per node (dimension = 8):
    1. log1p(total in-flow volume)
    2. log1p(total out-flow volume)
    3. in-degree (number of distinct incoming counterparties)
    4. out-degree (number of distinct outgoing counterparties)
    5. net flow ratio: (in_flow - out_flow) / (in_flow + out_flow + 1e-6)
    6. transaction frequency (total incoming + outgoing transaction count)
    7. max single transaction amount (normalized with log1p)
    8. shared identifier degree (number of entities sharing device/IP/phone)

    Returns:
    --------
    features_tensor : torch.Tensor of shape (N, 8)
    account_ids : list[str] of length N
    adjacency_dict : dict[str, list[str]] mapping each account to its combined neighbors
    """
    g_tx = build_transaction_digraph(network_data)
    g_shared = build_shared_identifier_graph(network_data)

    account_ids = [n.account_id for n in network_data.nodes]
    node_to_idx = {acc: i for i, acc in enumerate(account_ids)}

    in_vol = defaultdict(float)
    out_vol = defaultdict(float)
    tx_count = defaultdict(int)
    max_amount = defaultdict(float)

    for tx in network_data.transactions:
        in_vol[tx.target_account_id] += tx.amount
        out_vol[tx.source_account_id] += tx.amount
        tx_count[tx.target_account_id] += 1
        tx_count[tx.source_account_id] += 1
        if tx.amount > max_amount[tx.target_account_id]:
            max_amount[tx.target_account_id] = tx.amount
        if tx.amount > max_amount[tx.source_account_id]:
            max_amount[tx.source_account_id] = tx.amount

    raw_features = []
    adjacency_dict: dict[str, list[str]] = {}

    for acc in account_ids:
        in_d = g_tx.in_degree(acc) if g_tx.has_node(acc) else 0
        out_d = g_tx.out_degree(acc) if g_tx.has_node(acc) else 0
        shared_d = g_shared.degree(acc) if g_shared.has_node(acc) else 0

        tot_in = in_vol[acc]
        tot_out = out_vol[acc]
        net_ratio = (tot_in - tot_out) / (tot_in + tot_out + 1e-6)

        feat_vector = [
            float(np.log1p(tot_in)),
            float(np.log1p(tot_out)),
            float(in_d),
            float(out_d),
            float(net_ratio),
            float(tx_count[acc]),
            float(np.log1p(max_amount[acc])),
            float(shared_d),
        ]
        raw_features.append(feat_vector)

        # Combined neighborhood (in-neighbors, out-neighbors, and shared-identifier neighbors)
        nbrs = set()
        if g_tx.has_node(acc):
            nbrs.update(g_tx.predecessors(acc))
            nbrs.update(g_tx.successors(acc))
        if g_shared.has_node(acc):
            nbrs.update(g_shared.neighbors(acc))
        adjacency_dict[acc] = list(nbrs)

    features_tensor = torch.tensor(raw_features, dtype=torch.float32)
    return features_tensor, account_ids, adjacency_dict
