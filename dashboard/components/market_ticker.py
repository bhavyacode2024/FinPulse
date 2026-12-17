"""Reusable Bottom Fixed Continuous Horizontal Market & News Ticker Bar for FinPulse.

Renders ONE continuous horizontal scrolling ticker bar fixed at the bottom of the viewport,
combining Market Indices, Indian & US Stocks, Crypto (BTC/ETH), and Financial News Headlines
without separate tabs, cards, buttons, or expandable panels.
"""

from __future__ import annotations

import html
import streamlit as st

from app.services.market_ticker_service import (
    MarketTickerFeed,
    TickerNewsItem,
    TickerQuoteItem,
    get_market_ticker_feed,
)

TICKER_CSS = """
<style>
    /* Reserve space at bottom of page so fixed ticker never obscures content */
    .stApp .main .block-container {
        padding-bottom: 68px !important;
    }

    .fp-ticker-bar {
        position: fixed;
        bottom: 0;
        left: 0;
        right: 0;
        width: 100vw;
        height: 48px;
        z-index: 999999;
        display: flex;
        align-items: center;
        background: linear-gradient(
            90deg,
            rgba(6, 10, 20, 0.95) 0%,
            rgba(10, 18, 34, 0.90) 50%,
            rgba(6, 10, 20, 0.95) 100%
        );
        backdrop-filter: blur(24px) saturate(190%);
        -webkit-backdrop-filter: blur(24px) saturate(190%);
        border-top: 1px solid rgba(56, 189, 248, 0.30);
        box-shadow:
            0 -10px 30px rgba(0, 0, 0, 0.68),
            0 0 18px rgba(6, 182, 212, 0.14),
            inset 0 1px 0 rgba(255, 255, 255, 0.14);
        font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif;
        user-select: none;
        overflow: hidden;
    }

    /* Left Fixed Brand + Status Badge */
    .fp-ticker-brand {
        display: inline-flex;
        align-items: center;
        gap: 8px;
        height: 100%;
        padding: 0 16px;
        background: linear-gradient(135deg, rgba(8, 47, 73, 0.95) 0%, rgba(15, 23, 42, 0.96) 100%);
        border-right: 1px solid rgba(56, 189, 248, 0.35);
        box-shadow: 6px 0 18px rgba(0, 0, 0, 0.55);
        flex-shrink: 0;
        z-index: 2;
    }

    .fp-ticker-brand-title {
        font-size: 0.74rem;
        font-weight: 800;
        letter-spacing: 0.08em;
        color: #f8fafc;
        white-space: nowrap;
        text-shadow: 0 0 10px rgba(56, 189, 248, 0.45);
    }

    .fp-ticker-status {
        display: inline-flex;
        align-items: center;
        gap: 5px;
        padding: 2px 8px;
        border-radius: 9999px;
        font-family: 'JetBrains Mono', monospace;
        font-size: 0.65rem;
        font-weight: 700;
        letter-spacing: 0.05em;
        text-transform: uppercase;
        white-space: nowrap;
    }

    .fp-status-live {
        background: rgba(16, 185, 129, 0.18);
        color: #34d399;
        border: 1px solid rgba(16, 185, 129, 0.50);
        box-shadow: 0 0 10px rgba(16, 185, 129, 0.25);
    }

    .fp-status-delayed {
        background: rgba(245, 158, 11, 0.18);
        color: #fbbf24;
        border: 1px solid rgba(245, 158, 11, 0.50);
        box-shadow: 0 0 10px rgba(245, 158, 11, 0.20);
    }

    .fp-status-offline {
        background: rgba(239, 68, 68, 0.18);
        color: #f87171;
        border: 1px solid rgba(239, 68, 68, 0.50);
    }

    .fp-status-dot {
        width: 6px;
        height: 6px;
        border-radius: 50%;
        display: inline-block;
    }

    .fp-status-live .fp-status-dot {
        background: #10b981;
        box-shadow: 0 0 6px #10b981;
        animation: fp-pulse 1.8s infinite ease-in-out;
    }

    .fp-status-delayed .fp-status-dot {
        background: #f59e0b;
        box-shadow: 0 0 6px #f59e0b;
    }

    .fp-status-offline .fp-status-dot {
        background: #ef4444;
    }

    @keyframes fp-pulse {
        0%, 100% { opacity: 1; transform: scale(1); }
        50% { opacity: 0.4; transform: scale(0.82); }
    }

    /* Scrolling Viewport & Seamless Dual-Sequence Track */
    .fp-ticker-viewport {
        flex: 1;
        height: 100%;
        overflow: hidden;
        display: flex;
        align-items: center;
        position: relative;
    }

    .fp-ticker-track {
        display: inline-flex;
        align-items: center;
        width: max-content;
        will-change: transform;
        animation: fp-ticker-marquee 75s linear infinite;
    }

    /* Pause scrolling on mouse hover, resume on mouse leave */
    .fp-ticker-viewport:hover .fp-ticker-track {
        animation-play-state: paused;
    }

    @keyframes fp-ticker-marquee {
        0% { transform: translate3d(0, 0, 0); }
        100% { transform: translate3d(-50%, 0, 0); }
    }

    .fp-ticker-sequence {
        display: inline-flex;
        align-items: center;
        flex-shrink: 0;
    }

    /* Individual Quote / News Link Item */
    a.fp-ticker-item {
        display: inline-flex;
        align-items: center;
        gap: 6px;
        padding: 4px 14px;
        text-decoration: none !important;
        color: #e2e8f0 !important;
        font-size: 0.80rem;
        white-space: nowrap;
        border-radius: 6px;
        transition: background 0.18s ease, transform 0.18s ease;
    }

    a.fp-ticker-item:hover {
        background: rgba(56, 189, 248, 0.12);
        color: #ffffff !important;
    }

    .fp-ticker-sep {
        color: rgba(56, 189, 248, 0.35);
        font-size: 0.78rem;
        padding: 0 2px;
        user-select: none;
    }

    .fp-sym {
        font-weight: 700;
        color: #f8fafc;
        letter-spacing: 0.02em;
    }

    .fp-cat-badge {
        font-size: 0.62rem;
        font-weight: 700;
        padding: 1px 5px;
        border-radius: 4px;
        background: rgba(6, 182, 212, 0.16);
        color: #38bdf8;
        border: 1px solid rgba(56, 189, 248, 0.30);
        text-transform: uppercase;
    }

    .fp-price {
        font-family: 'JetBrains Mono', monospace;
        font-size: 0.78rem;
        font-weight: 600;
        color: #cbd5e1;
    }

    .fp-chg-up {
        font-family: 'JetBrains Mono', monospace;
        font-size: 0.76rem;
        font-weight: 700;
        color: #34d399;
    }

    .fp-chg-down {
        font-family: 'JetBrains Mono', monospace;
        font-size: 0.76rem;
        font-weight: 700;
        color: #f87171;
    }

    .fp-delay-tag {
        font-family: 'JetBrains Mono', monospace;
        font-size: 0.60rem;
        color: #fbbf24;
        opacity: 0.85;
    }

    .fp-news-tag {
        font-size: 0.64rem;
        font-weight: 800;
        padding: 1px 6px;
        border-radius: 4px;
        background: rgba(56, 189, 248, 0.18);
        color: #38bdf8;
        border: 1px solid rgba(56, 189, 248, 0.40);
        letter-spacing: 0.04em;
    }

    .fp-news-headline {
        font-weight: 500;
        color: #f1f5f9;
    }

    .fp-news-meta {
        font-family: 'JetBrains Mono', monospace;
        font-size: 0.68rem;
        color: #94a3b8;
    }

    @media (max-width: 768px) {
        .fp-ticker-bar {
            height: 44px;
        }
        .fp-ticker-brand {
            padding: 0 10px;
        }
        .fp-ticker-brand-title {
            font-size: 0.68rem;
        }
        a.fp-ticker-item {
            font-size: 0.74rem;
            padding: 3px 10px;
        }
    }
</style>
"""


