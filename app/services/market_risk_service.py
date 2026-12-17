"""Service layer for Market Risk simulations & Kupiec POF VaR Backtesting."""

import math
import numpy as np

from app.risk.market.monte_carlo import (
    simulate_market_risk_with_resample,
)
from app.schemas.market_risk import (
    MarketRiskParameters,
    MarketRiskSimulationResult,
    VaRBacktestResult,
)


def run_market_risk_simulation(params: MarketRiskParameters) -> MarketRiskSimulationResult:
    """Executes Monte Carlo simulation with automatic guardrail validation and resampling."""
    return simulate_market_risk_with_resample(params)


def _chi2_df1_sf(x: float) -> float:
    """Survival function (1 - CDF) of Chi-Square(df=1) using math.erfc."""
    if x <= 0.0:
        return 1.0
    return float(math.erfc(math.sqrt(x / 2.0)))


def run_var_backtest(
    sim_result: MarketRiskSimulationResult,
    num_days: int = 250,
    regime_vol_multiplier: float = 1.0,
    seed: int = 101,
) -> VaRBacktestResult:
    """Runs a 250-day Basel / Kupiec Proportion of Failures (POF) backtest against the VaR threshold.

    Args:
        sim_result: The Monte Carlo simulation result containing VaR threshold and volatility.
        num_days: Number of out-of-sample trading days (Basel standard = 250).
        regime_vol_multiplier: Multiplier on realized volatility in the out-of-sample window
            (1.0 = well-calibrated regime, >1.2 = unmodeled volatility spike / regime shift).
        seed: Deterministic random seed.
    """
    rng = np.random.default_rng(seed)
    dt = sim_result.time_horizon_days / 252.0
    sigma_period = sim_result.effective_volatility * math.sqrt(dt) * regime_vol_multiplier
    mu_period = 0.05 * dt

    # Simulate out-of-sample realized P&L losses (positive = loss)
    returns = rng.normal(loc=mu_period, scale=sigma_period, size=num_days)
    daily_losses = -sim_result.portfolio_value * returns

    var_threshold = sim_result.var_amount
    exceedances = int(np.sum(daily_losses > var_threshold))
    p_expected = 1.0 - sim_result.confidence_level
    expected_exceedances = p_expected * num_days
    p_hat = exceedances / num_days

    # Kupiec POF likelihood ratio statistic:
    # LR_POF = -2 * ln( ((1-p)^(T-x) * p^x) / ((1-p_hat)^(T-x) * p_hat^x) )
    if exceedances == 0:
        num_log = num_days * math.log(max(1.0 - p_expected, 1e-12))
        den_log = 0.0
        lr_pof = max(0.0, -2.0 * (num_log - den_log))
    elif exceedances == num_days:
        num_log = num_days * math.log(max(p_expected, 1e-12))
        den_log = 0.0
        lr_pof = max(0.0, -2.0 * (num_log - den_log))
    else:
        num_log = (num_days - exceedances) * math.log(max(1.0 - p_expected, 1e-12)) + exceedances * math.log(
            max(p_expected, 1e-12)
        )
        den_log = (num_days - exceedances) * math.log(max(1.0 - p_hat, 1e-12)) + exceedances * math.log(
            max(p_hat, 1e-12)
        )
        lr_pof = max(0.0, -2.0 * (num_log - den_log))

    p_val = _chi2_df1_sf(lr_pof)
    # Scale exceptions to equivalent 99% 250-day Basel traffic light thresholds (expected = 2.5)
    scale_factor = 2.5 / max(expected_exceedances, 0.25)
    scaled_exceptions = exceedances * scale_factor
    if scaled_exceptions <= 4.4:
        basel_zone = "Green"
    elif scaled_exceptions <= 9.4:
        basel_zone = "Yellow"
    else:
        basel_zone = "Red"

    return VaRBacktestResult(
        num_days=num_days,
        confidence_level=sim_result.confidence_level,
        var_threshold=round(float(var_threshold), 2),
        expected_exceedances=round(float(expected_exceedances), 2),
        actual_exceedances=exceedances,
        exceedance_rate=round(float(p_hat), 4),
        kupiec_lr_stat=round(float(lr_pof), 4),
        p_value=round(float(p_val), 4),
        model_accepted=bool(p_val >= 0.05),
        basel_zone=basel_zone,
        daily_losses=[round(float(x), 2) for x in daily_losses],
    )
