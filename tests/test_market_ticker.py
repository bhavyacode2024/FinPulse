"""Unit tests for the Bottom Horizontal Market & News Ticker Service and UI Component."""

from fastapi.testclient import TestClient

from app.main import app
from app.services.market_ticker_service import (
    TRACKED_INSTRUMENTS,
    MarketTickerFeed,
    TickerNewsItem,
    TickerQuoteItem,
    get_market_ticker_feed,
)
from dashboard.components.market_ticker import build_ticker_html


def test_tracked_instruments_include_required_indices_stocks_and_crypto():
    displays = {item["display"] for item in TRACKED_INSTRUMENTS}
    # Required indices
    assert {"NIFTY 50", "SENSEX", "S&P 500", "NASDAQ", "DOW JONES"} <= displays
    # Popular Indian & US stocks
    assert {"RELIANCE", "TCS", "HDFCBANK", "INFY", "AAPL", "NVDA", "MSFT", "JPM"} <= displays
    # Crypto
    assert {"BTC", "ETH"} <= displays


def test_build_ticker_html_interleaves_quotes_and_news_with_links_and_arrows():
    sample_feed = MarketTickerFeed(
        status="LIVE",
        fetched_at="2026-11-10 18:15 UTC",
        quotes=[
            TickerQuoteItem(
                symbol="^NSEI",
                display_symbol="NIFTY 50",
                name="NIFTY 50 Index",
                category="index",
                price=24150.5,
                currency="INR",
                change_pct=0.82,
                as_of="2026-11-10 10:00 UTC",
                is_delayed=True,
                source="Yahoo Finance",
                detail_url="https://finance.yahoo.com/quote/%5ENSEI",
            ),
            TickerQuoteItem(
                symbol="^BSESN",
                display_symbol="SENSEX",
                name="BSE SENSEX",
                category="index",
                price=79500.0,
                currency="INR",
                change_pct=-0.24,
                as_of="2026-11-10 10:00 UTC",
                is_delayed=True,
                source="Yahoo Finance",
                detail_url="https://finance.yahoo.com/quote/%5EBSESN",
            ),
            TickerQuoteItem(
                symbol="AAPL",
                display_symbol="AAPL",
                name="Apple Inc.",
                category="stock",
                price=228.45,
                currency="USD",
                change_pct=1.40,
                as_of="2026-11-10 18:14 UTC",
                is_delayed=False,
                source="Finnhub API",
                detail_url="https://finance.yahoo.com/quote/AAPL",
            ),
        ],
        news=[
            TickerNewsItem(
                headline="Global markets rise after economic data",
                source="Yahoo Finance",
                published_at="2026-11-10 18:00 UTC",
                url="https://finance.yahoo.com/news/global-markets-rise",
            )
        ],
        message="Connected to market & news feeds.",
    )

    html_out = build_ticker_html(sample_feed)
    assert "FINPULSE LIVE" in html_out
    assert "fp-status-live" in html_out
    assert "NIFTY 50" in html_out
    assert "▲ 0.82%" in html_out
    assert "SENSEX" in html_out
    assert "▼ 0.24%" in html_out
    assert "AAPL" in html_out
    assert "▲ 1.40%" in html_out
    assert "Global markets rise after economic data" in html_out
    assert 'href="https://finance.yahoo.com/news/global-markets-rise"' in html_out
    # Dual sequence for seamless marquee loop
    assert html_out.count('class="fp-ticker-sequence"') == 2


def test_offline_mode_does_not_fabricate_prices_or_headlines():
    feed = get_market_ticker_feed(force_refresh=False)
    assert feed.status in ("OFFLINE", "DELAYED", "LIVE")
    if feed.status == "OFFLINE":
        assert feed.quotes == []
        assert feed.news == []
        html_out = build_ticker_html(feed)
        assert "OFFLINE" in html_out


def test_api_market_ticker_endpoint():
    client = TestClient(app)
    resp = client.get("/risk/market/ticker")
    assert resp.status_code == 200
    data = resp.json()
    assert data["status"] in ("LIVE", "DELAYED", "OFFLINE")
    assert "fetched_at" in data
    assert isinstance(data["quotes"], list)
    assert isinstance(data["news"], list)
