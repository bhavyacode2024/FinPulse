"""Shared, real (non-hardcoded) metrics for dashboard summary widgets.

Every getter returns the most recent result produced by the corresponding tab
(stored in ``st.session_state``) or, if that tab has not been visited yet,
computes it once with documented default parameters and caches it.
"""

from datetime import datetime

import streamlit as st

from app.schemas.base import DataProvenance
from app.schemas.credit_risk import CreditFeatures
from app.schemas.market_risk import MacroScenario, MarketRiskParameters
from app.schemas.systemic_risk import InitialShock, SystemicRiskRequest
from app.schemas.transaction_network import TransactionAnalysisRequest
from app.services import (
    chunk_store,
    credit_risk_service,
    market_risk_service,
    systemic_risk_service,
    transaction_service,
)

_STAMP_KEY = "live_metrics_timestamps"


def _stamp(name: str) -> None:
    stamps = st.session_state.setdefault(_STAMP_KEY, {})
    stamps[name] = datetime.now()


def get_timestamp(name: str) -> str:
    stamp = st.session_state.get(_STAMP_KEY, {}).get(name)
    return stamp.strftime("%H:%M:%S") if stamp else "n/a"


def record_result(key: str, result) -> None:
    """Called by tabs after they compute a result so the overview stays in sync."""
    st.session_state[key] = result
    _stamp(key)


def get_market_result():
    if "market_risk_result" not in st.session_state:
        params = MarketRiskParameters(
            portfolio_value=2_000_000.0,
            confidence_level=0.99,
            time_horizon_days=1,
            num_simulations=25_000,
            stress_scenario=MacroScenario(rate_shock_bps=100.0, vol_shock_pct=15.0),
            random_seed=42,
            provenance=DataProvenance.PROTOTYPE,
        )
        record_result("market_risk_result", market_risk_service.run_market_risk_simulation(params))
    return st.session_state["market_risk_result"]


def get_credit_result():
    if "credit_eval_result" not in st.session_state:
        features = CreditFeatures(
            debt_to_equity=1.4,
            current_ratio=1.8,
            interest_coverage=4.5,
            operating_margin=0.18,
            total_assets_m=120.0,
            tx_velocity_30m=2.5,
            utility_bill_punctuality=0.95,
            credit_inquiries_last_6m=1,
        )
        record_result(
            "credit_eval_result",
            credit_risk_service.evaluate_credit_risk(features, provenance=DataProvenance.PROTOTYPE),
        )
    return st.session_state["credit_eval_result"]


def get_network():
    return systemic_risk_service.get_prototype_5node_network()


def get_systemic_result():
    if "systemic_risk_result" not in st.session_state:
        req = SystemicRiskRequest(
            network=get_network(),
            shock=InitialShock(shocked_node_id="bank_beta", shock_magnitude=1.0),
            provenance=DataProvenance.PROTOTYPE,
        )
        record_result("systemic_risk_result", systemic_risk_service.run_systemic_risk_simulation(req))
    return st.session_state["systemic_risk_result"]


def get_transaction_result():
    if "transaction_result" not in st.session_state:
        req = TransactionAnalysisRequest(
            network=transaction_service.get_synthetic_dataset(),
            max_cycle_length=5,
            use_graphsage=True,
            provenance=DataProvenance.SYNTHETIC,
        )
        record_result("transaction_result", transaction_service.run_transaction_network_analysis(req))
    return st.session_state["transaction_result"]


def network_capital_ratio() -> float:
    """Aggregate capital buffer / aggregate total assets of the interbank network."""
    network = get_network()
    capital = sum(n.capital_buffer for n in network.nodes)
    assets = sum((n.total_assets or 0.0) for n in network.nodes)
    return capital / assets if assets else 0.0


def indexed_document_count() -> int:
    try:
        return len(chunk_store.list_documents())
    except Exception:
        return 0
