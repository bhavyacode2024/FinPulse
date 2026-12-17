"""Tests for the Sidebar PDF upload widget."""

from dashboard.components.sidebar_upload import render_sidebar_upload_widget


def test_sidebar_upload_callable():
    assert callable(render_sidebar_upload_widget)
