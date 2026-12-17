"""RAG-grounded quantitative programming service for FinPulse.

Flow:
1. Pull financial line items out of the *indexed* filings (with page citations).
2. Let the user review / override each input; items not found in any filing are
   clearly marked as assumptions.
3. Build a runnable Python script from those inputs, and execute it in a restricted
   sandbox with a numeric guardrail on the outputs.

No citation or input value is invented: if nothing is indexed, citations are empty
and every input is flagged as an assumption.
"""

import builtins
from dataclasses import dataclass, field
import io
import math
import time
from contextlib import redirect_stdout
from typing import Any

import numpy as np
import pandas as pd

from app.document.financials import ExtractedItem, extract_financial_items
from app.schemas.base import DataProvenance, GuardrailAction
from app.schemas.retrieval import RetrievalMode, RetrievalQuery
from app.services import chunk_store, retrieval_service


@dataclass
class RetrievedCitation:
    source_filename: str
    page_number: int
    chunk_id: str
    score: float
    snippet: str


@dataclass
class TemplateInput:
    key: str
    label: str
    value: float
    help: str = ""
    source: ExtractedItem | None = None  # set when the value came from an indexed filing

    @property
    def assumed(self) -> bool:
        return self.source is None


@dataclass
class GroundedCodeResult:
    task_name: str
    user_query: str
    citations: list[RetrievedCitation]
    synthesized_code: str
    model_provenance: DataProvenance
    explanation: str
    notes: list[str] = field(default_factory=list)


@dataclass
class CodeExecutionOutput:
    success: bool
    stdout: str
    metrics: dict[str, Any]
    guardrail_action: GuardrailAction
    guardrail_message: str
    execution_time_ms: float
    error: str | None = None


# (key, label, fallback assumption, help text). Filing-derived keys are resolved from indexed chunks.
_INPUT_SPECS: dict[str, list[tuple[str, str, float, str]]] = {
    "altman_z": [
        ("current_assets", "Current assets", 1150.0, "Balance sheet"),
        ("current_liabilities", "Current liabilities", 700.0, "Balance sheet"),
        ("total_assets", "Total assets", 3850.0, "Balance sheet"),
        ("retained_earnings", "Retained earnings", 1120.0, "Equity section"),
        ("ebit", "EBIT / operating income", 420.0, "Income statement"),
        ("market_value_equity", "Market value of equity", 4800.0, "Not in a filing: market cap, supply as assumption"),
        ("total_liabilities", "Total liabilities", 2100.0, "Balance sheet"),
        ("revenue", "Revenue / sales", 5200.0, "Income statement"),
    ],
    "covenant_stress": [
        ("total_debt", "Total debt", 1450.0, "Debt footnote"),
        ("ebitda", "EBITDA", 380.0, "EBIT + depreciation (derived when both are found)"),
        ("base_rate", "Current effective interest rate (decimal)", 0.055, "Interest expense / debt when both are found"),
        ("max_leverage", "Max Debt/EBITDA covenant", 4.25, "Credit agreement term: assumption"),
        ("min_icr", "Min interest coverage covenant", 2.5, "Credit agreement term: assumption"),
    ],
    "dupont_roe": [
        ("net_income", "Net income", 485.0, "Income statement"),
        ("revenue", "Revenue", 4250.0, "Income statement"),
        ("total_assets", "Total assets", 3850.0, "Balance sheet"),
        ("total_equity", "Shareholders' equity", 1750.0, "Balance sheet"),
    ],
    "heavy_tail_var": [
        ("portfolio_value", "Portfolio value ($)", 10_000_000.0, "Your portfolio: assumption"),
        ("annual_vol", "Annualised volatility (decimal)", 0.22, "Market estimate: assumption"),
        ("skewness", "Return skewness", -0.42, "Market estimate: assumption"),
        ("kurtosis", "Return kurtosis (normal = 3)", 4.85, "Market estimate: assumption"),
    ],
}

