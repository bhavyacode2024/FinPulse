"""Unit and integration tests for the FinPulse Systemic Risk Engine (DebtRank).

Tests mathematical correctness, contagion cascade mechanics, default conditions,
Pydantic schema validations, and NetworkX graph generation.
"""

import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.risk.systemic.debtrank import (
    build_network_graph,
    compute_impact_matrix,
    simulate_debtrank,
    validate_network,
)
from app.schemas.base import DataProvenance, Severity
from app.schemas.systemic_risk import (
    InitialShock,
    InstitutionNode,
    InterbankExposure,
    NetworkGraphData,
    SystemicRiskRequest,
)
from app.services.systemic_risk_service import get_prototype_5node_network


@pytest.fixture
def synthetic_5node_network() -> NetworkGraphData:
    """Fixture providing a synthetic 5-institution interbank network.

    DISCLAIMER: Purely synthetic topology; does not represent actual banks.
    """
    return get_prototype_5node_network()


def test_network_graph_construction(synthetic_5node_network: NetworkGraphData):
    """Test NetworkX DiGraph creation with node attributes and weighted edges."""
    g = build_network_graph(synthetic_5node_network)

    assert len(g.nodes) == 5
    assert len(g.edges) == 6

    # Verify node attributes
    assert g.nodes["bank_alpha"]["capital_buffer"] == 100.0
    assert g.nodes["bank_alpha"]["name"] == "Alpha Commercial Bank"
    assert "economic_weight" in g.nodes["bank_alpha"]
    assert pytest.approx(sum(g.nodes[n]["economic_weight"] for n in g.nodes), 0.0001) == 1.0

    # Verify edge attributes and impact coefficient calculation
    # Alpha has 30M exposure to Beta (Alpha capital = 100) -> Lambda = 30/100 = 0.3
    assert g.has_edge("bank_alpha", "bank_beta")
    edge_data = g.get_edge_data("bank_alpha", "bank_beta")
    assert edge_data["exposure"] == 30.0
    assert pytest.approx(edge_data["impact_coefficient"], 0.001) == 0.3


def test_impact_matrix_computation(synthetic_5node_network: NetworkGraphData):
    """Test normalized impact matrix Lambda_ij = A_ij / E_i."""
    matrix = compute_impact_matrix(synthetic_5node_network)

    # Creditor Alpha (E=100) -> Debtor Beta (A=30) => 30/100 = 0.3
    assert matrix["bank_alpha"]["bank_beta"] == 0.3
    # Creditor Beta (E=80) -> Debtor Gamma (A=25) => 25/80 = 0.3125
    assert matrix["bank_beta"]["bank_gamma"] == 0.3125
    # Non-existent direct edge => 0.0
    assert matrix["bank_alpha"]["bank_gamma"] == 0.0


def test_self_exposure_forbidden():
    """Verify that self-exposure is strictly rejected by schema validation."""
    with pytest.raises(ValueError, match="Self-exposure is invalid"):
        InterbankExposure(creditor_id="bank_alpha", debtor_id="bank_alpha", exposure_amount=10.0)


def test_duplicate_nodes_rejected():
    """Verify that duplicate institution IDs are rejected by graph validator."""
    nodes = [
        InstitutionNode(id="bank_a", name="Bank A", capital_buffer=50.0),
        InstitutionNode(id="bank_a", name="Bank A Duplicate", capital_buffer=50.0),
    ]
    edges = []
    with pytest.raises(ValueError, match="Duplicate node IDs found"):
        NetworkGraphData(nodes=nodes, edges=edges)


def test_edge_references_invalid_node():
    """Verify that edges pointing to undefined nodes are rejected."""
    nodes = [
        InstitutionNode(id="bank_a", name="Bank A", capital_buffer=50.0),
        InstitutionNode(id="bank_b", name="Bank B", capital_buffer=50.0),
    ]
    edges = [
        InterbankExposure(creditor_id="bank_a", debtor_id="non_existent", exposure_amount=10.0)
    ]
    with pytest.raises(ValueError, match="does not exist in node definitions"):
        NetworkGraphData(nodes=nodes, edges=edges)


