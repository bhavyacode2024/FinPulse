"""Node definitions for the FinPulse LangGraph Orchestration Layer.

Each node has clear functional boundaries and delegates directly to existing
service/guardrail modules without duplicating business logic.
"""

from typing import Any
import uuid

from app.guardrails import CentralGuardrailEngine
from app.orchestration.state import FinPulseGraphState
from app.schemas.base import GuardrailAction, Severity, ValidationIssue, ValidationResult
from app.schemas.credit_risk import CreditFeatures
from app.schemas.market_risk import MarketRiskParameters
from app.schemas.retrieval import RetrievalQuery
from app.schemas.systemic_risk import InitialShock, NetworkGraphData, SystemicRiskRequest

from app.schemas.transaction_network import TransactionAnalysisRequest, TransactionGraphData
from app.services import (
    credit_risk_service,
    market_risk_service,
    nlp_service,
    retrieval_service,
    systemic_risk_service,
    transaction_service,
)


def node_request_analysis(state: FinPulseGraphState) -> dict[str, Any]:
    """Analyze input query and payload to identify user intent and task list."""
    req_id = state.get("request_id") or f"req_{uuid.uuid4().hex[:8]}"
    query = (state.get("user_query") or "").lower()

    tasks = list(state.get("tasks_to_run") or [])

    # Auto-infer tasks from query if not explicitly provided
    if not tasks:
        if any(w in query for w in ["search", "document", "filing", "10-k", "chunk"]):
            tasks.append("rag")
        if any(w in query for w in ["sentiment", "nlp", "opinion", "tone", "bert"]):
            tasks.append("nlp")
        if any(w in query for w in ["credit", "loan", "default", "borrower", "rating"]):
            tasks.append("credit")
        if any(w in query for w in ["market", "var", "cvar", "monte carlo", "stress", "portfolio"]):
            tasks.append("market")
        if any(w in query for w in ["transaction", "circular", "structuring", "aml", "smurf"]):
            tasks.append("transaction")
        if any(w in query for w in ["systemic", "contagion", "debtrank", "interbank", "cascade"]):
            tasks.append("systemic")
        if any(w in query for w in ["accounting", "balance sheet", "assets", "liabilities"]):
            tasks.append("accounting")

        # Also inspect provided payloads
        if state.get("credit_features_input") and "credit" not in tasks:
            tasks.append("credit")
        if state.get("market_risk_input") and "market" not in tasks:
            tasks.append("market")
        if state.get("transaction_network_input") and "transaction" not in tasks:
            tasks.append("transaction")
        if state.get("systemic_risk_input") and "systemic" not in tasks:
            tasks.append("systemic")
        if state.get("accounting_check_input") and "accounting" not in tasks:
            tasks.append("accounting")

    # If still empty, default to full risk intelligence pipeline
    if not tasks:
        tasks = ["credit", "market"]

    intent = "comprehensive_risk_assessment" if len(tasks) > 1 else f"single_{tasks[0]}_inquiry"

    return {
        "request_id": req_id,
        "intent": intent,
        "tasks_to_run": tasks,
        "retry_count": state.get("retry_count", 0),
        "max_retries": state.get("max_retries", 2),
        "execution_log": [f"Request analyzed. Intent: {intent}, Tasks scheduled: {tasks}"],
        "errors": [],
    }


def node_task_routing(state: FinPulseGraphState) -> dict[str, Any]:
    """Log routing decisions prior to parallel module execution."""
    tasks = state.get("tasks_to_run", [])
    return {
        "execution_log": [f"Routing tasks to parallel execution branches: {tasks}"],
    }


