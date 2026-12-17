"""Monte Carlo Market Risk Simulation Engine.

Implements high-throughput vectorized stochastic simulation for:
- Value-at-Risk (VaR)
- Conditional Value-at-Risk (CVaR / Expected Shortfall)
- Macroeconomic scenario stress shifts (interest rate shocks, volatility jumps, equity shocks)
- Circuit-breaker guardrail verification (CVaR >= VaR invariant)
- Structured error handling with automated re-sampling capabilities
"""

import time
import numpy as np

from app.schemas.base import Severity, ValidationIssue, ValidationResult
from app.schemas.market_risk import (
    MarketRiskParameters,
    MarketRiskSimulationResult,
)

TRADING_DAYS_PER_YEAR = 252.0


class MonteCarloSimulationError(Exception):
    """Raised when Monte Carlo simulation encounters an unrecoverable failure."""


def simulate_market_risk(params: MarketRiskParameters) -> MarketRiskSimulationResult:
    """Execute vectorized Monte Carlo simulation with macro stress parameters."""
    start_time = time.perf_counter()

    if params.random_seed is not None:
        rng = np.random.default_rng(params.random_seed)
    else:
        rng = np.random.default_rng()

    # 1. Macro Stress Adjustments
    stress = params.stress_scenario
    # Volatility shock
    effective_vol = params.base_annual_volatility * (1.0 + stress.vol_shock_pct / 100.0)
    effective_vol = max(effective_vol, 0.001)

    # Interest rate duration shift (Delta P / P = -Duration * Delta y)
    rate_shift_dec = stress.rate_shock_bps / 10_000.0
    duration_impact = -stress.asset_duration_years * rate_shift_dec

    # Time step in annual terms
    dt = params.time_horizon_days / TRADING_DAYS_PER_YEAR

    # Drift adjusted for duration shift and macro stress
    effective_drift = params.base_annual_drift + (duration_impact / max(dt, 1e-4))

    # 2. Vectorized Geometric Brownian Motion Paths
    # dS = S * (mu * dt + sigma * sqrt(dt) * Z)
    z = rng.standard_normal(params.num_simulations)
    log_returns = (effective_drift - 0.5 * (effective_vol ** 2)) * dt + (
        effective_vol * np.sqrt(dt) * z
    )

    # Apply direct equity / price level shock
    equity_multiplier = 1.0 + (stress.equity_shock_pct / 100.0)
    terminal_values = params.portfolio_value * equity_multiplier * np.exp(log_returns)

    # 3. Loss Distribution (Loss convention: Positive value indicates loss)
    losses = params.portfolio_value - terminal_values

    # Check for NaN or Inf
    if not np.all(np.isfinite(losses)):
        validation = ValidationResult(
            passed=False,
            issues=[
                ValidationIssue(
                    rule="numerical_sanity",
                    severity=Severity.ERROR,
                    message="Monte Carlo simulation generated non-finite (NaN or Inf) loss values.",
                )
            ],
        )
        elapsed_ms = (time.perf_counter() - start_time) * 1000.0
        return MarketRiskSimulationResult(
            portfolio_value=params.portfolio_value,
            confidence_level=params.confidence_level,
            time_horizon_days=params.time_horizon_days,
            num_simulations=params.num_simulations,
            var_amount=0.0,
            cvar_amount=0.0,
            var_percentage=0.0,
            cvar_percentage=0.0,
            expected_terminal_value=0.0,
            worst_case_loss=0.0,
            median_loss=0.0,
            effective_volatility=effective_vol,
            validation=validation,
            provenance=params.provenance,
            execution_time_ms=elapsed_ms,
        )

    # 4. VaR and CVaR Calculation
    # Empirical percentile at confidence level alpha
    alpha_pct = params.confidence_level * 100.0
    var_threshold = float(np.percentile(losses, alpha_pct))

    # Tail losses beyond or equal to VaR threshold
    tail_mask = losses >= var_threshold
    tail_losses = losses[tail_mask]

    if len(tail_losses) > 0:
        cvar_threshold = float(np.mean(tail_losses))
    else:
        cvar_threshold = var_threshold

    # Distribution summary metrics
    expected_terminal = float(np.mean(terminal_values))
    worst_loss = float(np.max(losses))
    median_loss = float(np.percentile(losses, 50.0))

    # 5. Deterministic Circuit-Breaker Guardrail
    validation_issues: list[ValidationIssue] = []
    # Invariant: CVaR >= VaR under loss convention
    # Allow 1e-4 float precision tolerance
    if cvar_threshold < (var_threshold - 1e-4):
        validation_issues.append(
            ValidationIssue(
                rule="risk_ordering",
                severity=Severity.ERROR,
                message=(
                    f"Risk ordering violation: CVaR (${cvar_threshold:,.2f}) is below "
                    f"VaR (${var_threshold:,.2f}) at {alpha_pct:.1f}% confidence level."
                ),
            )
        )

    is_valid = len(validation_issues) == 0
    validation = ValidationResult(passed=is_valid, issues=validation_issues)

    elapsed_ms = (time.perf_counter() - start_time) * 1000.0

    return MarketRiskSimulationResult(
        portfolio_value=params.portfolio_value,
        confidence_level=params.confidence_level,
        time_horizon_days=params.time_horizon_days,
        num_simulations=params.num_simulations,
        var_amount=round(var_threshold, 2),
        cvar_amount=round(cvar_threshold, 2),
        var_percentage=round((var_threshold / params.portfolio_value) * 100.0, 4),
        cvar_percentage=round((cvar_threshold / params.portfolio_value) * 100.0, 4),
        expected_terminal_value=round(expected_terminal, 2),
        worst_case_loss=round(worst_loss, 2),
        median_loss=round(median_loss, 2),
        effective_volatility=round(effective_vol, 4),
        validation=validation,
        provenance=params.provenance,
        execution_time_ms=round(elapsed_ms, 2),
    )


def simulate_market_risk_with_resample(
    params: MarketRiskParameters,
    max_retries: int = 3,
) -> MarketRiskSimulationResult:
    """Run simulation; if validation fails (e.g. simulation anomaly), retry with fresh paths."""
    result = simulate_market_risk(params)
    retries = 0

    while not result.validation.passed and retries < max_retries:
        retries += 1
        # Resample with perturbed seed or new random state
        new_seed = (params.random_seed + retries * 1001) if params.random_seed is not None else None
        resample_params = params.model_copy(update={"random_seed": new_seed})
        result = simulate_market_risk(resample_params)

    return result
