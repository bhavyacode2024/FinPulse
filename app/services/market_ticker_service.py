"""Real-Time & Delayed Market Data + Financial News Service for the FinPulse Ticker Bar.

Strict Epistemic Rules:
- Never hardcodes stock prices or invents news headlines.
- Uses environment-variable API keys when configured (FINNHUB_API_KEY, ALPHA_VANTAGE_API_KEY, NEWS_API_KEY)
  and public market/news endpoints (Yahoo Finance v8 chart API, CoinGecko v3 API, Financial RSS feeds).
- Caches responses in memory (with TTL) and on disk to respect rate limits and avoid dashboard reloads.
- Clearly marks feed status as LIVE, DELAYED, or OFFLINE with exact timestamps.
"""

from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
import json
import os
from pathlib import Path
import time
from typing import Literal
from urllib.parse import quote_plus
import xml.etree.ElementTree as ET

import httpx
from pydantic import BaseModel, Field

from app.config import get_settings


class TickerQuoteItem(BaseModel):
    """A single index, stock, or crypto quote in the unified ticker stream."""

    symbol: str
    display_symbol: str
    name: str
    category: Literal["index", "stock", "crypto"]
    price: float
    currency: str = "USD"
    change_pct: float
    as_of: str
    is_delayed: bool = False
    source: str
    detail_url: str


class TickerNewsItem(BaseModel):
    """A single financial news headline in the unified ticker stream."""

    headline: str
    source: str
    published_at: str
    url: str


class MarketTickerFeed(BaseModel):
    """Complete data payload for the bottom horizontal scrolling ticker."""

    status: Literal["LIVE", "DELAYED", "OFFLINE"]
    fetched_at: str
    quotes: list[TickerQuoteItem] = Field(default_factory=list)
    news: list[TickerNewsItem] = Field(default_factory=list)
    message: str = ""


# Target Market Indices (5), Popular Indian & US Stocks (8), and Crypto (2)
TRACKED_INSTRUMENTS: list[dict[str, str]] = [
    # Market Indices
    {"symbol": "^NSEI", "display": "NIFTY 50", "name": "NIFTY 50 Index (NSE India)", "category": "index", "currency": "INR"},
    {"symbol": "^BSESN", "display": "SENSEX", "name": "BSE SENSEX Index (India)", "category": "index", "currency": "INR"},
    {"symbol": "^GSPC", "display": "S&P 500", "name": "S&P 500 Index (US)", "category": "index", "currency": "USD"},
    {"symbol": "^IXIC", "display": "NASDAQ", "name": "NASDAQ Composite (US)", "category": "index", "currency": "USD"},
    {"symbol": "^DJI", "display": "DOW JONES", "name": "Dow Jones Industrial Average (US)", "category": "index", "currency": "USD"},
    # Indian & US Stocks
    {"symbol": "RELIANCE.NS", "display": "RELIANCE", "name": "Reliance Industries Ltd (NSE)", "category": "stock", "currency": "INR"},
    {"symbol": "TCS.NS", "display": "TCS", "name": "Tata Consultancy Services (NSE)", "category": "stock", "currency": "INR"},
    {"symbol": "HDFCBANK.NS", "display": "HDFCBANK", "name": "HDFC Bank Ltd (NSE)", "category": "stock", "currency": "INR"},
    {"symbol": "INFY.NS", "display": "INFY", "name": "Infosys Ltd (NSE)", "category": "stock", "currency": "INR"},
    {"symbol": "AAPL", "display": "AAPL", "name": "Apple Inc. (NASDAQ)", "category": "stock", "currency": "USD"},
    {"symbol": "NVDA", "display": "NVDA", "name": "NVIDIA Corp. (NASDAQ)", "category": "stock", "currency": "USD"},
    {"symbol": "MSFT", "display": "MSFT", "name": "Microsoft Corp. (NASDAQ)", "category": "stock", "currency": "USD"},
    {"symbol": "JPM", "display": "JPM", "name": "JPMorgan Chase & Co. (NYSE)", "category": "stock", "currency": "USD"},
    # Crypto
    {"symbol": "BTC-USD", "display": "BTC", "name": "Bitcoin (USD)", "category": "crypto", "currency": "USD"},
    {"symbol": "ETH-USD", "display": "ETH", "name": "Ethereum (USD)", "category": "crypto", "currency": "USD"},
]

_HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
        "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"
    ),
    "Accept": "application/json, application/xml, text/xml, */*",
}

_MEMORY_CACHE: tuple[float, MarketTickerFeed] | None = None


