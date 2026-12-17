"""Unit tests for the FinPulse Streamlit Dashboard components (Phase 11).

Verifies imports, theme badges, and component function callability.
"""

import pytest

from dashboard.components.credit_risk import render_credit_risk
from dashboard.components.document_evidence import render_document_evidence
from dashboard.components.executive_overview import render_executive_overview
from dashboard.components.financial_metrics import render_financial_metrics
from dashboard.components.guardrail_status import render_guardrail_status
from dashboard.components.market_risk import render_market_risk
from dashboard.components.sources_evidence import render_sources_evidence
from dashboard.components.systemic_risk import render_systemic_risk
from dashboard.components.transaction_network import render_transaction_network
from dashboard.theme import (
    badge_calculated,
    badge_model_prediction,
    badge_retrieved_evidence,
    badge_synthetic_data,
    render_guardrail_badge,
)


def test_dashboard_components_importable():
    """Verify that all 9 dashboard components are valid, callable functions."""
    assert callable(render_executive_overview)
    assert callable(render_document_evidence)
    assert callable(render_financial_metrics)
    assert callable(render_credit_risk)
    assert callable(render_market_risk)
    assert callable(render_systemic_risk)
    assert callable(render_transaction_network)
    assert callable(render_guardrail_status)
    assert callable(render_sources_evidence)


def test_theme_badges_callable():
    """Verify that theme badge helper functions are defined and callable."""
    assert callable(badge_calculated)
    assert callable(badge_model_prediction)
    assert callable(badge_retrieved_evidence)
    assert callable(badge_synthetic_data)
    assert callable(render_guardrail_badge)


def test_credit_risk_shap_schema_compatibility():
    """Verify that ShapFeatureAttribution has shap_value field expected by credit_risk component."""
    from app.schemas.credit_risk import CreditFeatures, ShapFeatureAttribution
    from app.services import credit_risk_service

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
    eval_result = credit_risk_service.evaluate_credit_risk(features)

    assert len(eval_result.shap_attributions) > 0
    attribs = eval_result.shap_attributions
    feat_names = [a.feature_name for a in attribs]
    shap_vals = [a.shap_value for a in attribs]

    assert len(feat_names) == len(shap_vals)
    assert all(isinstance(v, float) for v in shap_vals)
    assert hasattr(attribs[0], "shap_value")
    assert not hasattr(attribs[0], "attribution_value")


def test_live_chunk_store_integration():
    """Verify chunk_store integration returns list of chunks without error."""
    from app.services import chunk_store

    chunks = chunk_store.get_all_chunks()
    assert isinstance(chunks, list)


def test_bloomberg_live_broadcast_widget():
    """Verify Bloomberg Live Broadcast YouTube URL extraction and Bento HTML rendering."""
    from dashboard.components.live_broadcast import (
        DEFAULT_BLOOMBERG_LIVE_URL,
        DEFAULT_BLOOMBERG_VIDEO_ID,
        build_bento_broadcast_card_html,
        extract_youtube_video_id,
    )

    assert extract_youtube_video_id("https://www.youtube.com/live/QB5BNdBFujE?si=BJnSEDgs-qJ5_7vL") == "QB5BNdBFujE"
    assert extract_youtube_video_id("https://youtu.be/QB5BNdBFujE") == "QB5BNdBFujE"
    assert extract_youtube_video_id("https://www.youtube.com/watch?v=QB5BNdBFujE") == "QB5BNdBFujE"
    assert extract_youtube_video_id("") == DEFAULT_BLOOMBERG_VIDEO_ID

    html_card = build_bento_broadcast_card_html(
        video_id="QB5BNdBFujE",
        watch_url=DEFAULT_BLOOMBERG_LIVE_URL,
        autoplay_muted=False,
    )
    assert "https://www.youtube.com/embed/QB5BNdBFujE" in html_card
    assert "LIVE BROADCAST" in html_card
    assert "Bloomberg Global Financial News" in html_card

