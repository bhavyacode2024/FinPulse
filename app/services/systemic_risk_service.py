"""Service layer for FinPulse Systemic Risk assessments."""

from app.risk.systemic.debtrank import simulate_debtrank
from app.schemas.base import DataProvenance
from app.schemas.systemic_risk import (
    InitialShock,
    InstitutionNode,
    InterbankExposure,
    NetworkGraphData,
    SystemicRiskRequest,
    SystemicRiskResponse,
)


def get_prototype_5node_network() -> NetworkGraphData:
    """Returns a synthetic 5-node banking network fixture for testing and viva demonstration.

    DISCLAIMER: This topology is purely synthetic and does not represent actual banking institutions.
    """
    nodes = [
        InstitutionNode(
            id="bank_alpha",
            name="Alpha Commercial Bank",
            capital_buffer=100.0,
            total_assets=1200.0,
            tier="G-SIB",
        ),
        InstitutionNode(
            id="bank_beta",
            name="Beta Investment Bank",
            capital_buffer=80.0,
            total_assets=950.0,
            tier="G-SIB",
        ),
        InstitutionNode(
            id="bank_gamma",
            name="Gamma Regional Bank",
            capital_buffer=40.0,
            total_assets=450.0,
            tier="Regional",
        ),
        InstitutionNode(
            id="bank_delta",
            name="Delta Trust & Clearing",
            capital_buffer=50.0,
            total_assets=600.0,
            tier="D-SIB",
        ),
        InstitutionNode(
            id="bank_epsilon",
            name="Epsilon Merchant Bank",
            capital_buffer=30.0,
            total_assets=320.0,
            tier="Regional",
        ),
    ]

    # Bilateral exposures (A_ij: creditor_id lends to debtor_id)
    # Notice:
    # Alpha has 30M exposure to Beta (30/100 = 30% of Alpha's capital)
    # Beta has 25M exposure to Gamma (25/80 = 31.25% of Beta's capital)
    # Gamma has 35M exposure to Delta (35/40 = 87.5% of Gamma's capital)
    # Delta has 45M exposure to Alpha (45/50 = 90% of Delta's capital)
    # Epsilon has 20M exposure to Delta (20/30 = 66.7% of Epsilon's capital)
    # Beta has 15M exposure to Epsilon (15/80 = 18.75% of Beta's capital)
    edges = [
        InterbankExposure(creditor_id="bank_alpha", debtor_id="bank_beta", exposure_amount=30.0),
        InterbankExposure(creditor_id="bank_beta", debtor_id="bank_gamma", exposure_amount=25.0),
        InterbankExposure(creditor_id="bank_gamma", debtor_id="bank_delta", exposure_amount=35.0),
        InterbankExposure(creditor_id="bank_delta", debtor_id="bank_alpha", exposure_amount=45.0),
        InterbankExposure(creditor_id="bank_epsilon", debtor_id="bank_delta", exposure_amount=20.0),
        InterbankExposure(creditor_id="bank_beta", debtor_id="bank_epsilon", exposure_amount=15.0),
    ]

    return NetworkGraphData(nodes=nodes, edges=edges)


def run_systemic_risk_simulation(request: SystemicRiskRequest) -> SystemicRiskResponse:
    """Executes DebtRank systemic distress contagion propagation."""
    return simulate_debtrank(request)
