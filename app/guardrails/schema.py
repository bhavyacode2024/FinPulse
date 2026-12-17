"""Deterministic Schema Guardrail: All Agent Outputs Must Satisfy Pydantic Schemas.

Validates that agent outputs, structured responses, and intermediate tool results
strictly satisfy target Pydantic models with zero unknown or missing fields.
"""

from typing import Any, Type
from pydantic import BaseModel, ValidationError

from app.schemas.base import GuardrailAction, Severity, ValidationIssue, ValidationResult


def validate_pydantic_schema(
    payload: Any,
    schema_cls: Type[BaseModel],
    strict: bool = True,
) -> tuple[ValidationResult, BaseModel | None]:
    """Validate that payload parses into schema_cls without silent data loss or coercion.

    Parameters:
    -----------
    payload : Any
        Dict, object, or existing BaseModel instance.
    schema_cls : Type[BaseModel]
        Expected Pydantic model class.
    strict : bool
        Whether to enforce strict validation mode.

    Returns:
    --------
    tuple[ValidationResult, BaseModel | None]
        Structured validation outcome and instantiated Pydantic object if valid.
    """
    if isinstance(payload, schema_cls):
        return (
            ValidationResult(
                passed=True,
                action=GuardrailAction.PASS,
                issues=[],
                details={"schema": schema_cls.__name__, "status": "already_instance"},
            ),
            payload,
        )

    if not isinstance(payload, dict):
        return (
            ValidationResult(
                passed=False,
                action=GuardrailAction.BLOCK,
                issues=[
                    ValidationIssue(
                        rule="schema_type_mismatch",
                        severity=Severity.ERROR,
                        message=f"Expected dictionary payload for {schema_cls.__name__}, got {type(payload).__name__}.",
                    )
                ],
                details={"schema": schema_cls.__name__},
            ),
            None,
        )

    try:
        instance = schema_cls.model_validate(payload, strict=strict)
        return (
            ValidationResult(
                passed=True,
                action=GuardrailAction.PASS,
                issues=[],
                details={"schema": schema_cls.__name__, "status": "validated_successfully"},
            ),
            instance,
        )
    except ValidationError as e:
        issues: list[ValidationIssue] = []
        for err in e.errors():
            loc = ".".join(str(x) for x in err.get("loc", []))
            msg = err.get("msg", "Unknown error")
            err_type = err.get("type", "value_error")
            issues.append(
                ValidationIssue(
                    rule=f"schema_validation_{err_type}",
                    severity=Severity.ERROR,
                    message=f"Field '{loc}' in {schema_cls.__name__} failed validation: {msg}",
                )
            )

        return (
            ValidationResult(
                passed=False,
                action=GuardrailAction.BLOCK,
                issues=issues,
                details={
                    "schema": schema_cls.__name__,
                    "error_count": len(issues),
                },
            ),
            None,
        )
