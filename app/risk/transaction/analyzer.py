"""Orchestrator for Transaction Network Intelligence and AML Subgraph Explainability."""

from app.risk.transaction.connectivity import analyze_suspicious_connectivity
from app.risk.transaction.cycle_detector import detect_circular_transactions
from app.risk.transaction.graph_builder import build_transaction_digraph
from app.risk.transaction.graphsage import get_graphsage_scorer
from app.schemas.base import DataProvenance, Severity, ValidationResult
from app.schemas.transaction_network import (
    CircularPath,
    FlaggedSubgraph,
    InvestigationStatus,
    PatternType,
    SuspiciousConnectivity,
    TransactionAnalysisRequest,
    TransactionAnalysisResponse,
)


def analyze_transaction_network(request: TransactionAnalysisRequest) -> TransactionAnalysisResponse:
    """Analyze transaction network topology for circular flows, structuring, and GraphSAGE anomaly signals.

    All flagged subgraphs use non-conclusive terminology ('suspicious pattern detected' or
    'requires investigation') adhering strictly to AML compliance decision-support guidelines.
    """
    network = request.network

    # 1. Detect circular transaction paths
    circular_paths = detect_circular_transactions(
        network,
        max_cycle_length=request.max_cycle_length,
        min_cycle_length=2,
    )

    # 2. Analyze suspicious connectivity (structuring, fan-in/fan-out, pass-through, shared hardware)
    connectivity = analyze_suspicious_connectivity(network)

    # 3. Inductive GraphSAGE neural anomaly scoring
    scorer = get_graphsage_scorer()
    base_scores = scorer.compute_anomaly_scores(network) if request.use_graphsage else {
        node.account_id: 0.1 for node in network.nodes
    }

    # 4. Integrate structural indicators into calibrated account anomaly scores
    calibrated_scores: dict[str, float] = {}

    # Identify accounts in cycles
    cycle_accounts: set[str] = set()
    for c in circular_paths:
        cycle_accounts.update(c.cycle_accounts)

    # Fast lookup for transaction IDs per account
    tx_by_account = build_transaction_digraph(network)

    for node in network.nodes:
        acc = node.account_id
        score = base_scores.get(acc, 0.2)

        # Structural risk boosts (bounded in [0.0, 1.0])
        boost = 0.0
        if acc in cycle_accounts:
            boost += 0.40
        if acc in connectivity.high_fan_out_accounts:
            boost += 0.35
        if acc in connectivity.high_fan_in_accounts:
            boost += 0.25
        if acc in connectivity.rapid_pass_through_accounts:
            boost += 0.20
        for cluster in connectivity.shared_identifier_clusters:
            if acc in cluster:
                boost += 0.25
                break

        final_score = min(1.0, max(0.0, score + boost))
        calibrated_scores[acc] = round(final_score, 4)

    # 5. Extract Explainable Flagged Subgraphs
    flagged_subgraphs: list[FlaggedSubgraph] = []
    subgraph_counter = 1

    # (a) Flag circular transaction loops
    for i, cycle in enumerate(circular_paths):
        cycle_unique_accs = list(dict.fromkeys(cycle.cycle_accounts))
        avg_score = sum(calibrated_scores[a] for a in cycle_unique_accs) / len(cycle_unique_accs)

        flagged_subgraphs.append(
            FlaggedSubgraph(
                subgraph_id=f"subgraph_circle_{i + 1}",
                pattern_type=PatternType.CIRCULAR_FLOW,
                status=InvestigationStatus.REQUIRES_INVESTIGATION,
                anomaly_score=round(avg_score, 4),
                involved_accounts=cycle_unique_accs,
                involved_transactions=cycle.transaction_ids,
                explanation=(
                    f"Suspicious pattern detected: Directed circular transaction loop of length {cycle.cycle_length} "
                    f"involving accounts {cycle_unique_accs}. Total closed flow of ${cycle.total_volume:,.2f} USD "
                    "with bottleneck flow of ${cycle.min_amount:,.2f} USD indicates potential round-tripping or layering. "
                    "Requires investigation by compliance officer."
                ),
                investigator_action="Verify legitimate commercial purpose of mutual transfers and inspect contractual invoices.",
            )
        )
        subgraph_counter += 1

    # (b) Flag high fan-out (Structuring / Smurfing)
    for source_acc in connectivity.high_fan_out_accounts:
        targets = list(tx_by_account.successors(source_acc)) if tx_by_account.has_node(source_acc) else []
        related_tx_ids = []
        for t in targets:
            data = tx_by_account.get_edge_data(source_acc, t)
            if data:
                related_tx_ids.extend(data.get("transaction_ids", []))

        flagged_subgraphs.append(
            FlaggedSubgraph(
                subgraph_id=f"subgraph_fanout_{subgraph_counter}",
                pattern_type=PatternType.STRUCTURING_FAN_OUT,
                status=InvestigationStatus.REQUIRES_INVESTIGATION,
                anomaly_score=round(calibrated_scores[source_acc], 4),
                involved_accounts=[source_acc] + targets,
                involved_transactions=related_tx_ids,
                explanation=(
                    f"Suspicious pattern detected: Account '{source_acc}' exhibits unusually high fund dispersion "
                    f"(out-degree = {len(targets)} counterparties). Pattern matches fan-out structuring/smurfing behavior. "
                    "Requires investigation."
                ),
                investigator_action="Examine transaction velocity, analyze counterparty relationships, and verify ultimate source of wealth.",
            )
        )
        subgraph_counter += 1

    # (c) Flag shared identifier syndicates
    for cluster in connectivity.shared_identifier_clusters:
        avg_score = sum(calibrated_scores[a] for a in cluster) / len(cluster)
        flagged_subgraphs.append(
            FlaggedSubgraph(
                subgraph_id=f"subgraph_shared_id_{subgraph_counter}",
                pattern_type=PatternType.SHARED_IDENTIFIER_RING,
                status=InvestigationStatus.SUSPICIOUS_PATTERN_DETECTED,
                anomaly_score=round(avg_score, 4),
                involved_accounts=cluster,
                involved_transactions=[],
                explanation=(
                    f"Suspicious pattern detected: Accounts {cluster} share identical hardware device IDs, "
                    "IP addresses, or phone numbers. Potential multi-accounting or synthetic identity syndicate. "
                    "Requires investigation."
                ),
                investigator_action="Initiate device fingerprint verification and compare KYC identity documents across cluster members.",
            )
        )
        subgraph_counter += 1

    # (d) Flag rapid pass-through accounts
    for acc in connectivity.rapid_pass_through_accounts:
        # Avoid duplicating if already in circular flow
        if acc not in cycle_accounts:
            flagged_subgraphs.append(
                FlaggedSubgraph(
                    subgraph_id=f"subgraph_passthrough_{subgraph_counter}",
                    pattern_type=PatternType.RAPID_PASS_THROUGH,
                    status=InvestigationStatus.REQUIRES_INVESTIGATION,
                    anomaly_score=round(calibrated_scores[acc], 4),
                    involved_accounts=[acc],
                    involved_transactions=[],
                    explanation=(
                        f"Suspicious pattern detected: Account '{acc}' shows near-complete pass-through behavior "
                        "with negligible fund retention. Funds are transferred out shortly after receipt. "
                        "Requires investigation."
                    ),
                    investigator_action="Review holding period, verify economic justification for intermediary transit, and review beneficiary details.",
                )
            )
            subgraph_counter += 1

    validation = ValidationResult(passed=True, issues=[])

    return TransactionAnalysisResponse(
        total_accounts=len(network.nodes),
        total_transactions=len(network.transactions),
        circular_patterns=circular_paths,
        connectivity_analysis=connectivity,
        flagged_subgraphs=flagged_subgraphs,
        account_anomaly_scores=calibrated_scores,
        validation=validation,
        provenance=request.provenance,
    )