def test_single_shock_propagation_deterministic(synthetic_5node_network: NetworkGraphData):
    """Test single initial shock propagation and verify mathematically expected values.

    Initial shock: 100% default of bank_beta (h_beta(0) = 1.0).
    Creditors to bank_beta:
    - bank_alpha: exposure 30, capital 100 -> Lambda = 0.3.
      In round 1, bank_alpha should absorb 0.3 distress (loss = $30M).
    - Other nodes have no direct exposure to Beta.
    In round 2: bank_alpha's new distress is 0.3. Delta is 0.3.
    Delta has exposure to Alpha of 45M (Delta cap = 50 -> Lambda = 45/50 = 0.9).
    In round 2, Delta absorbs 0.9 * 0.3 = 0.27 distress!
    """
    request = SystemicRiskRequest(
        network=synthetic_5node_network,
        shock=InitialShock(shocked_node_id="bank_beta", shock_magnitude=1.0),
        provenance=DataProvenance.PROTOTYPE,
    )

    response = simulate_debtrank(request)

    assert response.provenance == DataProvenance.PROTOTYPE
    assert response.metrics.initial_shocked_node == "bank_beta"
    assert response.metrics.initial_shock_magnitude == 1.0

    # Beta defaults in round 0
    assert response.final_distress["bank_beta"] == 1.0
    assert "bank_beta" in response.metrics.defaulted_nodes

    # Alpha absorbs 0.3 distress from Beta
    assert response.final_distress["bank_alpha"] >= 0.3
    assert response.final_losses["bank_alpha"] >= 30.0

    # Multi-round cascade: Delta was affected through Alpha
    assert response.final_distress["bank_delta"] > 0.0

    # SVI must be strictly positive and bounded in [0, 1]
    assert 0.0 < response.metrics.systemic_vulnerability_index <= 1.0
    assert 0.0 < response.metrics.total_debtrank <= 1.0

    # Total loss should match sum of individual final losses
    sum_individual = sum(response.final_losses.values())
    assert pytest.approx(response.metrics.total_network_loss, 0.01) == sum_individual


def test_secondary_insolvency_cascade():
    """Construct a clean 3-node chain where A -> B -> C and verify secondary insolvency (h >= 1.0).

    Node 1 (Alpha): Capital = 20M
    Node 2 (Beta): Capital = 10M
    Node 3 (Gamma): Capital = 50M

    Exposures:
    Beta lends 15M to Alpha (15/10 = 1.5 -> Beta's capital is wiped out if Alpha defaults!).
    Gamma lends 20M to Beta (20/50 = 0.4 -> Gamma absorbs 0.4 distress when Beta defaults).

    Initial shock: Alpha defaults completely (h_alpha(0) = 1.0).
    Round 1: Beta suffers 1.5 * 1.0 = 1.5 -> capped at 1.0! Beta becomes insolvent (Secondary Default).
    Round 2: Gamma receives Beta's delta (1.0) -> Gamma distress = 0.4 * 1.0 = 0.4.
    Blast radius must be 1 (Beta defaulted secondarily).
    """
    chain_nodes = [
        InstitutionNode(id="alpha", name="Alpha Bank", capital_buffer=20.0),
        InstitutionNode(id="beta", name="Beta Bank", capital_buffer=10.0),
        InstitutionNode(id="gamma", name="Gamma Bank", capital_buffer=50.0),
    ]
    chain_edges = [
        # Beta is creditor to Alpha (A_beta,alpha = 15)
        InterbankExposure(creditor_id="beta", debtor_id="alpha", exposure_amount=15.0),
        # Gamma is creditor to Beta (A_gamma,beta = 20)
        InterbankExposure(creditor_id="gamma", debtor_id="beta", exposure_amount=20.0),
    ]
    net = NetworkGraphData(nodes=chain_nodes, edges=chain_edges)

    req = SystemicRiskRequest(
        network=net,
        shock=InitialShock(shocked_node_id="alpha", shock_magnitude=1.0),
    )

    res = simulate_debtrank(req)

    # Alpha defaulted at round 0
    assert res.final_distress["alpha"] == 1.0

    # Beta defaulted at round 1 (secondary default)
    assert res.final_distress["beta"] == 1.0
    assert "beta" in res.metrics.defaulted_nodes
    assert res.metrics.blast_radius == 1
    assert res.metrics.total_default_count == 2

    # Gamma absorbed 0.4 distress at round 2
    assert pytest.approx(res.final_distress["gamma"], 0.0001) == 0.4
    assert pytest.approx(res.final_losses["gamma"], 0.01) == 20.0  # 0.4 * 50 = 20

    # Verify rounds trace
    assert len(res.rounds) >= 3  # Round 0, Round 1, Round 2
    assert "beta" in res.rounds[1].newly_defaulted_nodes
    assert "gamma" in res.rounds[2].newly_affected_nodes


