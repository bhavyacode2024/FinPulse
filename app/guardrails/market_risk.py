"""Deterministic Market Risk Guardrail: CVaR >= VaR.

Verifies coherent risk measure ordering without silently modifying simulated loss values.
Emits PASS, FLAG (for sub-basis-point numerical epsilon), or RERUN (stochastic sampling anomaly).
"""

import math
from app.schemas.base import GuardrailAction, Severity, ValidationIssue, ValidationResult


def validate_cvar_ge_var(
    var: float,
    cvar: float,
    epsilon: float = 1e-4,
    allow_rerun: bool = True,
) -> ValidationResult:
    """Validate that Conditional Value-at-Risk (CVaR) is greater than or equal to Value-at-Risk (VaR).

    Under standard positive loss conventions, the expected loss in the tail beyond the alpha
    quantile must be at least as severe as the quantile itself (CVaR >= VaR).

    Parameters:
    -----------
    var : float
        Value-at-Risk dollar loss threshold.
    cvar : float
        Conditional Value-at-Risk (Expected Shortfall) dollar loss.
    epsilon : float
        Numerical floating-point tolerance.
    allow_rerun : bool
        If True, returns action RERUN for stochastic retry; if False, returns BLOCK.

    Returns:
    --------
    ValidationResult
        Structured outcome with verdict PASS, FLAG, or RERUN/BLOCK.
    """
    # Guard against NaN / Inf
    if math.isnan(var) or math.isnan(cvar) or math.isinf(var) or math.isinf(cvar):
        return ValidationResult(
            passed=False,
            action=GuardrailAction.BLOCK,
            issues=[
                ValidationIssue(
                    rule="market_risk_nan_inf",
                    severity=Severity.ERROR,
                    message=f"VaR ({var}) or CVaR ({cvar}) contains non-finite numerical values.",
                )
            ],
            details={"var": str(var), "cvar": str(cvar)},
        )

    details = {
        "var": round(var, 4),
        "cvar": round(cvar, 4),
        "gap": round(cvar - var, 6),
    }

    # Clean pass: CVaR >= VaR
    if cvar >= var - epsilon:
        # Check if barely within epsilon but technically cvar < var
        if cvar < var:
            return ValidationResult(
                passed=True,
                action=GuardrailAction.FLAG,
                issues=[
                    ValidationIssue(
                        rule="cvar_var_epsilon_tolerance",
                        severity=Severity.WARNING,
                        message=(
                            f"CVaR (${cvar:,.2f}) is slightly below VaR (${var:,.2f}) by "
                            f"${var - cvar:.6f}, within numerical epsilon tolerance ({epsilon})."
                        ),
                    )
                ],
                details=details,
            )

        return ValidationResult(
            passed=True,
            action=GuardrailAction.PASS,
            issues=[],
            details=details,
        )

    # Incoherent risk measure: CVaR significantly below VaR
    action = GuardrailAction.RERUN if allow_rerun else GuardrailAction.BLOCK
    return ValidationResult(
        passed=False,
        action=action,
        issues=[
            ValidationIssue(
                rule="cvar_ge_var",
                severity=Severity.ERROR,
                message=(
                    f"Coherent risk measure violation: CVaR (${cvar:,.2f}) cannot be less than "
                    f"VaR (${var:,.2f}). Deficit = ${var - cvar:,.2f}. "
                    f"Action: {'Triggering simulation rerun with new seed' if allow_rerun else 'Execution blocked'}."
                ),
            )
        ],
        details=details,
    )