def _format_price(price: float, currency: str) -> str:
    prefix = "₹" if currency.upper() == "INR" else "$"
    if price >= 1000:
        return f"{prefix}{price:,.2f}"
    return f"{prefix}{price:.2f}"


def _render_quote_html(q: TickerQuoteItem) -> str:
    up = q.change_pct >= 0.0
    arrow = "▲" if up else "▼"
    chg_cls = "fp-chg-up" if up else "fp-chg-down"
    sign = "+" if up else ""
    price_str = _format_price(q.price, q.currency)
    delay_label = "15m DELAYED" if q.is_delayed else "LIVE"
    tooltip = html.escape(
        f"{q.name} ({q.symbol}) | Price: {price_str} ({sign}{q.change_pct:.2f}%) | "
        f"Status: {delay_label} | Source: {q.source} | As of: {q.as_of}"
    )
    cat_badge = '<span class="fp-cat-badge">INDEX</span>' if q.category == "index" else (
        '<span class="fp-cat-badge">CRYPTO</span>' if q.category == "crypto" else ""
    )
    delay_span = '<span class="fp-delay-tag">[D]</span>' if q.is_delayed else ""
    return (
        f'<a class="fp-ticker-item" href="{html.escape(q.detail_url)}" target="_blank" '
        f'rel="noopener noreferrer" title="{tooltip}">'
        f"{cat_badge}"
        f'<span class="fp-sym">{html.escape(q.display_symbol)}</span>'
        f'<span class="fp-price">{html.escape(price_str)}</span>'
        f'<span class="{chg_cls}">{arrow} {abs(q.change_pct):.2f}%</span>'
        f"{delay_span}"
        f"</a>"
        f'<span class="fp-ticker-sep">|</span>'
    )