def node_document_rag(state: FinPulseGraphState) -> dict[str, Any]:
    """Execute Document Retrieval / RAG if scheduled."""
    if "rag" not in state.get("tasks_to_run", []):
        return {}

    query_str = state.get("document_query_input") or state.get("user_query") or "revenue risk factors"
    try:
        req = RetrievalQuery(query=query_str, top_k=3)
        res = retrieval_service.search(req)
        return {
            "rag_result": res.model_dump(),
            "execution_log": [f"Document RAG completed: found {len(res.results)} candidate passages."],
        }
    except Exception as e:
        return {
            "errors": [{"module": "document_rag", "error": str(e)}],
            "execution_log": [f"Document RAG failed: {e}"],
        }


def node_financial_nlp(state: FinPulseGraphState) -> dict[str, Any]:
    """Execute FinBERT Sentiment NLP if scheduled."""
    if "nlp" not in state.get("tasks_to_run", []):
        return {}

    text_str = state.get("nlp_text_input") or state.get("user_query") or "Revenues expanded significantly with robust profitability."
    try:
        res = nlp_service.analyze_text(text_str)
        return {
            "nlp_result": res.model_dump(),
            "execution_log": [f"Financial NLP completed: sentiment={res.label.value} (confidence={res.confidence:.3f})."],
        }

    except Exception as e:
        return {
            "errors": [{"module": "financial_nlp", "error": str(e)}],
            "execution_log": [f"Financial NLP failed: {e}"],
        }


def node_credit_risk(state: FinPulseGraphState) -> dict[str, Any]:
    """Execute Credit Risk Model evaluation if scheduled."""
    if "credit" not in state.get("tasks_to_run", []):
        return {}

    try:
        raw_feat = state.get("credit_features_input")
        if raw_feat:
            feat = CreditFeatures(**raw_feat)
        else:
            # Baseline benchmark applicant
            feat = CreditFeatures(
                debt_to_equity=1.5,
                current_ratio=1.8,
                interest_coverage=4.5,
                operating_margin=0.18,
                total_assets_m=120.0,
                tx_velocity_30m=3.0,
                utility_bill_punctuality=0.95,
                credit_inquiries_last_6m=1,
            )
        res = credit_risk_service.evaluate_credit_risk(feat)
        return {
            "credit_result": res.model_dump(),
            "execution_log": [f"Credit risk evaluation completed: default_prob={res.default_probability:.4f}, rating={res.rating_tier}."],
        }
    except Exception as e:
        return {
            "errors": [{"module": "credit_risk", "error": str(e)}],
            "execution_log": [f"Credit risk evaluation failed: {e}"],
        }



def node_market_risk(state: FinPulseGraphState) -> dict[str, Any]:
    """Execute Monte Carlo Market Risk Simulator if scheduled."""
    if "market" not in state.get("tasks_to_run", []):
        return {}

    try:
        raw_params = state.get("market_risk_input")
        if raw_params:
            cleaned = dict(raw_params)
            if "num_paths" in cleaned and "num_simulations" not in cleaned:
                cleaned["num_simulations"] = cleaned.pop("num_paths")
            if "seed" in cleaned and "random_seed" not in cleaned:
                cleaned["random_seed"] = cleaned.pop("seed")
            params = MarketRiskParameters(**cleaned)
        else:
            params = MarketRiskParameters(
                portfolio_value=1_000_000.0,
                num_simulations=10_000,
                confidence_level=0.99,
                random_seed=42 + state.get("retry_count", 0),  # seed adapts across retries
            )
        res = market_risk_service.run_market_risk_simulation(params)
        return {
            "market_risk_result": res.model_dump(),
            "execution_log": [f"Market risk completed: VaR_99=${res.var_amount:,.2f}, CVaR_99=${res.cvar_amount:,.2f}."],
        }

    except Exception as e:
        return {
            "errors": [{"module": "market_risk", "error": str(e)}],
            "execution_log": [f"Market risk simulation failed: {e}"],
        }



