"""Unit tests for the Market Risk & Monte Carlo Stress Simulator (Phase 5).

Verifies:
1. VaR and CVaR calculations on simulated portfolios
2. Invariant: CVaR >= VaR under the loss convention
3. Confidence level sensitivity (e.g. 99% VaR > 95% VaR)
4. Deterministic random seed reproducibility
5. Macroeconomic stress shifts (rate shock, volatility jump, equity shock)
6. Structured validation error handling and resampling
7. FastAPI endpoint /risk/market/simulate
"""

import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.risk.market.monte_carlo import (
    simulate_market_risk,
    simulate_market_risk_with_resample,
)
from app.schemas.base import DataProvenance
from app.schemas.market_risk import (
    MacroScenario,
    MarketRiskParameters,
    MarketRiskSimulationResult,
)


# ---------- 1. Basic Calculation and Risk Ordering (CVaR >= VaR) ----------

def test_var_and_cvar_calculation_and_ordering():
    params = MarketRiskParameters(
        portfolio_value=100_000_000.0,
        confidence_level=0.99,
        time_horizon_days=1,
        num_simulations=50_000,
        base_annual_volatility=0.20,
        random_seed=42,
    )
    result = simulate_market_risk(params)

    assert result.portfolio_value == 100_000_000.0
    assert result.confidence_level == 0.99
    assert result.var_amount > 0.0
    assert result.cvar_amount > 0.0

    # Invariant: Tail conditional loss must be greater than or equal to threshold loss
    assert result.cvar_amount >= result.var_amount
    assert result.cvar_percentage >= result.var_percentage
    assert result.validation.passed is True
    assert len(result.validation.issues) == 0


# ---------- 2. Confidence Level Sensitivity ----------

def test_confidence_level_ordering():
    # Under identical seed, 99% VaR must exceed 95% VaR
    params_95 = MarketRiskParameters(
        portfolio_value=50_000_000.0,
        confidence_level=0.95,
        num_simulations=50_000,
        random_seed=123,
    )
    params_99 = MarketRiskParameters(
        portfolio_value=50_000_000.0,
        confidence_level=0.99,
        num_simulations=50_000,
        random_seed=123,
    )

    res_95 = simulate_market_risk(params_95)
    res_99 = simulate_market_risk(params_99)

    assert res_99.var_amount > res_95.var_amount
    assert res_99.cvar_amount > res_95.cvar_amount


# ---------- 3. Deterministic Random Seed Reproducibility ----------

def test_deterministic_random_seed():
    params1 = MarketRiskParameters(
        portfolio_value=250_000_000.0,
        confidence_level=0.99,
        num_simulations=30_000,
        random_seed=999,
    )
    params2 = MarketRiskParameters(
        portfolio_value=250_000_000.0,
        confidence_level=0.99,
        num_simulations=30_000,
        random_seed=999,
    )
    params_diff = MarketRiskParameters(
        portfolio_value=250_000_000.0,
        confidence_level=0.99,
        num_simulations=30_000,
        random_seed=1000,
    )

    res1 = simulate_market_risk(params1)
    res2 = simulate_market_risk(params2)
    res_diff = simulate_market_risk(params_diff)

    # Identical seed produces bitwise identical numeric metrics
    assert res1.var_amount == res2.var_amount
    assert res1.cvar_amount == res2.cvar_amount
    assert res1.expected_terminal_value == res2.expected_terminal_value

    # Different seed yields different results
    assert res1.var_amount != res_diff.var_amount


# ---------- 4. Macroeconomic Stress Scenarios ----------

def test_macro_stress_scenario_increases_tail_losses():
    baseline_params = MarketRiskParameters(
        portfolio_value=200_000_000.0,
        confidence_level=0.99,
        num_simulations=40_000,
        random_seed=42,
    )
    stressed_params = MarketRiskParameters(
        portfolio_value=200_000_000.0,
        confidence_level=0.99,
        num_simulations=40_000,
        stress_scenario=MacroScenario(
            rate_shock_bps=200.0,  # +200 bps
            vol_shock_pct=15.0,    # +15% volatility jump
            asset_duration_years=4.5,
        ),
        random_seed=42,
    )

    baseline = simulate_market_risk(baseline_params)
    stressed = simulate_market_risk(stressed_params)

    # Stressed market scenario must result in higher VaR and CVaR
    assert stressed.effective_volatility > baseline.effective_volatility
    assert stressed.var_amount > baseline.var_amount
    assert stressed.cvar_amount > baseline.cvar_amount
    assert stressed.cvar_amount >= stressed.var_amount


