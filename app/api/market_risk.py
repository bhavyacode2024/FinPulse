"""FastAPI endpoints for Market Risk & Monte Carlo Stress Testing."""

from fastapi import APIRouter, HTTPException

from app.schemas.market_risk import (
    MarketRiskParameters,
    MarketRiskSimulationResult,
)
from app.services import market_risk_service
from app.services.market_ticker_service import MarketTickerFeed, get_market_ticker_feed

router = APIRouter(prefix="/risk/market", tags=["market_risk"])


@router.get("/ticker", response_model=MarketTickerFeed)
def get_live_market_ticker(refresh: bool = False) -> MarketTickerFeed:
    """Return cached or freshly fetched market indices, stocks, crypto, and financial news."""
    return get_market_ticker_feed(force_refresh=refresh)


@router.post("/simulate", response_model=MarketRiskSimulationResult)
def simulate_market_risk(params: MarketRiskParameters) -> MarketRiskSimulationResult:
    """Run Monte Carlo market risk simulation and return VaR, CVaR, and guardrail validation."""
    result = market_risk_service.run_market_risk_simulation(params)
    if not result.validation.passed:
        # If guardrail fails even after resampling, return structured error
        raise HTTPException(
            status_code=422,
            detail={
                "message": "Market risk simulation failed guardrail validation.",
                "issues": [issue.model_dump() for issue in result.validation.issues],
                "result": result.model_dump(),
            },
        )
    return result