def node_transaction_network(state: FinPulseGraphState) -> dict[str, Any]:
    """Execute Transaction Network & GraphSAGE Intelligence if scheduled."""
    if "transaction" not in state.get("tasks_to_run", []):
        return {}

    try:
        raw_net = state.get("transaction_network_input")
        if raw_net:
            graph_data = TransactionGraphData(**raw_net)
        else:
            graph_data = transaction_service.get_synthetic_dataset()

        req = TransactionAnalysisRequest(network=graph_data)
        res = transaction_service.run_transaction_network_analysis(req)
        return {
            "transaction_result": res.model_dump(),
            "execution_log": [f"Transaction network analysis completed: flagged {len(res.flagged_subgraphs)} subgraphs, {len(res.circular_patterns)} cycles."],
        }
    except Exception as e:
        return {
            "errors": [{"module": "transaction_network", "error": str(e)}],
            "execution_log": [f"Transaction analysis failed: {e}"],
        }


def node_systemic_risk(state: FinPulseGraphState) -> dict[str, Any]:
    """Execute Systemic Risk DebtRank interbank contagion if requested."""
    if "systemic" not in state.get("tasks_to_run", []):
        return {
            "execution_log": ["Systemic risk contagion not requested; skipping node."],
        }

    try:
        raw_sys = state.get("systemic_risk_input")
        if raw_sys and "network" in raw_sys and "shock" in raw_sys:
            req = SystemicRiskRequest(
                network=NetworkGraphData(**raw_sys["network"]),
                shock=InitialShock(**raw_sys["shock"]),
            )
        else:
            net = systemic_risk_service.get_prototype_5node_network()
            req = SystemicRiskRequest(
                network=net,
                shock=InitialShock(shocked_node_id="bank_beta", shock_magnitude=1.0),
            )
        res = systemic_risk_service.run_systemic_risk_simulation(req)
        return {
            "systemic_risk_result": res.model_dump(),
            "execution_log": [f"Systemic DebtRank completed: blast_radius={res.metrics.blast_radius}, SVI={res.metrics.systemic_vulnerability_index:.4f}."],
        }
    except Exception as e:
        return {
            "errors": [{"module": "systemic_risk", "error": str(e)}],
            "execution_log": [f"Systemic risk simulation failed: {e}"],
        }


def node_guardrail_validation(state: FinPulseGraphState) -> dict[str, Any]:
    """Central deterministic guardrail audit evaluating all generated domain results."""
    audit_results: list[ValidationResult] = []

    # 1. Accounting check
    acc_input = state.get("accounting_check_input")
    if acc_input:
        a = acc_input.get("assets", 0.0)
        l = acc_input.get("liabilities", 0.0)
        e = acc_input.get("equity", 0.0)
        audit_results.append(CentralGuardrailEngine.check_accounting(a, l, e))

    # 2. Market risk CVaR >= VaR check
    mkt = state.get("market_risk_result")
    if mkt and "var_amount" in mkt:
        var_val = mkt.get("var_amount", 0.0)
        cvar_val = mkt.get("cvar_amount", 0.0)
        audit_results.append(CentralGuardrailEngine.check_market_risk(var_val, cvar_val))


    # 3. Credit risk probability bounds check
    crd = state.get("credit_result")
    if crd:
        p_val = crd.get("default_probability", 0.0)
        audit_results.append(CentralGuardrailEngine.check_probability(p_val, "credit_default_probability"))

    # 4. Financial NLP confidence distribution check
    nlp = state.get("nlp_result")
    if nlp and "scores" in nlp:
        audit_results.append(CentralGuardrailEngine.check_probability_distribution(nlp["scores"], "finbert_sentiment"))


    # 5. Transaction anomaly bounds check
    tx_res = state.get("transaction_result")
    if tx_res and "account_anomaly_scores" in tx_res:
        for acc_id, score in tx_res["account_anomaly_scores"].items():
            if score < 0.0 or score > 1.0:
                audit_results.append(CentralGuardrailEngine.check_probability(score, f"transaction_anomaly_{acc_id}"))

    # Aggregate all checks
    if not audit_results:
        # Default clean pass if no numeric checks triggered
        overall = ValidationResult(passed=True, action=GuardrailAction.PASS)
    else:
        overall = CentralGuardrailEngine.aggregate_verdicts(audit_results)

    return {
        "guardrail_result": overall.model_dump(),
        "guardrail_action": overall.action.value,
        "validation_issues": [issue.model_dump() for issue in overall.issues],
        "execution_log": [f"Guardrail audit evaluated {len(audit_results)} checks. Verdict: {overall.action.value} (passed={overall.passed})."],
    }