# ---------- 5. Guardrail Failure & Resampling Handling ----------

def test_guardrail_rejects_corrupted_cvar_below_var():
    from app.schemas.base import ValidationResult

    # Verify Pydantic model validator prevents CVaR < VaR from being constructed as a valid result
    with pytest.raises(ValueError, match="CVaR.*must not be below VaR"):
        MarketRiskSimulationResult(
            portfolio_value=100_000_000.0,
            confidence_level=0.99,
            time_horizon_days=1,
            num_simulations=10_000,
            var_amount=15_000_000.0,
            cvar_amount=10_000_000.0,  # Anomaly: CVaR < VaR
            var_percentage=15.0,
            cvar_percentage=10.0,
            expected_terminal_value=95_000_000.0,
            worst_case_loss=25_000_000.0,
            median_loss=500_000.0,
            effective_volatility=0.20,
            validation=ValidationResult(passed=True, issues=[]),
            provenance=DataProvenance.PROTOTYPE,
            execution_time_ms=12.5,
        )


def test_simulation_with_resample():
    params = MarketRiskParameters(
        portfolio_value=10_000_000.0,
        confidence_level=0.99,
        num_simulations=10_000,
        random_seed=77,
    )
    result = simulate_market_risk_with_resample(params, max_retries=2)
    assert result.validation.passed is True
    assert result.cvar_amount >= result.var_amount


# ---------- 6. FastAPI Endpoint ----------

def test_api_market_risk_simulate():
    client = TestClient(app)
    payload = {
        "portfolio_value": 250000000.0,
        "confidence_level": 0.99,
        "time_horizon_days": 1,
        "num_simulations": 25000,
        "stress_scenario": {
            "rate_shock_bps": 200.0,
            "vol_shock_pct": 15.0,
            "equity_shock_pct": 0.0,
            "asset_duration_years": 4.5
        },
        "random_seed": 42,
        "provenance": "prototype"
    }

    resp = client.post("/risk/market/simulate", json=payload)
    assert resp.status_code == 200
    data = resp.json()

    assert data["portfolio_value"] == 250000000.0
    assert data["confidence_level"] == 0.99
    assert data["var_amount"] > 0
    assert data["cvar_amount"] >= data["var_amount"]
    assert data["validation"]["passed"] is True
    assert data["provenance"] == "prototype"
    assert "execution_time_ms" in data


# ---------- 7. Kupiec POF VaR Backtesting & Basel Traffic-Light ----------

def test_kupiec_var_backtest_calibrated_vs_unmodeled_vol_spike():
    from app.services.market_risk_service import run_var_backtest

    params = MarketRiskParameters(
        portfolio_value=10_000_000.0,
        confidence_level=0.99,
        num_simulations=25_000,
        random_seed=42,
    )
    sim_res = simulate_market_risk(params)

    # 1.0x multiplier (calibrated out-of-sample regime): should pass Kupiec test in Green zone
    bt_cal = run_var_backtest(sim_res, num_days=250, regime_vol_multiplier=1.0, seed=101)
    assert bt_cal.num_days == 250
    assert bt_cal.expected_exceedances == pytest.approx(2.5)
    assert bt_cal.model_accepted is True
    assert bt_cal.basel_zone == "Green"

    # 1.8x multiplier (severe unmodeled volatility spike): should produce excess breaches and reject
    bt_spike = run_var_backtest(sim_res, num_days=250, regime_vol_multiplier=1.8, seed=101)
    assert bt_spike.actual_exceedances > bt_cal.actual_exceedances
    assert bt_spike.model_accepted is False
    assert bt_spike.basel_zone in ("Yellow", "Red")
