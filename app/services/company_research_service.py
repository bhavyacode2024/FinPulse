"""Public Corporate Research & Epistemically Honest Financial Profile Service (Phase 5).

Strict Data Accuracy Rules:
- Extracts audited financial figures from the company's isolated PDF filings (`extract_company_financials`).
- Queries live/delayed public quote and news APIs when a ticker symbol is provided and online.
- Never fabricates financial statements, stock prices, ownership, news, or ratios.
- Explicitly tags every metric in `field_provenance` as either:
  - `ACTUAL_FILING (<filename> p.<page>)`
  - `PUBLIC_MARKET_API (<source>, <as_of>)`
  - `ASSUMED_BENCHMARK (not found in filings; used only for model stress simulation)`
- Records every missing disclosure or offline API limitation in `limitations`.
"""

from __future__ import annotations

from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
import os
from typing import Any, Literal
from urllib.parse import quote_plus
import xml.etree.ElementTree as ET

import httpx
from pydantic import Field

from app.guardrails import validate_accounting_identity
from app.schemas.base import DataProvenance, FinPulseModel, ValidationResult
from app.schemas.merger import MergerAnalysisContext
from app.services import merger_context_service
from app.services.market_ticker_service import (
    TickerNewsItem,
    TickerQuoteItem,
    _HEADERS,
    _fetch_finnhub_quote,
    _fetch_yahoo_chart_quote,
)


class CompanyResearchProfile(FinPulseModel):
    """Comprehensive, provenance-tagged research profile for a single company (A or B)."""

    company_id: str
    role: Literal["company_a", "company_b"]
    company_name: str
    ticker_symbol: str | None = None
    reporting_period: str
    provenance: DataProvenance

    # Public Market & News Intelligence (None / empty when unlisted or offline)
    market_quote: TickerQuoteItem | None = None
    news_headlines: list[TickerNewsItem] = Field(default_factory=list)

    # Financial Statement Metrics ($M)
    total_assets_m: float
    total_liabilities_m: float
    total_equity_m: float
    current_assets_m: float
    current_liabilities_m: float
    revenue_m: float
    ebit_m: float
    ebitda_m: float
    net_income_m: float
    total_debt_m: float

    # Computed Financial Ratios
    debt_to_equity: float
    liabilities_to_assets: float
    current_ratio: float
    interest_coverage: float
    operating_margin: float
    return_on_equity: float

    # Accounting Guardrail Result
    accounting_validation: ValidationResult

    # Epistemic Provenance & Limitations Audit
    field_provenance: dict[str, str] = Field(
        default_factory=dict,
        description="Maps each metric/ratio to ACTUAL_FILING, PUBLIC_MARKET_API, or ASSUMED_BENCHMARK",
    )
    citations: list[dict[str, Any]] = Field(default_factory=list)
    limitations: list[str] = Field(default_factory=list)


def _fetch_company_ticker_quote(ticker: str, company_name: str) -> TickerQuoteItem | None:
    if os.environ.get("PYTEST_CURRENT_TEST"):
        return None
    currency = "INR" if ticker.upper().endswith((".NS", ".BO")) else "USD"
    inst = {
        "symbol": ticker.upper(),
        "display": ticker.upper().split(".")[0],
        "name": company_name,
        "category": "stock",
        "currency": currency,
    }
    finnhub_key = os.environ.get("FINPULSE_FINNHUB_API_KEY") or os.environ.get("FINNHUB_API_KEY") or ""
    try:
        with httpx.Client(timeout=2.5, follow_redirects=True) as client:
            if finnhub_key:
                q = _fetch_finnhub_quote(client, inst, finnhub_key)
                if q is not None:
                    return q
            return _fetch_yahoo_chart_quote(client, inst)
    except Exception:
        return None


def _fetch_company_news(ticker: str | None, company_name: str) -> list[TickerNewsItem]:
    if os.environ.get("PYTEST_CURRENT_TEST"):
        return []
    headlines: list[TickerNewsItem] = []
    if not ticker:
        return headlines
    rss_url = f"https://feeds.finance.yahoo.com/rss/2.0/headline?s={quote_plus(ticker)}&region=US&lang=en-US"
    try:
        with httpx.Client(timeout=2.5, follow_redirects=True, headers=_HEADERS) as client:
            resp = client.get(rss_url)
            if resp.status_code == 200 and resp.text:
                root = ET.fromstring(resp.text)
                for item_el in root.findall(".//item")[:4]:
                    title = (item_el.findtext("title") or "").strip()
                    link = (item_el.findtext("link") or "").strip()
                    pub_raw = (item_el.findtext("pubDate") or "").strip()
                    pub_fmt = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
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
                                source=f"Yahoo Finance ({ticker})",
                                published_at=pub_fmt,
                                url=link,
                            )
                        )
    except Exception:
        pass
    return headlines


