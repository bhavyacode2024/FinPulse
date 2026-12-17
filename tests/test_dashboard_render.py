"""Render every dashboard view headlessly so runtime errors (bad Plotly props, schema
mismatches) fail the test suite instead of surfacing in the browser."""

from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

APP_PATH = Path(__file__).resolve().parent.parent / "dashboard" / "app.py"

VIEWS = [
    "1. Executive Overview",
    "2. Document Evidence",
    "3. Financial Metrics",
    "4. Credit Risk (LightGBM/SHAP)",
    "5. Market Risk & VaR/CVaR",
    "6. Systemic Risk & Contagion",
    "7. Fraud / Transaction Network",
    "8. Guardrail Status & Invariants",
    "9. Evidence & Sources Audit Trail",
    "10. RAG Quant Programming",
    "11. Corporate Merger Intelligence",
    "Panoramic View (All Tabs)",
]


@pytest.mark.parametrize("view", VIEWS)
def test_dashboard_view_renders_without_exception(view):
    at = AppTest.from_file(str(APP_PATH), default_timeout=120).run()
    at.sidebar.radio[0].set_value(view).run()
    assert not at.exception, [str(e.value)[:200] for e in at.exception]
