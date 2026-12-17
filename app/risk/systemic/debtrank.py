"""FinPulse Systemic Risk Engine: DebtRank Interbank Contagion Simulator.

Mathematical formulation based on Battiston et al. (2012):
'DebtRank: A Microscopic Approach for Measuring Systemic Risk in Financial Networks'.

Mathematical Traceability for Academic / B.Tech Viva Defense:
-------------------------------------------------------------
1. Network Topology:
   - Financial institutions V = {1, ..., N} represented as graph nodes.
   - Capital / equity buffer: E_i > 0 for institution i.
   - Bilateral exposure A_ij: Outstanding nominal claim of creditor i on debtor j.
   - Normalized impact coefficient:
       Lambda_ij = A_ij / E_i
     This represents the fraction of institution i's capital depleted if debtor j defaults completely.

2. Economic Weight (Relative Systemic Importance):
   - v_i = E_i / sum_{k=1}^N E_k
   - sum_{i=1}^N v_i = 1.0

3. Iterative Distress Propagation with Marginal Increments:
   - State variable h_i(t) in [0, 1] represents the fraction of equity lost by institution i at step t.
   - Insolvency / default threshold: h_i(t) >= 1.0 (capital completely wiped out).
   - Round 0 (Initial Shock):
       h_s(0) = shock_magnitude for shocked institution s; h_i(0) = 0 for i != s.
       Delta h_j(0) = h_j(0).
   - Round t >= 1:
       Each creditor i suffers asset losses from debtors j who experienced incremental distress:
       distress_increment_i = sum_{j != i} (Lambda_ij * Delta h_j(t-1))
       h_i(t) = min(1.0, h_i(t-1) + distress_increment_i)
       Delta h_i(t) = max(0.0, h_i(t) - h_i(t-1))
   - Marginal increment tracking prevents infinite cyclic reverberation of the same distress shock
     while permitting multi-step contagion cascades (e.g. j -> i -> k).

4. Convergence:
   - The simulation halts when max_i (Delta h_i(t)) < epsilon or max_rounds is reached.

5. Systemic Vulnerability Index (SVI) & Total DebtRank:
   - SVI = sum_{i=1}^N v_i * (h_i(T) - h_i(0))  [Net distress induced across counterparties]
   - DebtRank = sum_{i=1}^N v_i * h_i(T)        [Aggregate distress across entire system]
   - Blast Radius = count of secondary institution defaults (t >= 1) triggered by the shock.
"""

from typing import Any
import networkx as nx

from app.schemas.base import DataProvenance, Severity, ValidationIssue, ValidationResult
from app.schemas.systemic_risk import (
    InitialShock,
    InstitutionNode,
    InterbankExposure,
    NetworkGraphData,
    PropagationRound,
    SystemicMetrics,
    SystemicRiskRequest,
    SystemicRiskResponse,
)


def build_network_graph(network_data: NetworkGraphData) -> nx.DiGraph:
    """Build a directed NetworkX graph representing the interbank exposure network.

    In this graph:
    - Nodes contain institution attributes (name, capital_buffer, total_assets, tier).
    - Directed edges (i, j) represent creditor i's loan exposure to debtor j.
    """
    g = nx.DiGraph()

    total_capital = sum(node.capital_buffer for node in network_data.nodes)

    for node in network_data.nodes:
        weight = node.capital_buffer / total_capital if total_capital > 0 else 0.0
        g.add_node(
            node.id,
            name=node.name,
            capital_buffer=node.capital_buffer,
            total_assets=node.total_assets,
            tier=node.tier,
            economic_weight=weight,
        )

    for edge in network_data.edges:
        creditor_cap = g.nodes[edge.creditor_id]["capital_buffer"]
        lambda_ij = edge.exposure_amount / creditor_cap if creditor_cap > 0 else 0.0
        g.add_edge(
            edge.creditor_id,
            edge.debtor_id,
            exposure=edge.exposure_amount,
            impact_coefficient=lambda_ij,
        )

    return g


def compute_impact_matrix(network_data: NetworkGraphData) -> dict[str, dict[str, float]]:
    """Compute the normalized impact matrix Lambda_ij = A_ij / E_i for all pairs (i, j).

    Rows (i) correspond to creditors; columns (j) correspond to debtors.
    """
    node_ids = [n.id for n in network_data.nodes]
    cap_dict = {n.id: n.capital_buffer for n in network_data.nodes}

    # Initialize N x N matrix with 0.0
    impact_matrix: dict[str, dict[str, float]] = {
        c_id: {d_id: 0.0 for d_id in node_ids} for c_id in node_ids
    }

    for edge in network_data.edges:
        e_i = cap_dict[edge.creditor_id]
        if e_i > 0:
            impact_matrix[edge.creditor_id][edge.debtor_id] = round(edge.exposure_amount / e_i, 6)

    return impact_matrix