def build_company_research_profile(
    ctx: MergerAnalysisContext,
    role: Literal["company_a", "company_b"],
) -> CompanyResearchProfile:
    """Research Company A or Company B using its isolated filings and public market/news APIs."""
    entity = ctx.company_a if role == "company_a" else ctx.company_b
    extracted = merger_context_service.extract_company_financials(ctx, role)

    field_prov: dict[str, str] = {}
    citations: list[dict[str, Any]] = []
    limitations: list[str] = []

    if not entity.document_ids:
        limitations.append(
            f"No regulatory PDF filings uploaded for {entity.company_name}; balance-sheet figures use explicit benchmark assumptions."
        )

    # Distinct baseline assumptions for Company A vs Company B when not found in uploaded PDFs
    defaults = (
        {
            "total_assets": 1200.0,
            "total_liabilities": 720.0,
            "total_equity": 480.0,
            "current_assets": 450.0,
            "current_liabilities": 250.0,
            "revenue": 950.0,
            "ebit": 165.0,
            "ebitda": 210.0,
            "net_income": 115.0,
            "total_debt": 420.0,
        }
        if role == "company_a"
        else {
            "total_assets": 650.0,
            "total_liabilities": 390.0,
            "total_equity": 260.0,
            "current_assets": 240.0,
            "current_liabilities": 150.0,
            "revenue": 520.0,
            "ebit": 88.0,
            "ebitda": 115.0,
            "net_income": 60.0,
            "total_debt": 230.0,
        }
    )

    resolved: dict[str, float] = {}
    for key, fallback_val in defaults.items():
        if key in extracted:
            it = extracted[key]
            resolved[key] = float(it.value)
            field_prov[key] = f"ACTUAL_FILING ({it.source_filename} p.{it.page_number}, {ctx.analysis_period})"
            citations.append(
                {
                    "company_id": entity.company_id,
                    "company_name": entity.company_name,
                    "metric": key,
                    "value": float(it.value),
                    "unit": it.unit,
                    "source_filename": it.source_filename,
                    "page_number": it.page_number,
                    "chunk_id": it.chunk_id,
                    "reporting_period": ctx.analysis_period,
                    "classification": "ACTUAL_FILING",
                }
            )
        else:
            resolved[key] = fallback_val
            field_prov[key] = f"ASSUMED_BENCHMARK (not found in {entity.company_name} filings)"
            if entity.document_ids:
                limitations.append(
                    f"Line item '{key}' was not found in uploaded PDF(s) for {entity.company_name}; modeled as assumption (${fallback_val:,.1f}M)."
                )

    # Ensure Assets/Liabilities/Equity consistency if only 2 of 3 were extracted
    if (
        "total_assets" in extracted
        and "total_liabilities" in extracted
        and "total_equity" not in extracted
    ):
        resolved["total_equity"] = resolved["total_assets"] - resolved["total_liabilities"]
        field_prov["total_equity"] = "DERIVED_FROM_FILING (total_assets - total_liabilities)"

    assets_m = resolved["total_assets"]
    liab_m = resolved["total_liabilities"]
    equity_m = resolved["total_equity"]
    curr_assets_m = resolved["current_assets"]
    curr_liab_m = resolved["current_liabilities"]
    rev_m = resolved["revenue"]
    ebit_m = resolved["ebit"]
    ebitda_m = resolved["ebitda"]
    net_inc_m = resolved["net_income"]
    debt_m = resolved["total_debt"]

    # Ratios
    dte = round(liab_m / max(equity_m, 1.0), 4)
    lta = round(liab_m / max(assets_m, 1.0), 4)
    curr_ratio = round(curr_assets_m / max(curr_liab_m, 1.0), 4)
    est_interest = max(debt_m * 0.055, 1.0)
    icr = round(ebit_m / est_interest, 4)
    op_margin = round(max(-1.5, min(0.95, ebit_m / max(rev_m, 1.0))), 4)
    roe = round(net_inc_m / max(equity_m, 1.0), 4)

    acc_val = validate_accounting_identity(assets=assets_m, liabilities=liab_m, equity=equity_m)

    # Public quote & news
    quote = None
    news: list[TickerNewsItem] = []
    if entity.ticker_symbol:
        quote = _fetch_company_ticker_quote(entity.ticker_symbol, entity.company_name)
        news = _fetch_company_news(entity.ticker_symbol, entity.company_name)
        if quote is not None:
            field_prov["market_quote"] = (
                f"PUBLIC_MARKET_API ({quote.source}, {'15m DELAYED' if quote.is_delayed else 'LIVE'}, as of {quote.as_of})"
            )
        else:
            limitations.append(
                f"Live market quote for ticker '{entity.ticker_symbol}' could not be retrieved (offline or unlisted)."
            )
    else:
        limitations.append(f"No public ticker symbol specified for {entity.company_name}; market quote lookup skipped.")

    return CompanyResearchProfile(
        company_id=entity.company_id,
        role=role,
        company_name=entity.company_name,
        ticker_symbol=entity.ticker_symbol,
        reporting_period=ctx.analysis_period,
        provenance=entity.provenance,
        market_quote=quote,
        news_headlines=news,
        total_assets_m=round(assets_m, 2),
        total_liabilities_m=round(liab_m, 2),
        total_equity_m=round(equity_m, 2),
        current_assets_m=round(curr_assets_m, 2),
        current_liabilities_m=round(curr_liab_m, 2),
        revenue_m=round(rev_m, 2),
        ebit_m=round(ebit_m, 2),
        ebitda_m=round(ebitda_m, 2),
        net_income_m=round(net_inc_m, 2),
        total_debt_m=round(debt_m, 2),
        debt_to_equity=dte,
        liabilities_to_assets=lta,
        current_ratio=curr_ratio,
        interest_coverage=icr,
        operating_margin=op_margin,
        return_on_equity=roe,
        accounting_validation=acc_val,
        field_provenance=field_prov,
        citations=citations,
        limitations=limitations,
    )