def _get_env_key(setting_val: str, *env_names: str) -> str:
    if setting_val and setting_val.strip():
        return setting_val.strip()
    for name in env_names:
        val = os.environ.get(name, "").strip()
        if val:
            return val
    env_path = Path(".env")
    if env_path.exists():
        try:
            for line in env_path.read_text().splitlines():
                line = line.strip()
                if not line or line.startswith("#") or "=" not in line:
                    continue
                k, v = line.split("=", 1)
                if k.strip() in env_names and v.strip():
                    return v.strip().strip('"').strip("'")
        except Exception:
            pass
    return ""


def _disk_cache_path() -> Path:
    settings = get_settings()
    return Path(settings.data_dir) / "ticker_cache.json"


def _format_utc_time(ts: float | int | None = None) -> str:
    dt = datetime.fromtimestamp(ts, tz=timezone.utc) if ts else datetime.now(timezone.utc)
    return dt.strftime("%Y-%m-%d %H:%M UTC")


def _quote_detail_url(symbol: str) -> str:
    return f"https://finance.yahoo.com/quote/{quote_plus(symbol)}"


def _fetch_finnhub_quote(client: httpx.Client, inst: dict[str, str], api_key: str) -> TickerQuoteItem | None:
    """Fetch real-time US stock quote from Finnhub when FINNHUB_API_KEY is configured."""
    sym = inst["symbol"]
    if sym.startswith("^") or sym.endswith(".NS") or sym.endswith("-USD"):
        return None
    try:
        resp = client.get(
            "https://finnhub.io/api/v1/quote",
            params={"symbol": sym, "token": api_key},
        )
        if resp.status_code != 200:
            return None
        data = resp.json()
        price = float(data.get("c") or 0.0)
        dp = data.get("dp")
        if price <= 0.0 or dp is None:
            return None
        ts = data.get("t") or int(time.time())
        age_sec = max(0, int(time.time()) - int(ts))
        return TickerQuoteItem(
            symbol=sym,
            display_symbol=inst["display"],
            name=inst["name"],
            category=inst["category"],  # type: ignore[arg-type]
            price=round(price, 2),
            currency=inst["currency"],
            change_pct=round(float(dp), 2),
            as_of=_format_utc_time(int(ts)),
            is_delayed=age_sec > 900,
            source="Finnhub API",
            detail_url=_quote_detail_url(sym),
        )
    except Exception:
        return None


def _fetch_yahoo_chart_quote(client: httpx.Client, inst: dict[str, str]) -> TickerQuoteItem | None:
    """Fetch quote from Yahoo Finance v8 chart metadata endpoint."""
    sym = inst["symbol"]
    url = f"https://query1.finance.yahoo.com/v8/finance/chart/{quote_plus(sym)}"
    try:
        resp = client.get(url, params={"interval": "1d", "range": "5d"}, headers=_HEADERS)
        if resp.status_code != 200:
            return None
        payload = resp.json()
        results = (payload.get("chart") or {}).get("result") or []
        if not results:
            return None
        meta = results[0].get("meta") or {}
        price = meta.get("regularMarketPrice")
        prev_close = meta.get("chartPreviousClose") or meta.get("previousClose")
        if price is None or float(price) <= 0:
            return None
        price_f = float(price)
        if prev_close and float(prev_close) > 0:
            change_pct = ((price_f - float(prev_close)) / float(prev_close)) * 100.0
        else:
            change_pct = 0.0
        mkt_time = meta.get("regularMarketTime")
        age_sec = max(0, int(time.time()) - int(mkt_time)) if mkt_time else 1200
        # Exchange quotes outside active tick or >15m old are flagged as delayed
        is_delayed = age_sec > 900 or inst["currency"] == "INR"
        return TickerQuoteItem(
            symbol=sym,
            display_symbol=inst["display"],
            name=inst["name"],
            category=inst["category"],  # type: ignore[arg-type]
            price=round(price_f, 2),
            currency=meta.get("currency") or inst["currency"],
            change_pct=round(change_pct, 2),
            as_of=_format_utc_time(int(mkt_time)) if mkt_time else _format_utc_time(),
            is_delayed=is_delayed,
            source="Yahoo Finance",
            detail_url=_quote_detail_url(sym),
        )
    except Exception:
        return None


def _fetch_coingecko_crypto(client: httpx.Client) -> dict[str, TickerQuoteItem]:
    """Fetch real-time BTC and ETH prices from CoinGecko Simple Price API."""
    out: dict[str, TickerQuoteItem] = {}
    try:
        resp = client.get(
            "https://api.coingecko.com/api/v3/simple/price",
            params={
                "ids": "bitcoin,ethereum",
                "vs_currencies": "usd",
                "include_24hr_change": "true",
                "include_last_updated_at": "true",
            },
            headers=_HEADERS,
        )
        if resp.status_code != 200:
            return out
        data = resp.json()
        mapping = [
            ("bitcoin", "BTC-USD", "BTC", "Bitcoin (USD)"),
            ("ethereum", "ETH-USD", "ETH", "Ethereum (USD)"),
        ]
        for cg_id, sym, disp, name in mapping:
            row = data.get(cg_id)
            if isinstance(row, dict) and row.get("usd"):
                ts = row.get("last_updated_at")
                out[sym] = TickerQuoteItem(
                    symbol=sym,
                    display_symbol=disp,
                    name=name,
                    category="crypto",
                    price=round(float(row["usd"]), 2),
                    currency="USD",
                    change_pct=round(float(row.get("usd_24h_change") or 0.0), 2),
                    as_of=_format_utc_time(int(ts)) if ts else _format_utc_time(),
                    is_delayed=False,
                    source="CoinGecko API",
                    detail_url=_quote_detail_url(sym),
                )
    except Exception:
        pass
    return out