QUANT_TEMPLATES: dict[str, dict[str, str]] = {
    "altman_z": {
        "title": "Altman Z-Score Distress Predictor",
        "query": "working capital total assets retained earnings EBIT liabilities sales",
        "doc_hint": "Balance sheet and income statement",
        "description": "Classic 5-factor Altman Z-Score from statement items; estimates bankruptcy risk.",
    },
    "covenant_stress": {
        "title": "Debt Covenant & Interest Coverage Stress",
        "query": "senior credit facility debt covenant EBITDA interest expense",
        "doc_hint": "Debt / financing footnote",
        "description": "Shocks the interest rate by +0 to +400 bps and checks interest-coverage and leverage covenants.",
    },
    "dupont_roe": {
        "title": "DuPont 3-Step ROE Decomposition",
        "query": "net income revenue total assets shareholders equity",
        "doc_hint": "Income statement and balance sheet",
        "description": "ROE = profit margin x asset turnover x equity multiplier.",
    },
    "heavy_tail_var": {
        "title": "Cornish-Fisher Tail VaR",
        "query": "portfolio volatility market risk skewness kurtosis value at risk",
        "doc_hint": "Market risk disclosures (Item 7A)",
        "description": "99% VaR adjusted for skewness and kurtosis using the Cornish-Fisher expansion.",
    },
}

_ALLOWED_IMPORTS = {"numpy", "pandas", "math", "scipy", "statistics", "datetime", "decimal", "fractions"}


def _safe_import(name, globals=None, locals=None, fromlist=(), level=0):
    if name.split(".")[0] not in _ALLOWED_IMPORTS:
        raise ImportError(f"Import of '{name.split('.')[0]}' is not allowed in the sandbox")
    return builtins.__import__(name, globals, locals, fromlist, level)


_SAFE_BUILTIN_NAMES = [
    "abs", "all", "any", "bool", "dict", "divmod", "enumerate", "filter", "float", "int", "isinstance",
    "len", "list", "map", "max", "min", "pow", "print", "range", "repr", "reversed", "round", "set",
    "sorted", "str", "sum", "tuple", "zip", "Exception", "ValueError", "ZeroDivisionError",
    "AssertionError", "ArithmeticError", "TypeError", "KeyError",
]
_SAFE_BUILTINS: dict[str, Any] = {n: getattr(builtins, n) for n in _SAFE_BUILTIN_NAMES}
_SAFE_BUILTINS["__import__"] = _safe_import


def _fmt(v: float) -> str:
    return repr(float(v))


