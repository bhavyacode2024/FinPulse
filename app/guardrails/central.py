"""FinPulse Central Validation Layer.

Unified entry point orchestrating all deterministic financial guardrails:
1. Accounting identity (Assets = Liabilities + Equity)
2. Market risk coherence (CVaR >= VaR)
3. Evidence groundedness (Source/page citations for numeric claims)
4. Network topological integrity (Referenced nodes and edges exist)
5. Model boundary checks (Probabilities and scores within valid bounds)
6. Schema conformance (Agent outputs satisfy strict Pydantic models)

Behavioral Verdicts:
- PASS: Clean execution; proceed without interruption.
- FLAG: Soft discrepancy or missing non-critical detail; proceed with human auditor flag.
- RERUN: Stochastic simulation anomaly; retry simulation with fresh seed or higher paths.
- BLOCK: Critical financial, topological, or structural violation; halt execution.
"""

from typing import Any, Type
from pydantic import BaseModel

from app.guardrails.accounting import validate_accounting_identity
from app.guardrails.evidence import validate_batch_claims_evidence, validate_claim_evidence
from app.guardrails.market_risk import validate_cvar_ge_var
from app.guardrails.model import (
    validate_bounded_score,
    validate_probability,
    validate_probability_distribution,
)
from app.guardrails.network import validate_network_references
from app.guardrails.schema import validate_pydantic_schema
from app.schemas.base import EvidenceRef, GuardrailAction, Severity, ValidationIssue, ValidationResult


class CentralGuardrailEngine:
    """Central engine executing and aggregating multi-domain financial guardrails."""

    @staticmethod
    def aggregate_verdicts(results: list[ValidationResult]) -> ValidationResult:
        """Combine multiple validation outcomes into an overall verdict.

        Hierarchy: BLOCK > RERUN > FLAG > PASS.
        """
        all_issues: list[ValidationIssue] = []
        combined_details: dict[str, Any] = {}

        has_block = False
        has_rerun = False
        has_flag = False

        for idx, res in enumerate(results):
            all_issues.extend(res.issues)
            combined_details[f"check_{idx + 1}_{res.action.value.lower()}"] = res.details

            if res.action == GuardrailAction.BLOCK:
                has_block = True
            elif res.action == GuardrailAction.RERUN:
                has_rerun = True
            elif res.action == GuardrailAction.FLAG:
                has_flag = True

        if has_block:
            return ValidationResult(
                passed=False,
                action=GuardrailAction.BLOCK,
                issues=all_issues,
                details=combined_details,
            )

        if has_rerun:
            return ValidationResult(
                passed=False,
                action=GuardrailAction.RERUN,
                issues=all_issues,
                details=combined_details,
            )

        if has_flag:
            return ValidationResult(
                passed=True,
                action=GuardrailAction.FLAG,
                issues=all_issues,
                details=combined_details,
            )

        return ValidationResult(
            passed=True,
            action=GuardrailAction.PASS,
            issues=[],
            details=combined_details,
        )

    # Convenience delegators:
    @classmethod
    def check_accounting(
        cls,
        assets: float,
        liabilities: float,
        equity: float,
        tolerance_pass: float = 0.001,
        tolerance_flag: float = 0.05,
    ) -> ValidationResult:
        return validate_accounting_identity(assets, liabilities, equity, tolerance_pass, tolerance_flag)

    @classmethod
    def check_market_risk(
        cls,
        var: float,
        cvar: float,
        epsilon: float = 1e-4,
        allow_rerun: bool = True,
    ) -> ValidationResult:
        return validate_cvar_ge_var(var, cvar, epsilon, allow_rerun)

    @classmethod
    def check_evidence(
        cls,
        claim_name: str,
        claim_value: Any,
        evidence: EvidenceRef | None,
        require_quote: bool = False,
    ) -> ValidationResult:
        return validate_claim_evidence(claim_name, claim_value, evidence, require_quote)

    @classmethod
    def check_batch_evidence(
        cls,
        claims: list[dict[str, Any]],
        require_quote: bool = False,
    ) -> ValidationResult:
        return validate_batch_claims_evidence(claims, require_quote)

    @classmethod
    def check_network(
        cls,
        defined_nodes: list[str],
        edges: list[tuple[str, str]],
        referenced_nodes: list[str] | None = None,
        allow_self_loops: bool = False,
    ) -> ValidationResult:
        return validate_network_references(defined_nodes, edges, referenced_nodes, allow_self_loops)

    @classmethod
    def check_probability(
        cls,
        value: float,
        field_name: str = "probability",
        min_val: float = 0.0,
        max_val: float = 1.0,
    ) -> ValidationResult:
        return validate_probability(value, field_name, min_val, max_val)

    @classmethod
    def check_probability_distribution(
        cls,
        dist: dict[str, float],
        name: str = "sentiment_confidences",
        tolerance: float = 0.02,
    ) -> ValidationResult:
        return validate_probability_distribution(dist, name, tolerance)

    @classmethod
    def check_bounded_score(
        cls,
        score: float,
        min_bound: float,
        max_bound: float,
        field_name: str = "score",
    ) -> ValidationResult:
        return validate_bounded_score(score, min_bound, max_bound, field_name)

    @classmethod
    def check_schema(
        cls,
        payload: Any,
        schema_cls: Type[BaseModel],
        strict: bool = True,
    ) -> tuple[ValidationResult, BaseModel | None]:
        return validate_pydantic_schema(payload, schema_cls, strict)


# Global instance for app-wide use
central_guardrail = CentralGuardrailEngine()