def node_recalculation_retry(state: FinPulseGraphState) -> dict[str, Any]:
    """Handle stochastic recalculation retry upon guardrail RERUN verdict."""
    retries = state.get("retry_count", 0) + 1
    new_mkt_input = dict(state.get("market_risk_input") or {})

    # Adapt simulation parameters to resolve tail sampling instability
    new_mkt_input["random_seed"] = 42 + retries * 137
    current_paths = new_mkt_input.get("num_simulations", new_mkt_input.get("num_paths", 10_000))
    new_mkt_input["num_simulations"] = max(20_000, current_paths * 2)

    return {
        "retry_count": retries,
        "market_risk_input": new_mkt_input,
        "execution_log": [f"Stochastic guardrail retry #{retries} triggered. Increased Monte Carlo paths to {new_mkt_input['num_simulations']}."],
    }


def node_final_result(state: FinPulseGraphState) -> dict[str, Any]:
    """Synthesize executive summary, structured responses, and final workflow status."""
    action = state.get("guardrail_action", "PASS")
    retry_count = state.get("retry_count", 0)
    max_retries = state.get("max_retries", 2)

    if action == "BLOCK":
        status = "blocked"
    elif action == "RERUN" and retry_count >= max_retries:
        status = "blocked"
    elif action == "FLAG":
        status = "flagged"
    elif state.get("errors"):
        status = "partial_failure"
    else:
        status = "completed"

    # Assemble executive summary
    tasks = state.get("tasks_to_run", [])
    summary_parts = [
        f"FinPulse workflow execution {status.upper()}.",
        f"Tasks executed: {', '.join(tasks)}.",
        f"Guardrail verdict: {action}.",
    ]

    if state.get("credit_result"):
        crd = state["credit_result"]
        tier = crd.get("rating_tier") or crd.get("credit_rating")
        summary_parts.append(f"Credit Rating: {tier} (Default Prob: {crd.get('default_probability', 0):.2%}).")


    if state.get("market_risk_result"):
        mkt = state["market_risk_result"]
        summary_parts.append(f"Market Risk: 99% VaR = ${mkt.get('var_amount', 0):,.2f}, 99% CVaR = ${mkt.get('cvar_amount', 0):,.2f}.")


    if state.get("systemic_risk_result"):
        sys_m = state["systemic_risk_result"].get("metrics", {})
        summary_parts.append(f"Systemic Risk: Blast Radius = {sys_m.get('blast_radius', 0)}, SVI = {sys_m.get('systemic_vulnerability_index', 0):.4f}.")

    if state.get("transaction_result"):
        tx = state["transaction_result"]
        summary_parts.append(f"Transaction Network: Flagged {len(tx.get('flagged_subgraphs', []))} suspicious subgraphs requiring investigation.")

    final_text = " ".join(summary_parts)

    compiled_results = {
        "rag": state.get("rag_result"),
        "nlp": state.get("nlp_result"),
        "credit": state.get("credit_result"),
        "market": state.get("market_risk_result"),
        "transaction": state.get("transaction_result"),
        "systemic": state.get("systemic_risk_result"),
    }
    # Filter out None values
    compiled_results = {k: v for k, v in compiled_results.items() if v is not None}

    return {
        "status": status,
        "final_summary": final_text,
        "final_response": compiled_results,
        "execution_log": [f"Workflow completed with final status '{status}'."],
    }
