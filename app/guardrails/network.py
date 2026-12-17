"""Deterministic Network Graph Guardrail: All Referenced Nodes and Edges Must Exist.

Ensures topological referential integrity for interbank networks (Phase 7)
and transaction networks (Phase 8).
"""

from typing import Iterable
from app.schemas.base import GuardrailAction, Severity, ValidationIssue, ValidationResult


def validate_network_references(
    defined_node_ids: Iterable[str],
    edges: list[tuple[str, str]],
    additional_referenced_nodes: list[str] | None = None,
    allow_self_loops: bool = False,
) -> ValidationResult:
    """Validate that every edge endpoint and auxiliary reference resolves to an existing node.

    Parameters:
    -----------
    defined_node_ids : Iterable[str]
        Set or list of declared node IDs in the network graph.
    edges : list[tuple[str, str]]
        List of directed or undirected edges as (source, target) or (creditor, debtor) pairs.
    additional_referenced_nodes : list[str] | None
        Other nodes referenced in simulation triggers, shock targets, or flags.
    allow_self_loops : bool
        Whether edges where source == target are permissible (defaults to False for financial flows).

    Returns:
    --------
    ValidationResult
        PASS, FLAG, or BLOCK based on referential integrity.
    """
    node_set = set(defined_node_ids)
    issues: list[ValidationIssue] = []

    if len(node_set) < 2:
        issues.append(
            ValidationIssue(
                rule="insufficient_nodes",
                severity=Severity.ERROR,
                message=f"Network must contain at least 2 distinct nodes (found {len(node_set)}).",
            )
        )

    # 1. Check all edge endpoints exist
    for idx, (src, dst) in enumerate(edges):
        if src not in node_set:
            issues.append(
                ValidationIssue(
                    rule="dangling_edge_source",
                    severity=Severity.ERROR,
                    message=f"Edge #{idx} references non-existent source node '{src}'.",
                )
            )
        if dst not in node_set:
            issues.append(
                ValidationIssue(
                    rule="dangling_edge_target",
                    severity=Severity.ERROR,
                    message=f"Edge #{idx} references non-existent target node '{dst}'.",
                )
            )
        if not allow_self_loops and src == dst:
            issues.append(
                ValidationIssue(
                    rule="illegal_self_loop",
                    severity=Severity.ERROR,
                    message=f"Illegal self-loop on node '{src}' is forbidden in financial network.",
                )
            )

    # 2. Check additional referenced nodes (e.g. shock targets, flagged subgraphs)
    if additional_referenced_nodes:
        for ref_node in additional_referenced_nodes:
            if ref_node not in node_set:
                issues.append(
                    ValidationIssue(
                        rule="dangling_node_reference",
                        severity=Severity.ERROR,
                        message=f"Operation references node '{ref_node}' which does not exist in graph.",
                    )
                )

    if any(i.severity == Severity.ERROR for i in issues):
        return ValidationResult(
            passed=False,
            action=GuardrailAction.BLOCK,
            issues=issues,
            details={
                "total_defined_nodes": len(node_set),
                "total_edges_checked": len(edges),
                "error_count": len([i for i in issues if i.severity == Severity.ERROR]),
            },
        )

    return ValidationResult(
        passed=True,
        action=GuardrailAction.PASS,
        issues=[],
        details={
            "total_defined_nodes": len(node_set),
            "total_edges_checked": len(edges),
        },
    )
