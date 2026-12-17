"""FastAPI endpoints for Systemic Risk & DebtRank Contagion Analysis."""

from fastapi import APIRouter, HTTPException

from app.schemas.systemic_risk import (
    NetworkGraphData,
    SystemicRiskRequest,
    SystemicRiskResponse,
)
from app.services import systemic_risk_service

router = APIRouter(prefix="/risk/systemic", tags=["systemic_risk"])


@router.post("/simulate", response_model=SystemicRiskResponse)
def simulate_systemic_contagion(request: SystemicRiskRequest) -> SystemicRiskResponse:
    """Run DebtRank interbank distress propagation simulation.

    Traces multi-round distress cascades, identifies secondary bank defaults,
    and computes the Systemic Vulnerability Index (SVI).
    """
    try:
        response = systemic_risk_service.run_systemic_risk_simulation(request)
        return response
    except ValueError as e:
        raise HTTPException(
            status_code=422,
            detail={"message": str(e)},
        )
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail={"message": f"Simulation failure: {str(e)}"},
        )


@router.get("/prototype-network", response_model=NetworkGraphData)
def get_prototype_network() -> NetworkGraphData:
    """Get the synthetic 5-node banking network for prototyping and demonstration.

    DISCLAIMER: Purely synthetic topology; does not represent real banks.
    """
    return systemic_risk_service.get_prototype_5node_network()