def _fetch_Single_instrument(
    inst: dict[str, str],
    finnhub_key: str,
    cg_map: dict[str, TickerQuoteItem],
) -> TickerQuoteItem | None:
    sym = inst["symbol"]
    if sym in cg_map:
        return cg_map[sym]
    with httpx.Client(timeout=2.8, follow_redirects=True) as client:
        if finnhub_key:
            item = _fetch_finnhub_quote(client, inst, finnhub_key)
            if item is not None:
                return item
        return _fetch_yahoo_chart_quote(client, inst)


def _fetch_news_items(finnhub_key: str, news_api_key: str, alpha_key: str) -> list[TickerNewsItem]:
    """Fetch real financial news headlines from configured APIs or public financial RSS feeds."""
    headlines: list[TickerNewsItem] = []
    with httpx.Client(timeout=3.0, follow_redirects=True, headers=_HEADERS) as client:
        # 1. Finnhub Market News API (if key provided)
        if finnhub_key:
            try:
                resp = client.get(
                    "https://finnhub.io/api/v1/news",
                    params={"category": "general", "token": finnhub_key},
                )
                if resp.status_code == 200:
                    for item in (resp.json() or [])[:6]:
                        title = (item.get("headline") or "").strip()
                        url = (item.get("url") or "").strip()
                        if title and url:
                            ts = item.get("datetime")
                            headlines.append(
                                TickerNewsItem(
                                    headline=title,
                                    source=item.get("source") or "Finnhub Wire",
                                    published_at=_format_utc_time(int(ts)) if ts else _format_utc_time(),
                                    url=url,
                                )
                            )
                    if headlines:
                        return headlines
            except Exception:
                pass

        # 2. NewsAPI.org Top Business Headlines (if key provided)
        if news_api_key:
            try:
                resp = client.get(
                    "https://newsapi.org/v2/top-headlines",
                    params={"category": "business", "language": "en", "pageSize": 6, "apiKey": news_api_key},
                )
                if resp.status_code == 200:
                    articles = (resp.json() or {}).get("articles") or []
                    for art in articles[:6]:
                        title = (art.get("title") or "").split(" - ")[0].strip()
                        url = (art.get("url") or "").strip()
                        src = ((art.get("source") or {}).get("name") or "NewsAPI").strip()
                        pub = (art.get("publishedAt") or "")[:16].replace("T", " ") + " UTC"
                        if title and url:
                            headlines.append(
                                TickerNewsItem(
                                    headline=title,
                                    source=src,
                                    published_at=pub.strip(),
                                    url=url,
                                )
                            )
                    if headlines:
                        return headlines
            except Exception:
                pass

        # 3. Alpha Vantage News Sentiment API (if key provided)
        if alpha_key:
            try:
                resp = client.get(
                    "https://www.alphavantage.co/query",
                    params={"function": "NEWS_SENTIMENT", "topics": "financial_markets", "limit": 6, "apikey": alpha_key},
                )
                if resp.status_code == 200:
                    feed = (resp.json() or {}).get("feed") or []
                    for item in feed[:6]:
                        title = (item.get("title") or "").strip()
                        url = (item.get("url") or "").strip()
                        src = (item.get("source") or "Alpha Vantage").strip()
                        if title and url:
                            headlines.append(
                                TickerNewsItem(
                                    headline=title,
                                    source=src,
                                    published_at=_format_utc_time(),
                                    url=url,
                                )
                            )
                    if headlines:
                        return headlines
            except Exception:
                pass

        # 4. Public Financial RSS Feeds (Yahoo Finance & CNBC Finance)
        rss_urls = [
            ("Yahoo Finance", "https://finance.yahoo.com/news/rssindex"),
            ("CNBC Markets", "https://search.cnbc.com/rs/search/combinedcms/view.xml?partnerId=wrss01&id=10000664"),
        ]
        for default_source, rss_url in rss_urls:
            try:
                resp = client.get(rss_url)
                if resp.status_code != 200 or not resp.text:
                    continue
                root = ET.fromstring(resp.text)
                for item_el in root.findall(".//item")[:6]:
                    title = (item_el.findtext("title") or "").strip()
                    link = (item_el.findtext("link") or "").strip()
                    pub_raw = (item_el.findtext("pubDate") or "").strip()
                    source_el = item_el.find("source")
                    src_name = (source_el.text.strip() if source_el is not None and source_el.text else default_source)
                    pub_fmt = _format_utc_time()
                    if pub_raw:
                        try:
                            dt = parsedate_to_datetime(pub_raw).astimezone(timezone.utc)
                            pub_fmt = dt.strftime("%Y-%m-%d %H:%M UTC")
                        except Exception:
                            pub_fmt = pub_raw[:22]
                    if title and link:
                        headlines.append(
                            TickerNewsItem(
                                headline=title,
                                source=src_name,
                                published_at=pub_fmt,
                                url=link,
                            )
                        )
                if headlines:
                    return headlines
            except Exception:
                continue

    return headlines