def test_partial_shock_does_not_trigger_default():
    """Verify that a small mild shock transmits distress proportionally without causing insolvency."""
    nodes = [
        InstitutionNode(id="b1", name="Bank 1", capital_buffer=100.0),
        InstitutionNode(id="b2", name="Bank 2", capital_buffer=100.0),
    ]
    edges = [
        InterbankExposure(creditor_id="b2", debtor_id="b1", exposure_amount=20.0),
    ]
    net = NetworkGraphData(nodes=nodes, edges=edges)

    # 10% shock to b1
    req = SystemicRiskRequest(
        network=net,
        shock=InitialShock(shocked_node_id="b1", shock_magnitude=0.10),
    )
    res = simulate_debtrank(req)

    assert res.final_distress["b1"] == 0.10
    # b2 absorbs (20/100) * 0.10 = 0.02
    assert pytest.approx(res.final_distress["b2"], 0.0001) == 0.02
    assert len(res.metrics.defaulted_nodes) == 0
    assert res.metrics.blast_radius == 0


def test_api_systemic_simulate(synthetic_5node_network: NetworkGraphData):
    """Test POST /risk/systemic/simulate FastAPI endpoint."""
    client = TestClient(app)

    payload = {
        "network": synthetic_5node_network.model_dump(),
        "shock": {
            "shocked_node_id": "bank_gamma",
            "shock_magnitude": 0.8,
            "description": "Liquidity stress test",
        },
        "provenance": "synthetic",
    }

    response = client.post("/risk/systemic/simulate", json=payload)
    assert response.status_code == 200
    data = response.json()

    assert data["provenance"] == "synthetic"
    assert data["metrics"]["initial_shocked_node"] == "bank_gamma"
    assert data["metrics"]["initial_shock_magnitude"] == 0.8
    assert "rounds" in data
    assert len(data["rounds"]) >= 1
    assert "impact_matrix" in data


def test_api_prototype_network():
    """Test GET /risk/systemic/prototype-network endpoint."""
    client = TestClient(app)
    response = client.get("/risk/systemic/prototype-network")
    assert response.status_code == 200
    data = response.json()

    assert len(data["nodes"]) == 5
    assert len(data["edges"]) == 6
    node_ids = {n["id"] for n in data["nodes"]}
    assert "bank_alpha" in node_ids
    assert "bank_epsilon" in node_ids


def test_invalid_shock_node_rejected():
    """Verify that an invalid shock node yields a 422 error."""
    client = TestClient(app)
    net = get_prototype_5node_network()

    payload = {
        "network": net.model_dump(),
        "shock": {
            "shocked_node_id": "unknown_bank",
            "shock_magnitude": 1.0,
        },
    }

    response = client.post("/risk/systemic/simulate", json=payload)
    assert response.status_code == 422
