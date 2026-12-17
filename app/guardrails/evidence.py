"""Deterministic Evidence Guardrail: Numerical Claims Must Have Source/Page Citations.

Audits document intelligence outputs to ensure extracted facts, ratios, and figures
are grounded in verifiable document passages with valid page numbers.
"""

from typing import Any
from app.schemas.base import EvidenceRef, GuardrailAction, Severity, ValidationIssue, ValidationResult


def validate_claim_evidence(
    claim_name: str,
    claim_value: Any,
    evidence: EvidenceRef | None,
    require_quote: bool = False,
) -> ValidationResult:
    """Validate that a specific numerical claim is backed by a valid document citation.

    Parameters:
    -----------
    claim_name : str
        The financial metric or claim (e.g. 'total_revenue_2023', 'operating_margin').
    claim_value : Any
        The extracted numerical value.
    evidence : EvidenceRef | None
        Citation pointer containing document_id, page, and optional quote.
    require_quote : bool
        If True, flags cases where an exact verbatim quote is missing.

    Returns:
    --------
    ValidationResult
        PASS, FLAG, or BLOCK based on provenance completeness.
    """
    details: dict[str, Any] = {
        "claim_name": claim_name,
        "claim_value": str(claim_value),
    }

    if evidence is None:
        return ValidationResult(
            passed=False,
            action=GuardrailAction.BLOCK,
            issues=[
                ValidationIssue(
                    rule="missing_evidence_citation",
                    severity=Severity.ERROR,
                    message=f"Numerical claim '{claim_name}' ({claim_value}) has no document evidence reference.",
                )
            ],
            details=details,
        )

    details["document_id"] = evidence.document_id
    details["page"] = evidence.page if evidence.page is not None else 0
    if evidence.quote:
        details["quote"] = evidence.quote

    issues: list[ValidationIssue] = []

    # Check non-empty document_id
    if not evidence.document_id or not evidence.document_id.strip():
        issues.append(
            ValidationIssue(
                rule="invalid_document_id",
                severity=Severity.ERROR,
                message=f"Evidence for claim '{claim_name}' contains an empty document_id.",
            )
        )

    # Check page number >= 1
    if evidence.page is None or evidence.page < 1:
        issues.append(
            ValidationIssue(
                rule="missing_or_invalid_page_number",
                severity=Severity.ERROR,
                message=(
                    f"Evidence for claim '{claim_name}' is missing a valid page number "
                    f"(found page={evidence.page}). Important numerical claims must specify page >= 1."
                ),
            )
        )

    # Hard violations -> BLOCK
    if any(i.severity == Severity.ERROR for i in issues):
        return ValidationResult(
            passed=False,
            action=GuardrailAction.BLOCK,
            issues=issues,
            details=details,
        )

    # Soft check: missing verbatim quote when requested
    if require_quote and (not evidence.quote or not evidence.quote.strip()):
        return ValidationResult(
            passed=True,
            action=GuardrailAction.FLAG,
            issues=[
                ValidationIssue(
                    rule="missing_verbatim_quote",
                    severity=Severity.WARNING,
                    message=f"Claim '{claim_name}' specifies source document and page, but lacks exact passage quote.",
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


def validate_batch_claims_evidence(
    claims: list[dict[str, Any]],
    require_quote: bool = False,
) -> ValidationResult:
    """Validate a batch of claims each containing keys 'claim_name', 'claim_value', and 'evidence'.

    If any claim is missing citation, the overall batch is BLOCKED.
    """
    all_issues: list[ValidationIssue] = []
    has_flags = False

    for item in claims:
        res = validate_claim_evidence(
            claim_name=item.get("claim_name", "unknown_metric"),
            claim_value=item.get("claim_value"),
            evidence=item.get("evidence"),
            require_quote=require_quote,
        )
        all_issues.extend(res.issues)
        if res.action == GuardrailAction.FLAG:
            has_flags = True

    errors = [i for i in all_issues if i.severity == Severity.ERROR]
    if errors:
        return ValidationResult(
            passed=False,
            action=GuardrailAction.BLOCK,
            issues=all_issues,
            details={"total_claims": len(claims), "failed_claims": len(errors)},
        )

    if has_flags:
        return ValidationResult(
            passed=True,
            action=GuardrailAction.FLAG,
            issues=all_issues,
            details={"total_claims": len(claims), "status": "flagged_for_quotes"},
        )

    return ValidationResult(
        passed=True,
        action=GuardrailAction.PASS,
        issues=[],
        details={"total_claims": len(claims)},
    )