def validate_network(network_data: NetworkGraphData, shock: InitialShock) -> ValidationResult:
    """Run mathematical and financial sanity checks on the network topology and shock."""
    issues: list[ValidationIssue] = []

    node_ids = {n.id for n in network_data.nodes}
    cap_dict = {n.id: n.capital_buffer for n in network_data.nodes}

    if shock.shocked_node_id not in node_ids:
        issues.append(
            ValidationIssue(
                rule="shock_node_existence",
                severity=Severity.ERROR,
                message=f"Shocked institution '{shock.shocked_node_id}' does not exist in network.",
            )
        )

    # Check for extreme leverage exposures (where exposure exceeds creditor capital)
    for edge in network_data.edges:
        e_i = cap_dict.get(edge.creditor_id, 0.0)
        if e_i > 0 and edge.exposure_amount > e_i:
            issues.append(
                ValidationIssue(
                    rule="excessive_single_exposure",
                    severity=Severity.WARNING,
                    message=(
                        f"Creditor '{edge.creditor_id}' has exposure of ${edge.exposure_amount:.2f}M "
                        f"to '{edge.debtor_id}', exceeding its capital buffer of ${e_i:.2f}M "
                        f"(Impact coefficient = {edge.exposure_amount / e_i:.2f}). "
                        "A default of the counterparty will immediately cause creditor insolvency."
                    ),
                )
            )

    # Check network connectivity
    g = build_network_graph(network_data)
    if not nx.is_weakly_connected(g):
        issues.append(
            ValidationIssue(
                rule="network_connectivity",
                severity=Severity.WARNING,
                message="The interbank graph contains disconnected subgraphs or isolated nodes.",
            )
        )

    return ValidationResult(passed=all(issue.severity != Severity.ERROR for issue in issues), issues=issues)