class RAGProgrammingService:
    def indexed_items(self) -> dict[str, ExtractedItem]:
        try:
            return extract_financial_items(chunk_store.get_all_chunks())
        except Exception:
            return {}

    def get_inputs(self, template_key: str) -> list[TemplateInput]:
        """Resolve each template input from indexed filings, falling back to flagged assumptions."""
        items = self.indexed_items()
        derived: dict[str, tuple[float, ExtractedItem]] = {}
        if "ebit" in items and "depreciation" in items:
            derived["ebitda"] = (items["ebit"].value + items["depreciation"].value, items["ebit"])
        elif "ebit" in items:
            derived["ebitda"] = (items["ebit"].value, items["ebit"])
        if "interest_expense" in items and "total_debt" in items and items["total_debt"].value:
            derived["base_rate"] = (items["interest_expense"].value / items["total_debt"].value, items["interest_expense"])

        out: list[TemplateInput] = []
        for key, label, fallback, help_text in _INPUT_SPECS[template_key]:
            if key in derived:
                value, src = derived[key]
                out.append(TemplateInput(key, label, value, help_text, src))
            elif key in items:
                out.append(TemplateInput(key, label, items[key].value, help_text, items[key]))
            else:
                out.append(TemplateInput(key, label, fallback, help_text, None))
        return out

    def retrieve_context_for_query(self, query: str, top_k: int = 3) -> list[RetrievedCitation]:
        """Hybrid retrieval over indexed filings. Returns [] when nothing is indexed or retrieval is unavailable."""
        try:
            resp = retrieval_service.search(RetrievalQuery(query=query, top_k=top_k, mode=RetrievalMode.HYBRID))
        except Exception:
            return []
        return [
            RetrievedCitation(r.source_filename, r.page_number, r.chunk_id, r.score, r.text)
            for r in resp.results
        ]

    @staticmethod
    def _citations_from_inputs(inputs: list[TemplateInput]) -> list[RetrievedCitation]:
        seen, out = set(), []
        for i in inputs:
            if i.source and i.source.chunk_id not in seen:
                seen.add(i.source.chunk_id)
                out.append(RetrievedCitation(i.source.source_filename, i.source.page_number, i.source.chunk_id, 1.0, i.source.quote))
        return out

    # ---------- script builders ----------
    @staticmethod
    def _src(i: TemplateInput) -> str:
        if i.source:
            return f"source: {i.source.source_filename} p.{i.source.page_number} ({i.source.unit})"
        return "ASSUMPTION: not found in indexed filings"

    def build_script(self, template_key: str, inputs: list[TemplateInput]) -> str:
        lines = [f"# {QUANT_TEMPLATES[template_key]['title']}", "# Inputs below are traceable: filing values cite file/page; the rest are marked ASSUMPTION."]
        for i in inputs:
            lines.append(f"{i.key} = {_fmt(i.value)}  # {i.label} - {self._src(i)}")
        lines.append("")
        builder = getattr(self, f"_body_{template_key}")
        lines.extend(builder())
        return "\n".join(lines) + "\n"

    @staticmethod
    def _body_altman_z() -> list[str]:
        return [
            "import numpy as np",
            "",
            "working_capital = current_assets - current_liabilities",
            "x1 = working_capital / total_assets",
            "x2 = retained_earnings / total_assets",
            "x3 = ebit / total_assets",
            "x4 = market_value_equity / total_liabilities",
            "x5 = revenue / total_assets",
            "z_score = 1.2 * x1 + 1.4 * x2 + 3.3 * x3 + 0.6 * x4 + 0.999 * x5",
            "",
            "if z_score > 2.99:",
            '    zone = "SAFE ZONE (low distress risk)"',
            "elif z_score >= 1.81:",
            '    zone = "GREY ZONE (moderate insolvency alert)"',
            "else:",
            '    zone = "DISTRESS ZONE (high default probability)"',
            "",
            'print(f"Altman Z-Score: {z_score:.3f}")',
            'print(f"Zone: {zone}")',
            'print(f"Working capital / assets (X1): {x1:.2%}")',
            'print(f"EBIT / assets (X3): {x3:.2%}")',
            'print(f"Market equity / liabilities (X4): {x4:.2f}x")',
            "",
            "__result__ = {",
            '    "altman_z_score": round(float(z_score), 3),',
            '    "distress_zone": zone,',
            '    "ebit_return_on_assets": round(float(x3), 4),',
            '    "equity_to_liabilities": round(float(x4), 2),',
            "}",
        ]

    @staticmethod
    def _body_covenant_stress() -> list[str]:
        return [
            "interest_expense = total_debt * base_rate",
            "leverage = total_debt / ebitda",
            "rows = []",
            "for bps in [0, 100, 200, 300, 400]:",
            "    rate = base_rate + bps / 10_000.0",
            "    interest = total_debt * rate",
            "    icr = ebitda / interest",
            "    breached = icr < min_icr or leverage > max_leverage",
            '    rows.append({"rate_shock_bps": bps, "effective_rate": f"{rate:.2%}", "annual_interest": round(interest, 2), "interest_coverage_ratio": round(icr, 2), "covenant_breached": breached})',
            "",
            "baseline_icr = ebitda / interest_expense",
            "# Highest rate at which ICR still meets the covenant, and the headroom over today's rate",
            "max_rate = ebitda / (min_icr * total_debt)",
            "headroom_bps = (max_rate - base_rate) * 10_000.0",
            'print(f"Baseline ICR: {baseline_icr:.2f}x (min {min_icr:.2f}x); leverage {leverage:.2f}x (max {max_leverage:.2f}x)")',
            "for r in rows:",
            '    flag = " [BREACH]" if r["covenant_breached"] else " [PASS]"',
            '    print(f"+{r[\'rate_shock_bps\']:>3} bps -> ICR {r[\'interest_coverage_ratio\']:.2f}x{flag}")',
            'print(f"Rate headroom before ICR covenant breach: {headroom_bps:.0f} bps")',
            "",
            "__result__ = {",
            '    "baseline_icr": round(float(baseline_icr), 2),',
            '    "leverage_ratio": round(float(leverage), 2),',
            '    "rate_headroom_bps": round(float(headroom_bps), 1),',
            '    "scenario_table": rows,',
            "}",
        ]

    @staticmethod
    def _body_dupont_roe() -> list[str]:
        return [
            "profit_margin = net_income / revenue",
            "asset_turnover = revenue / total_assets",
            "equity_multiplier = total_assets / total_equity",
            "roe_dupont = profit_margin * asset_turnover * equity_multiplier",
            "roe_direct = net_income / total_equity",
            "assert abs(roe_dupont - roe_direct) < 1e-9, 'DuPont decomposition mismatch'",
            'print(f"ROE: {roe_direct:.2%}")',
            'print(f"Net profit margin: {profit_margin:.2%}")',
            'print(f"Asset turnover: {asset_turnover:.3f}x")',
            'print(f"Equity multiplier: {equity_multiplier:.2f}x")',
            "",
            "__result__ = {",
            '    "return_on_equity": round(float(roe_direct), 4),',
            '    "net_profit_margin": round(float(profit_margin), 4),',
            '    "asset_turnover": round(float(asset_turnover), 3),',
            '    "equity_multiplier": round(float(equity_multiplier), 2),',
            "}",
        ]

    @staticmethod
    def _body_heavy_tail_var() -> list[str]:
        return [
            "import numpy as np",
            "import scipy.stats as stats",
            "",
            "confidence_level = 0.99",
            "daily_vol = annual_vol / np.sqrt(252)",
            "z = stats.norm.ppf(confidence_level)",
            "excess_k = kurtosis - 3.0",
            "z_cf = (z",
            "        + (skewness / 6.0) * (z**2 - 1.0)",
            "        + (excess_k / 24.0) * (z**3 - 3.0 * z)",
            "        - ((2.0 * skewness**2) / 36.0) * (2.0 * z**3 - 5.0 * z))",
            "gaussian_var = portfolio_value * z * daily_vol",
            "cf_var = portfolio_value * z_cf * daily_vol",
            "premium = cf_var - gaussian_var",
            'print(f"Gaussian 99% 1-day VaR: ${gaussian_var:,.2f}")',
            'print(f"Cornish-Fisher 99% VaR: ${cf_var:,.2f}")',
            'print(f"Fat-tail premium: ${premium:,.2f} ({premium / gaussian_var:+.1%})")',
            "",
            "__result__ = {",
            '    "gaussian_var_99": round(float(gaussian_var), 2),',
            '    "cornish_fisher_var_99": round(float(cf_var), 2),',
            '    "tail_risk_premium_pct": round(float(premium / gaussian_var), 4),',
            '    "adjusted_z": round(float(z_cf), 3),',
            "}",
        ]

    # ---------- public synthesis API ----------
    def synthesize_grounded_code(
        self,
        template_key: str | None = None,
        custom_query: str | None = None,
        overrides: dict[str, float] | None = None,
        use_gemini: bool = False,
    ) -> GroundedCodeResult:
        from app.services import gemini_service

        if template_key and template_key in QUANT_TEMPLATES:
            tpl = QUANT_TEMPLATES[template_key]
            inputs = self.get_inputs(template_key)
            for i in inputs:
                if overrides and i.key in overrides and overrides[i.key] != i.value:
                    i.value = float(overrides[i.key])
                    i.source = None  # user changed it: no longer traceable to the filing
            citations = self.retrieve_context_for_query(tpl["query"]) or self._citations_from_inputs(inputs)
            notes = []
            assumed = [i.label for i in inputs if i.assumed]
            if assumed:
                notes.append("Assumed (not found in filings): " + ", ".join(assumed))
            if not citations:
                notes.append("No documents are indexed. Upload a filing in the sidebar to ground these inputs.")
            synthesized = None
            if use_gemini and gemini_service.is_gemini_configured():
                synthesized = gemini_service.synthesize_quant_python(
                    user_query=f"{tpl['title']}: {tpl['description']}",
                    extracted_items=self.indexed_items(),
                    citations=citations,
                )
            return GroundedCodeResult(
                task_name=tpl["title"],
                user_query=tpl["query"],
                citations=citations,
                synthesized_code=synthesized or self.build_script(template_key, inputs),
                model_provenance=DataProvenance.PROTOTYPE,
                explanation=tpl["description"],
                notes=notes,
            )

        # Custom query: liquidity/solvency ratios from whatever the indexed filings contain.
        query_text = custom_query or "liquidity and solvency ratios from balance sheet"
        items = self.indexed_items()
        citations = self.retrieve_context_for_query(query_text) or [
            RetrievedCitation(i.source_filename, i.page_number, i.chunk_id, 1.0, i.quote) for i in items.values()
        ][:3]
        if use_gemini and gemini_service.is_gemini_configured():
            gemini_code = gemini_service.synthesize_quant_python(
                user_query=query_text,
                extracted_items=items,
                citations=citations,
            )
            if gemini_code:
                return GroundedCodeResult(
                    task_name=f"Gemini Quant: {query_text[:40]}",
                    user_query=query_text,
                    citations=citations,
                    synthesized_code=gemini_code,
                    model_provenance=DataProvenance.PROTOTYPE,
                    explanation="Synthesized by Gemini 2.5 Flash grounded on extracted filing items.",
                    notes=[],
                )
        lines = [f"# Custom analysis for: {query_text}", "# Only line items actually found in indexed filings are used."]
        for key in ("current_assets", "current_liabilities", "total_assets", "total_liabilities", "total_equity", "ebit"):
            if key in items:
                it = items[key]
                lines.append(f"{key} = {_fmt(it.value)}  # source: {it.source_filename} p.{it.page_number} ({it.unit})")
        found = {k for k in items}
        body = ["", "__result__ = {}"]
        if {"current_assets", "current_liabilities"} <= found:
            body += [
                "working_capital = current_assets - current_liabilities",
                "current_ratio = current_assets / current_liabilities",
                'print(f"Working capital: {working_capital:,.1f}")',
                'print(f"Current ratio: {current_ratio:.2f}x")',
                '__result__["working_capital"] = round(float(working_capital), 2)',
                '__result__["current_ratio"] = round(float(current_ratio), 2)',
            ]
        if {"total_liabilities", "total_assets"} <= found:
            body += [
                "debt_to_assets = total_liabilities / total_assets",
                'print(f"Liabilities / assets: {debt_to_assets:.2%}")',
                '__result__["liabilities_to_assets"] = round(float(debt_to_assets), 4)',
            ]
        if {"total_liabilities", "total_equity"} <= found:
            body += [
                "leverage = total_liabilities / total_equity",
                'print(f"Liabilities / equity: {leverage:.2f}x")',
                '__result__["liabilities_to_equity"] = round(float(leverage), 3)',
            ]
        if {"total_assets", "total_liabilities", "total_equity"} <= found:
            body += [
                "gap = total_assets - (total_liabilities + total_equity)",
                'print(f"Accounting identity gap (should be 0): {gap:,.2f}")',
                '__result__["accounting_identity_gap"] = round(float(gap), 4)',
            ]
        notes = []
        if len(body) == 2:
            body += ['print("No usable line items were found in the indexed filings for this query.")']
            notes.append("No matching line items were extracted. Upload a filing with a balance sheet table.")
        return GroundedCodeResult(
            task_name=f"Custom: {query_text[:40]}",
            user_query=query_text,
            citations=citations,
            synthesized_code="\n".join(lines + body) + "\n",
            model_provenance=DataProvenance.PROTOTYPE,
            explanation="Ratios computed only from line items extracted from indexed filings.",
            notes=notes,
        )

    def execute_code_sandbox(self, code_str: str) -> CodeExecutionOutput:
        """Run code with a restricted namespace (allow-listed imports/builtins). Not a hardened sandbox."""
        start = time.perf_counter()
        buffer = io.StringIO()
        namespace: dict[str, Any] = {
            "__builtins__": _SAFE_BUILTINS,
            "np": np,
            "numpy": np,
            "pd": pd,
            "pandas": pd,
            "math": math,
        }
        try:
            with redirect_stdout(buffer):
                exec(code_str, namespace)
            elapsed_ms = (time.perf_counter() - start) * 1000.0
            result = namespace.get("__result__", {})
            if not isinstance(result, dict):
                result = {"raw_result": str(result)}

            action, message = GuardrailAction.PASS, "All numeric outputs are finite."
            for k, val in result.items():
                if isinstance(val, (int, float)) and (math.isnan(val) or math.isinf(val)):
                    action, message = GuardrailAction.BLOCK, f"Guardrail alert: '{k}' is non-finite ({val})."
                    break
            return CodeExecutionOutput(True, buffer.getvalue(), result, action, message, round(elapsed_ms, 2))
        except Exception as exc:
            elapsed_ms = (time.perf_counter() - start) * 1000.0
            return CodeExecutionOutput(
                False, buffer.getvalue(), {}, GuardrailAction.BLOCK,
                f"Execution terminated: {type(exc).__name__}: {exc}", round(elapsed_ms, 2), str(exc),
            )


rag_programming_service = RAGProgrammingService()