def get_market_ticker_feed(force_refresh: bool = False) -> MarketTickerFeed:
    """Return cached or freshly fetched market quotes + financial news feed.

    Respects API rate limits via TTL caching. Never fabricates prices or news.
    """
    global _MEMORY_CACHE
    settings = get_settings()
    ttl = max(30, int(getattr(settings, "ticker_cache_ttl_seconds", 120)))
    now = time.time()

    if not force_refresh and _MEMORY_CACHE is not None:
        cached_at, cached_feed = _MEMORY_CACHE
        if now - cached_at < ttl:
            return cached_feed

    # Skip external network calls when running inside offline unit test suites unless forced
    if os.environ.get("PYTEST_CURRENT_TEST") and not force_refresh:
        offline_feed = MarketTickerFeed(
            status="OFFLINE",
            fetched_at=_format_utc_time(),
            quotes=[],
            news=[],
            message="Market data feed paused in offline test environment.",
        )
        return offline_feed

    finnhub_key = _get_env_key(getattr(settings, "finnhub_api_key", ""), "FINPULSE_FINNHUB_API_KEY", "FINNHUB_API_KEY")
    alpha_key = _get_env_key(getattr(settings, "alpha_vantage_api_key", ""), "FINPULSE_ALPHA_VANTAGE_API_KEY", "ALPHA_VANTAGE_API_KEY")
    news_key = _get_env_key(getattr(settings, "news_api_key", ""), "FINPULSE_NEWS_API_KEY", "NEWS_API_KEY")

    quotes: list[TickerQuoteItem] = []
    news: list[TickerNewsItem] = []

    try:
        with httpx.Client(timeout=2.5, follow_redirects=True) as client:
            cg_map = _fetch_coingecko_crypto(client)

        with ThreadPoolExecutor(max_workers=6) as pool:
            futures = [
                pool.submit(_fetch_Single_instrument, inst, finnhub_key, cg_map)
                for inst in TRACKED_INSTRUMENTS
            ]
            news_future = pool.submit(_fetch_news_items, finnhub_key, news_key, alpha_key)
            for fut in futures:
                try:
                    res = fut.result(timeout=4.0)
                    if res is not None:
                        quotes.append(res)
                except Exception:
                    continue
            try:
                news = news_future.result(timeout=4.0)
            except Exception:
                news = []
    except Exception:
        pass

    cache_file = _disk_cache_path()

    if quotes or news:
        any_live = any(not q.is_delayed for q in quotes)
        all_delayed = bool(quotes) and all(q.is_delayed for q in quotes)
        status: Literal["LIVE", "DELAYED", "OFFLINE"] = "DELAYED" if all_delayed or not any_live else "LIVE"
        feed = MarketTickerFeed(
            status=status,
            fetched_at=_format_utc_time(now),
            quotes=quotes,
            news=news,
            message="Connected to market & news feeds.",
        )
        _MEMORY_CACHE = (now, feed)
        try:
            cache_file.parent.mkdir(parents=True, exist_ok=True)
            cache_file.write_text(feed.model_dump_json(indent=2))
        except Exception:
            pass
        return feed

    # If live fetch failed (e.g., temporary network drop), check if we have a real cached snapshot on disk
    if cache_file.exists():
        try:
            saved = MarketTickerFeed.model_validate_json(cache_file.read_text())
            saved.status = "DELAYED"
            saved.message = f"Serving last cached market snapshot from {saved.fetched_at} (network unreachable)."
            _MEMORY_CACHE = (now, saved)
            return saved
        except Exception:
            pass

    offline_feed = MarketTickerFeed(
        status="OFFLINE",
        fetched_at=_format_utc_time(now),
        quotes=[],
        news=[],
        message="Live market & news APIs unreachable (offline mode). Configure API keys or connect to the internet.",
    )
    _MEMORY_CACHE = (now, offline_feed)
    return offline_feed