def _render_news_html(n: TickerNewsItem) -> str:
    short_text = n.headline if len(n.headline) <= 95 else n.headline[:92] + "..."
    tooltip = html.escape(f"{n.headline} — Source: {n.source} ({n.published_at})")
    return (
        f'<a class="fp-ticker-item" href="{html.escape(n.url)}" target="_blank" '
        f'rel="noopener noreferrer" title="{tooltip}">'
        f'<span class="fp-news-tag">NEWS</span>'
        f'<span class="fp-news-headline">{html.escape(short_text)}</span>'
        f'<span class="fp-news-meta">({html.escape(n.source)} &bull; {html.escape(n.published_at)})</span>'
        f"</a>"
        f'<span class="fp-ticker-sep">|</span>'
    )


def build_ticker_html(feed: MarketTickerFeed) -> str:
    """Build the complete HTML markup for the single bottom horizontal scrolling ticker bar."""
    status_cls = {
        "LIVE": "fp-status-live",
        "DELAYED": "fp-status-delayed",
        "OFFLINE": "fp-status-offline",
    }.get(feed.status, "fp-status-offline")

    brand_tooltip = html.escape(f"FinPulse Market Feed: {feed.status} | Last check: {feed.fetched_at} | {feed.message}")

    # Interleave quotes and news into a single unified sequence
    items_html: list[str] = []
    quotes = feed.quotes
    news = feed.news

    if quotes or news:
        n_idx = 0
        for idx, q in enumerate(quotes):
            items_html.append(_render_quote_html(q))
            # Insert a news headline every 3 quotes
            if (idx + 1) % 3 == 0 and n_idx < len(news):
                items_html.append(_render_news_html(news[n_idx]))
                n_idx += 1
        while n_idx < len(news):
            items_html.append(_render_news_html(news[n_idx]))
            n_idx += 1
    else:
        # Honest offline status item when no network / cached data is available
        offline_msg = html.escape(feed.message or "Market & news APIs offline.")
        items_html.append(
            f'<a class="fp-ticker-item" href="https://finance.yahoo.com" target="_blank" '
            f'rel="noopener noreferrer" title="{offline_msg}">'
            f'<span class="fp-news-tag">STATUS</span>'
            f'<span class="fp-news-headline">{offline_msg}</span>'
            f'<span class="fp-news-meta">(Checked: {html.escape(feed.fetched_at)})</span>'
            f"</a>"
            f'<span class="fp-ticker-sep">|</span>'
        )

    sequence_str = "".join(items_html)
    # Ensure each half-sequence is wide enough to fill wide monitors before repeating
    if len(items_html) < 6:
        sequence_str = sequence_str * 4

    return (
        f"{TICKER_CSS}"
        f'<div class="fp-ticker-bar" role="region" aria-label="FinPulse Live Market Ticker">'
        f'  <div class="fp-ticker-brand" title="{brand_tooltip}">'
        f'    <span class="fp-ticker-brand-title">FINPULSE LIVE</span>'
        f'    <span class="fp-ticker-status {status_cls}">'
        f'      <span class="fp-status-dot"></span>{html.escape(feed.status)}'
        f"    </span>"
        f"  </div>"
        f'  <div class="fp-ticker-viewport">'
        f'    <div class="fp-ticker-track">'
        f'      <div class="fp-ticker-sequence">{sequence_str}</div>'
        f'      <div class="fp-ticker-sequence" aria-hidden="true">{sequence_str}</div>'
        f"    </div>"
        f"  </div>"
        f"</div>"
    )


def render_market_ticker() -> None:
    """Fetch (or read cached) market ticker feed and inject the bottom fixed ticker bar."""
    feed = get_market_ticker_feed()
    st.markdown(build_ticker_html(feed), unsafe_allow_html=True)
