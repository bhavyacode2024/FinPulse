"""Deterministic Model Output Guardrail: Scores and Probabilities Inside Valid Ranges.

Audits model outputs across FinBERT sentiment, LightGBM credit default probabilities,
DebtRank distress fractions, and GraphSAGE anomaly scores.
"""

import math
from typing import Any
from app.schemas.base import GuardrailAction, Severity, ValidationIssue, ValidationResult


def validate_probability(
    value: float,
    field_name: str = "probability",
    min_val: float = 0.0,
    max_val: float = 1.0,
) -> ValidationResult:
    """Validate that a single probability or normalized score is within [min_val, max_val].

    Rejects non-finite numbers (NaN, Inf) and values outside boundaries.
    """
    if math.isnan(value) or math.isinf(value):
        return ValidationResult(
            passed=False,
            action=GuardrailAction.BLOCK,
            issues=[
                ValidationIssue(
                    rule="probability_non_finite",
                    severity=Severity.ERROR,
                    message=f"Model output '{field_name}' is non-finite ({value}).",
                )
            ],
            details={"field_name": field_name, "value": str(value)},
        )

    if value < min_val or value > max_val:
        return ValidationResult(
            passed=False,
            action=GuardrailAction.BLOCK,
            issues=[
                ValidationIssue(
                    rule="probability_out_of_bounds",
                    severity=Severity.ERROR,
                    message=(
                        f"Model output '{field_name}' ({value}) is outside valid range "
                        f"[{min_val}, {max_val}]."
                    ),
                )
            ],
            details={"field_name": field_name, "value": round(value, 6)},
        )

    return ValidationResult(
        passed=True,
        action=GuardrailAction.PASS,
        issues=[],
        details={"field_name": field_name, "value": round(value, 6)},
    )


def validate_probability_distribution(
    distribution: dict[str, float],
    name: str = "sentiment_confidences",
    sum_tolerance: float = 0.02,
    tolerance: float | None = None,
) -> ValidationResult:
    """Validate that a probability distribution (e.g. FinBERT sentiment classes) has valid probabilities and sums to ~1.0."""
    if tolerance is not None:
        sum_tolerance = tolerance

    issues: list[ValidationIssue] = []
    tot = 0.0


    for label, prob in distribution.items():
        sub_res = validate_probability(prob, field_name=f"{name}.{label}")
        if not sub_res.passed:
            issues.extend(sub_res.issues)
        tot += prob

    if any(i.severity == Severity.ERROR for i in issues):
        return ValidationResult(
            passed=False,
            action=GuardrailAction.BLOCK,
            issues=issues,
            details={"distribution": distribution, "sum": tot},
        )

    # Check sum of probabilities equals 1.0 within tolerance
    diff = abs(tot - 1.0)
    if diff > sum_tolerance:
        return ValidationResult(
            passed=True,
            action=GuardrailAction.FLAG,
            issues=[
                ValidationIssue(
                    rule="probability_distribution_sum",
                    severity=Severity.WARNING,
                    message=(
                        f"Probability distribution '{name}' sums to {tot:.4f} (diff = {diff:.4f}), "
                        f"exceeding sum tolerance of {sum_tolerance}."
                    ),
                )
            ],
            details={"distribution": distribution, "sum": round(tot, 4)},
        )

    return ValidationResult(
        passed=True,
        action=GuardrailAction.PASS,
        issues=[],
        details={"distribution": distribution, "sum": round(tot, 4)},
    )


def validate_bounded_score(
    score: float,
    min_bound: float,
    max_bound: float,
    field_name: str = "score",
) -> ValidationResult:
    """Validate that a model score (such as credit score in [300, 850]) is within bounds."""
    if math.isnan(score) or math.isinf(score):
        return ValidationResult(
            passed=False,
            action=GuardrailAction.BLOCK,
            issues=[
                ValidationIssue(
                    rule="score_non_finite",
                    severity=Severity.ERROR,
                    message=f"Model score '{field_name}' is non-finite ({score}).",
                )
            ],
            details={"field_name": field_name, "score": str(score)},
        )

    if score < min_bound or score > max_bound:
        return ValidationResult(
            passed=False,
            action=GuardrailAction.BLOCK,
            issues=[
                ValidationIssue(
                    rule="score_out_of_bounds",
                    severity=Severity.ERROR,
                    message=(
                        f"Model score '{field_name}' ({score}) is outside expected bounds "
                        f"[{min_bound}, {max_bound}]."
                    ),
                )
            ],
            details={"field_name": field_name, "score": score},
        )

    return ValidationResult(
        passed=True,
        action=GuardrailAction.PASS,
        issues=[],
        details={"field_name": field_name, "score": score},
    )
