"""Deterministic Accounting Guardrail: Assets = Liabilities + Equity.

Verifies the fundamental balance sheet equation without silently altering or
correcting financial data. Returns structured verdicts (PASS, FLAG, BLOCK).
"""

import math
from app.schemas.base import GuardrailAction, Severity, ValidationIssue, ValidationResult


def validate_accounting_identity(
    assets: float,
    liabilities: float,
    equity: float,
    tolerance_pass: float = 0.001,  # 0.1% rounding tolerance
    tolerance_flag: float = 0.05,   # 5% warning tolerance
) -> ValidationResult:
    """Validate that Assets == Liabilities + Equity.

    Parameters:
    -----------
    assets : float
        Total reported assets.
    liabilities : float
        Total reported liabilities.
    equity : float
        Total reported stockholders'/shareholders' equity.
    tolerance_pass : float
        Relative difference threshold below which check passes cleanly (e.g. 0.1% rounding).
    tolerance_flag : float
        Relative difference threshold above which check is BLOCKED, otherwise FLAGGED.

    Returns:
    --------
    ValidationResult
        Structured outcome with verdict PASS, FLAG, or BLOCK.
    """
    # Guard against NaN / Inf
    for name, val in [("assets", assets), ("liabilities", liabilities), ("equity", equity)]:
        if math.isnan(val) or math.isinf(val):
            return ValidationResult(
                passed=False,
                action=GuardrailAction.BLOCK,
                issues=[
                    ValidationIssue(
                        rule="accounting_identity_nan_inf",
                        severity=Severity.ERROR,
                        message=f"Accounting variable '{name}' has invalid value: {val}.",
                    )
                ],
                details={"assets": str(assets), "liabilities": str(liabilities), "equity": str(equity)},
            )

    right_side = liabilities + equity
    abs_diff = abs(assets - right_side)
    scale = max(abs(assets), abs(right_side), 1.0)
    rel_diff = abs_diff / scale

    details = {
        "assets": round(assets, 4),
        "liabilities": round(liabilities, 4),
        "equity": round(equity, 4),
        "liabilities_plus_equity": round(right_side, 4),
        "absolute_discrepancy": round(abs_diff, 4),
        "relative_discrepancy_pct": round(rel_diff * 100.0, 4),
    }

    if rel_diff <= tolerance_pass:
        return ValidationResult(
            passed=True,
            action=GuardrailAction.PASS,
            issues=[],
            details=details,
        )

    if rel_diff <= tolerance_flag:
        return ValidationResult(
            passed=True,
            action=GuardrailAction.FLAG,
            issues=[
                ValidationIssue(
                    rule="accounting_identity_minor_discrepancy",
                    severity=Severity.WARNING,
                    message=(
                        f"Accounting identity minor discrepancy: Assets (${assets:,.2f}) != "
                        f"Liabilities + Equity (${right_side:,.2f}), discrepancy: ${abs_diff:,.2f} "
                        f"({rel_diff * 100.0:.2f}%). Requires review."
                    ),
                )
            ],
            details=details,
        )

    # Severe mismatch -> BLOCK
    return ValidationResult(
        passed=False,
        action=GuardrailAction.BLOCK,
        issues=[
            ValidationIssue(
                rule="accounting_identity_violation",
                severity=Severity.ERROR,
                message=(
                    f"Accounting identity violation: Assets (${assets:,.2f}) does not match "
                    f"Liabilities + Equity (${right_side:,.2f}). Mismatch of ${abs_diff:,.2f} "
                    f"({rel_diff * 100.0:.2f}%) exceeds allowed tolerance."
                ),
            )
        ],
        details=details,
    )
