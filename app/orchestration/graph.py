"""LangGraph assembly and compilation for the FinPulse Multi-Agent Workflow."""

from typing import Literal
from langgraph.graph import END, START, StateGraph

from app.orchestration.nodes import (
    node_credit_risk,
    node_document_rag,
    node_final_result,
    node_financial_nlp,
    node_guardrail_validation,
    node_market_risk,
    node_recalculation_retry,
    node_request_analysis,
    node_systemic_risk,
    node_task_routing,
    node_transaction_network,
)
from app.orchestration.state import FinPulseGraphState


def route_guardrail_verdict(
    state: FinPulseGraphState,
) -> Literal["recalculation_retry", "final_result"]:
    """Conditional edge router evaluating guardrail verdict and bounded retries.

    Guarantees no infinite loops by checking retry_count < max_retries.
    """
    action = state.get("guardrail_action", "PASS")
    retry_count = state.get("retry_count", 0)
    max_retries = state.get("max_retries", 2)

    if action == "RERUN" and retry_count < max_retries:
        return "recalculation_retry"

    return "final_result"


def build_finpulse_graph() -> StateGraph:
    """Build and wire the FinPulse LangGraph state graph."""
    builder = StateGraph(FinPulseGraphState)

    # 1. Add Processing Nodes
    builder.add_node("request_analysis", node_request_analysis)
    builder.add_node("task_routing", node_task_routing)

    # 2. Parallel Domain Execution Nodes
    builder.add_node("document_rag", node_document_rag)
    builder.add_node("financial_nlp", node_financial_nlp)
    builder.add_node("credit_risk", node_credit_risk)
    builder.add_node("market_risk", node_market_risk)
    builder.add_node("transaction_network", node_transaction_network)

    # 3. Aggregated Domain & Systemic Risk Node
    builder.add_node("systemic_risk", node_systemic_risk)

    # 4. Central Deterministic Guardrail Validation Node
    builder.add_node("guardrail_validation", node_guardrail_validation)

    # 5. Stochastic Recalculation Retry Node
    builder.add_node("recalculation_retry", node_recalculation_retry)

    # 6. Final Result Synthesis Node
    builder.add_node("final_result", node_final_result)

    # ----------------------------------------------------
    # Wiring Graph Edges
    # ----------------------------------------------------
    builder.add_edge(START, "request_analysis")
    builder.add_edge("request_analysis", "task_routing")

    # Task Routing fans out to parallel domain nodes
    builder.add_edge("task_routing", "document_rag")
    builder.add_edge("task_routing", "financial_nlp")
    builder.add_edge("task_routing", "credit_risk")
    builder.add_edge("task_routing", "market_risk")
    builder.add_edge("task_routing", "transaction_network")

    # Parallel domain nodes fan in to systemic risk
    builder.add_edge("document_rag", "systemic_risk")
    builder.add_edge("financial_nlp", "systemic_risk")
    builder.add_edge("credit_risk", "systemic_risk")
    builder.add_edge("market_risk", "systemic_risk")
    builder.add_edge("transaction_network", "systemic_risk")

    # Systemic risk moves to central guardrails
    builder.add_edge("systemic_risk", "guardrail_validation")

    # Conditional Branch based on Guardrail Outcome
    builder.add_conditional_edges(
        "guardrail_validation",
        route_guardrail_verdict,
        {
            "recalculation_retry": "recalculation_retry",
            "final_result": "final_result",
        },
    )

    # Recalculation retry loops back into market risk recalculation
    builder.add_edge("recalculation_retry", "market_risk")

    # Final Result moves to END
    builder.add_edge("final_result", END)

    return builder


# Compile executable LangGraph application
compiled_finpulse_workflow = build_finpulse_graph().compile()
