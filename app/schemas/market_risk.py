"""Schemas for Market Risk & Monte Carlo Stress Simulation (Phase 5).

Implements the BlackRock Aladdin benchmark specifications from the FinPulse paper:
- Stochastic return/loss generation over N paths
- Forward-looking Parametric & Empirical Value-at-Risk (VaR)
- Tail Conditional Value-at-Risk (CVaR / Expected Shortfall)
- Macroeconomic scenario stress shifts (interest rate, volatility, equity shocks)
- Structured ValidationResult verifying risk ordering (CVaR >= VaR)
"""

from pydantic import Field, model_validator

from app.schemas.base import DataProvenance, FinPulseModel, ValidationResult


class MacroScenario(FinPulseModel):
    """Macroeconomic shock parameters for stress testing."""

    rate_shock_bps: float = Field(
        default=0.0,
        description="Interest rate shift in basis points (e.g. +200 bps = 200.0)",
    )
    vol_shock_pct: float = Field(
        default=0.0,
        ge=-50.0,
        le=500.0,
        description="Market volatility shift percentage (e.g. +15.0% = 15.0)",
    )
    equity_shock_pct: float = Field(
        default=0.0,
        ge=-100.0,
        le=200.0,
        description="Direct equity price shift percentage (e.g. -10.0% = -10.0)",
    )
    asset_duration_years: float = Field(
        default=4.5,
        ge=0.0,
        le=30.0,
        description="Effective portfolio duration for interest rate sensitivity",
    )


class MarketRiskParameters(FinPulseModel):
    """Input parameters for the Monte Carlo market risk simulator."""

    portfolio_value: float = Field(
        gt=0.0,
        description="Initial base portfolio value in currency units",
    )
    confidence_level: float = Field(
        default=0.99,
        gt=0.5,
        lt=1.0,
        description="Confidence level alpha (e.g. 0.95 or 0.99)",
    )
    time_horizon_days: int = Field(
        default=1,
        ge=1,
        le=365,
        description="Holding period in trading days (default 1-day)",
    )
    num_simulations: int = Field(
        default=100_000,
        ge=1_000,
        le=1_000_000,
        description="Number of simulated price trajectories (paths)",
    )
    base_annual_drift: float = Field(
        default=0.05,
        description="Unstressed annual expected return drift (mu)",
    )
    base_annual_volatility: float = Field(
        default=0.20,
        gt=0.001,
        le=2.0,
        description="Unstressed annualized volatility (sigma)",
    )
    stress_scenario: MacroScenario = Field(
        default_factory=MacroScenario,
        description="Macro scenario shifts",
    )
    random_seed: int | None = Field(
        default=None,
        description="Optional seed for deterministic reproducibility",
    )
    provenance: DataProvenance = Field(
        default=DataProvenance.REAL,
        description="Provenance of the portfolio data (real, synthetic, prototype)",
    )


class MarketRiskSimulationResult(FinPulseModel):
    """Output metrics of the Monte Carlo simulation."""

    portfolio_value: float
    confidence_level: float
    time_horizon_days: int
    num_simulations: int

    # Risk metrics in currency units (Loss convention: positive number represents monetary loss)
    var_amount: float = Field(
        description="Value-at-Risk at confidence level alpha (loss threshold)"
    )
    cvar_amount: float = Field(
        description="Conditional Value-at-Risk (expected loss given loss >= VaR)"
    )

    # Percentage metrics relative to portfolio value
    var_percentage: float = Field(
        description="VaR as a percentage of initial portfolio value"
    )
    cvar_percentage: float = Field(
        description="CVaR as a percentage of initial portfolio value"
    )

    # Distribution statistics
    expected_terminal_value: float = Field(
        description="Mean of simulated terminal portfolio values"
    )
    worst_case_loss: float = Field(
        description="Maximum simulated loss in the tail distribution"
    )
    median_loss: float = Field(
        description="Median (50th percentile) simulated loss"
    )
    effective_volatility: float = Field(
        description="Annualized volatility after stress scenario adjustment"
    )

    # Deterministic Guardrail Validation
    validation: ValidationResult
    provenance: DataProvenance
    execution_time_ms: float

    @model_validator(mode="after")
    def verify_loss_ordering(self):
        """Pydantic layer assertion verifying CVaR >= VaR under loss convention."""
        # Allow tiny float epsilon for extreme identical distribution cases
        if self.validation.passed and (self.cvar_amount < self.var_amount - 1e-4):
            raise ValueError(
                f"CVaR ({self.cvar_amount}) must not be below VaR ({self.var_amount}) under loss convention."
            )
        return self


class VaRBacktestResult(FinPulseModel):
    """Kupiec POF (Proportion of Failures) & Basel Traffic-Light VaR Backtest Result."""

    num_days: int = Field(default=250, description="Number of out-of-sample trading days evaluated")
    confidence_level: float
    var_threshold: float
    expected_exceedances: float
    actual_exceedances: int
    exceedance_rate: float
    kupiec_lr_stat: float = Field(description="Kupiec POF likelihood ratio statistic (Chi-square df=1)")
    p_value: float = Field(description="Chi-square(1) p-value for model calibration")
    model_accepted: bool = Field(description="True if p_value >= 0.05 (LR_POF <= 3.8415)")
    basel_zone: str = Field(description="Basel traffic-light zone: Green, Yellow, or Red")
    daily_losses: list[float] = Field(default_factory=list, description="Simulated out-of-sample daily losses")