def simulate_debtrank(request: SystemicRiskRequest) -> SystemicRiskResponse:
    """Simulate DebtRank distress propagation across the interbank network.

    Parameters:
    -----------
    request : SystemicRiskRequest
        Network definition, initial shock parameters, and simulation controls.

    Returns:
    --------
    SystemicRiskResponse
        Complete simulation outcome including round-by-round trajectory,
        systemic vulnerability metrics, blast radius, and validation results.
    """
    validation = validate_network(request.network, request.shock)
    if not validation.passed:
        # If hard errors exist, raise ValueError or return failure result
        error_msgs = [i.message for i in validation.issues if i.severity == Severity.ERROR]
        raise ValueError(f"Network validation failed: {'; '.join(error_msgs)}")

    nodes = request.network.nodes
    node_ids = [n.id for n in nodes]
    capital_dict = {n.id: n.capital_buffer for n in nodes}
    total_capital = sum(n.capital_buffer for n in nodes)

    # Economic weights v_i = E_i / sum(E_k)
    weights = {n.id: n.capital_buffer / total_capital for n in nodes}

    # Normalized impact matrix Lambda_ij = A_ij / E_i
    impact_matrix = compute_impact_matrix(request.network)

    # State tracking:
    # h[i] = cumulative distress in [0.0, 1.0]
    # delta_h[i] = new distress introduced in the most recent completed step
    h: dict[str, float] = {node_id: 0.0 for node_id in node_ids}
    delta_h: dict[str, float] = {node_id: 0.0 for node_id in node_ids}

    rounds: list[PropagationRound] = []

    # ----------------------------------------------------
    # Round 0: Initial Shock
    # ----------------------------------------------------
    shocked_id = request.shock.shocked_node_id
    initial_shock_val = min(1.0, max(0.0, request.shock.shock_magnitude))
    h[shocked_id] = initial_shock_val
    delta_h[shocked_id] = initial_shock_val

    initial_losses = {node_id: round(h[node_id] * capital_dict[node_id], 4) for node_id in node_ids}
    round_0_loss = initial_losses[shocked_id]
    cumulative_loss = round_0_loss

    newly_defaulted_r0 = [shocked_id] if h[shocked_id] >= 1.0 else []

    rounds.append(
        PropagationRound(
            round_number=0,
            newly_affected_nodes=[shocked_id],
            newly_defaulted_nodes=newly_defaulted_r0,
            node_distress={k: round(v, 6) for k, v in h.items()},
            node_losses=initial_losses,
            round_capital_loss=round(round_0_loss, 4),
            cumulative_network_loss=round(cumulative_loss, 4),
        )
    )

    # Keep set of all defaulted nodes
    all_defaulted: set[str] = set(newly_defaulted_r0)
    blast_radius_defaults: list[str] = []

    # ----------------------------------------------------
    # Propagation Iterations (Rounds 1, 2, ... max_rounds)
    # ----------------------------------------------------
    current_round = 1
    while current_round <= request.max_rounds:
        # Check if any new distress exists to transmit
        max_incoming_delta = max(delta_h.values()) if delta_h else 0.0
        if max_incoming_delta < request.convergence_threshold:
            # Convergence reached!
            break

        new_delta_h: dict[str, float] = {node_id: 0.0 for node_id in node_ids}
        newly_affected: list[str] = []
        newly_defaulted: list[str] = []
        round_loss_increment = 0.0

        for i in node_ids:
            # If institution i is already at maximum distress (1.0), it cannot absorb more distress
            if h[i] >= 1.0:
                continue

            # Incoming distress increment from counterparties j where creditor i has exposure
            # distress_increment = sum_{j != i} Lambda_ij * delta_h[j]
            distress_increment = sum(
                impact_matrix[i][j] * delta_h[j]
                for j in node_ids
                if j != i and delta_h[j] > 0
            )

            if distress_increment > 0:
                old_h = h[i]
                new_h = min(1.0, old_h + distress_increment)
                actual_delta = new_h - old_h

                if actual_delta > 1e-9:
                    h[i] = new_h
                    new_delta_h[i] = actual_delta
                    newly_affected.append(i)

                    incremental_node_loss = actual_delta * capital_dict[i]
                    round_loss_increment += incremental_node_loss

                    if new_h >= 1.0 and i not in all_defaulted:
                        newly_defaulted.append(i)
                        all_defaulted.add(i)
                        blast_radius_defaults.append(i)

        if not newly_affected:
            # No nodes affected in this round; stop
            break

        cumulative_loss += round_loss_increment
        current_losses = {node_id: round(h[node_id] * capital_dict[node_id], 4) for node_id in node_ids}

        rounds.append(
            PropagationRound(
                round_number=current_round,
                newly_affected_nodes=newly_affected,
                newly_defaulted_nodes=newly_defaulted,
                node_distress={k: round(v, 6) for k, v in h.items()},
                node_losses=current_losses,
                round_capital_loss=round(round_loss_increment, 4),
                cumulative_network_loss=round(cumulative_loss, 4),
            )
        )

        # Update delta_h for next round
        delta_h = new_delta_h
        current_round += 1

    # ----------------------------------------------------
    # Summary Metrics Calculation
    # ----------------------------------------------------
    final_distress = {k: round(v, 6) for k, v in h.items()}
    final_losses = {node_id: round(h[node_id] * capital_dict[node_id], 4) for node_id in node_ids}
    total_net_loss = sum(final_losses.values())

    # Systemic Vulnerability Index (SVI):
    # SVI = sum_i v_i * (h_i(T) - h_i(0))
    # Measures the net distress induced onto the system beyond the initial shock
    svi = sum(
        weights[node_id] * (h[node_id] - (initial_shock_val if node_id == shocked_id else 0.0))
        for node_id in node_ids
    )
    svi = max(0.0, min(1.0, svi))

    # Total DebtRank: sum_i v_i * h_i(T)
    total_debtrank = sum(weights[node_id] * h[node_id] for node_id in node_ids)
    total_debtrank = max(0.0, min(1.0, total_debtrank))

    loss_pct = (total_net_loss / total_capital * 100.0) if total_capital > 0 else 0.0

    metrics = SystemicMetrics(
        initial_shocked_node=shocked_id,
        initial_shock_magnitude=initial_shock_val,
        total_rounds=len(rounds),
        defaulted_nodes=sorted(list(all_defaulted)),
        blast_radius=len(blast_radius_defaults),
        total_default_count=len(all_defaulted),
        total_capital_at_risk=round(total_capital, 4),
        total_network_loss=round(total_net_loss, 4),
        loss_percentage=round(loss_pct, 4),
        systemic_vulnerability_index=round(svi, 6),
        total_debtrank=round(total_debtrank, 6),
    )

    return SystemicRiskResponse(
        metrics=metrics,
        final_distress=final_distress,
        final_losses=final_losses,
        impact_matrix=impact_matrix,
        rounds=rounds,
        validation=validation,
        provenance=request.provenance,
    )
