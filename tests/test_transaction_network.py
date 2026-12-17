"""Unit and integration tests for the FinPulse Transaction Network Analysis module.

Tests graph construction, circular transaction detection, suspicious connectivity,
GraphSAGE neural aggregation, compliance wording, and API endpoints.
"""

from datetime import datetime, timezone
import pytest
from fastapi.testclient import TestClient
import torch

from app.main import app
from app.risk.transaction.analyzer import analyze_transaction_network
from app.risk.transaction.connectivity import analyze_suspicious_connectivity
from app.risk.transaction.cycle_detector import detect_circular_transactions
from app.risk.transaction.graph_builder import (
    build_shared_identifier_graph,
    build_transaction_digraph,
    extract_node_feature_matrix,
)
from app.risk.transaction.graphsage import (
    GraphSAGEAnomalyScorer,
    GraphSAGEInterface,
    GraphSAGEModel,
    get_graphsage_scorer,
)
from app.risk.transaction.synthetic_data import generate_synthetic_transaction_dataset
from app.schemas.base import DataProvenance
from app.schemas.transaction_network import (
    AccountNode,
    InvestigationStatus,
    PatternType,
    SharedIdentifierLink,
    TransactionAnalysisRequest,
    TransactionEdge,
    TransactionGraphData,
)


@pytest.fixture
def synthetic_graph() -> TransactionGraphData:
    """Fixture providing the benchmark synthetic transaction network."""
    return generate_synthetic_transaction_dataset()


def test_graph_builder_digraph_and_shared_identifiers(synthetic_graph: TransactionGraphData):
    """Test directed transaction graph and shared identifier graph construction."""
    g_tx = build_transaction_digraph(synthetic_graph)
    g_shared = build_shared_identifier_graph(synthetic_graph)

    # 15 nodes in synthetic dataset
    assert len(g_tx.nodes) == 15
    assert g_tx.has_edge("ring_node_a", "ring_node_b")
    assert g_tx.get_edge_data("ring_node_a", "ring_node_b")["weight"] == 45000.0

    # Shared identifier graph should link syndicate_acc_x and syndicate_acc_y
    assert g_shared.has_edge("syndicate_acc_x", "syndicate_acc_y")
    edge_data = g_shared.get_edge_data("syndicate_acc_x", "syndicate_acc_y")
    assert "device_id" in edge_data["identifier_types"]
    assert "phone_number" in edge_data["identifier_types"]

    assert edge_data["identifier_value"] == "dev_compromised_99"


def test_node_feature_matrix_extraction(synthetic_graph: TransactionGraphData):
    """Test feature tensor shape and values for GraphSAGE input."""
    features_tensor, account_ids, adj_dict = extract_node_feature_matrix(synthetic_graph)

    assert isinstance(features_tensor, torch.Tensor)
    assert features_tensor.shape == (15, 8)
    assert len(account_ids) == 15
    assert "ring_node_a" in adj_dict
    # ring_node_a connects to ring_node_b and ring_node_c
    assert "ring_node_b" in adj_dict["ring_node_a"]
    assert "ring_node_c" in adj_dict["ring_node_a"]


def test_circular_transaction_detection(synthetic_graph: TransactionGraphData):
    """Verify detection of the closed 3-node circular transaction loop."""
    cycles = detect_circular_transactions(synthetic_graph, max_cycle_length=5)

    assert len(cycles) >= 1
    ring_cycle = next(
        (c for c in cycles if "ring_node_a" in c.cycle_accounts), None
    )
    assert ring_cycle is not None
    assert ring_cycle.cycle_length == 3
    assert set(ring_cycle.cycle_accounts) == {"ring_node_a", "ring_node_b", "ring_node_c"}
    assert ring_cycle.total_volume == 45000.0 + 44500.0 + 44000.0
    assert ring_cycle.min_amount == 44000.0
    assert len(ring_cycle.transaction_ids) == 3


def test_suspicious_connectivity_structuring_and_clusters(synthetic_graph: TransactionGraphData):
    """Verify structuring fan-out and shared hardware clusters."""
    connectivity = analyze_suspicious_connectivity(synthetic_graph, fan_out_threshold=4)

    # structurer_source sends to 5 mules
    assert "structurer_source" in connectivity.high_fan_out_accounts

    # syndicate accounts share device
    syndicate_found = False
    for cluster in connectivity.shared_identifier_clusters:
        if "syndicate_acc_x" in cluster and "syndicate_acc_y" in cluster:
            syndicate_found = True
            break
    assert syndicate_found, "Shared identifier syndicate not found in clusters"


def test_graphsage_architecture_and_interface(synthetic_graph: TransactionGraphData):
    """Verify GraphSAGE neural model layers, aggregation, normalization, and scoring."""
    scorer = get_graphsage_scorer()

    # Verify Protocol conformance
    assert isinstance(scorer, GraphSAGEInterface)

    # Embeddings
    embeddings = scorer.compute_node_embeddings(synthetic_graph)
    assert len(embeddings) == 15
    for acc, emb in embeddings.items():
        assert len(emb) == 8  # embedding_dim = 8
        emb_tensor = torch.tensor(emb)
        norm = torch.norm(emb_tensor).item()
        assert pytest.approx(norm, 0.01) == 1.0  # L2 normalized

    # Scores
    scores = scorer.compute_anomaly_scores(synthetic_graph)
    assert len(scores) == 15
    for acc, score in scores.items():
        assert 0.0 <= score <= 1.0


def test_compliance_wording_and_explainable_subgraphs(synthetic_graph: TransactionGraphData):
    """Verify that flagged subgraphs use compliance wording and never say 'confirmed fraud'."""
    req = TransactionAnalysisRequest(
        network=synthetic_graph,
        provenance=DataProvenance.SYNTHETIC,
    )
    res = analyze_transaction_network(req)

    assert len(res.flagged_subgraphs) >= 3

    for sg in res.flagged_subgraphs:
        # Check compliance status
        assert sg.status in (
            InvestigationStatus.REQUIRES_INVESTIGATION,
            InvestigationStatus.SUSPICIOUS_PATTERN_DETECTED,
        )
        assert sg.status.value != "confirmed fraud"

        # Check explanation text strictly avoids 'confirmed fraud'
        text_lower = (sg.explanation + " " + sg.investigator_action).lower()
        assert "confirmed fraud" not in text_lower
        assert "suspicious pattern detected" in text_lower or "requires investigation" in text_lower

    # Circular flow subgraph check
    circle_sg = next(
        (sg for sg in res.flagged_subgraphs if sg.pattern_type == PatternType.CIRCULAR_FLOW), None
    )
    assert circle_sg is not None
    assert "ring_node_a" in circle_sg.involved_accounts

    # Structuring subgraph check
    smurf_sg = next(
        (sg for sg in res.flagged_subgraphs if sg.pattern_type == PatternType.STRUCTURING_FAN_OUT),
        None,
    )
    assert smurf_sg is not None
    assert "structurer_source" in smurf_sg.involved_accounts

    # Anomaly scores: suspicious accounts should have elevated score compared to benign accounts
    assert res.account_anomaly_scores["structurer_source"] > res.account_anomaly_scores["benign_3"]
    assert res.account_anomaly_scores["ring_node_a"] > res.account_anomaly_scores["benign_1"]


def test_self_transaction_strictly_forbidden():
    """Verify schema rejects self-transactions."""
    base_time = datetime(2026, 10, 1, 10, 0, 0, tzinfo=timezone.utc)
    with pytest.raises(ValueError, match="Self-transaction forbidden"):
        TransactionEdge(
            transaction_id="tx_err",
            source_account_id="acc_1",
            target_account_id="acc_1",
            amount=500.0,
            timestamp=base_time,
        )


def test_api_transaction_analyze_endpoint(synthetic_graph: TransactionGraphData):
    """Test POST /risk/transaction/analyze FastAPI endpoint."""
    client = TestClient(app)

    payload = {
        "network": synthetic_graph.model_dump(mode="json"),
        "max_cycle_length": 5,
        "use_graphsage": True,
        "provenance": "synthetic",
    }

    response = client.post("/risk/transaction/analyze", json=payload)
    assert response.status_code == 200
    data = response.json()

    assert data["provenance"] == "synthetic"
    assert data["total_accounts"] == 15
    assert len(data["circular_patterns"]) >= 1
    assert len(data["flagged_subgraphs"]) >= 3
    assert "account_anomaly_scores" in data


def test_api_synthetic_dataset_endpoint():
    """Test GET /risk/transaction/synthetic-dataset endpoint."""
    client = TestClient(app)
    response = client.get("/risk/transaction/synthetic-dataset")
    assert response.status_code == 200
    data = response.json()

    assert len(data["nodes"]) == 15
    assert len(data["transactions"]) >= 10
    node_ids = {n["account_id"] for n in data["nodes"]}
    assert "ring_node_a" in node_ids
    assert "structurer_source" in node_ids
