"""Gemini / Vertex AI Express LLM Service for FinPulse.

Supports both:
- Vertex AI Express Mode API keys (starting with 'AQ.') via aiplatform.googleapis.com
- Google AI Studio / Gemini Developer API keys (starting with 'AIza') via generativelanguage.googleapis.com

Always fails safe: if no API key is configured, or if running offline / in tests,
callers fall back to FinPulse's deterministic local engines.
"""

from __future__ import annotations

from pathlib import Path
import os
import re
from typing import Any

import httpx

from app.config import get_settings

_RUNTIME_API_KEY: str | None = None


def _dotenv_value(var_name: str) -> str:
    env_path = Path(".env")
    if not env_path.exists():
        return ""
    try:
        for line in env_path.read_text().splitlines():
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            k, v = line.split("=", 1)
            if k.strip() == var_name:
                return v.strip().strip('"').strip("'")
    except Exception:
        pass
    return ""


def set_runtime_api_key(api_key: str | None) -> None:
    """Allow the Streamlit UI to set or override the Gemini API key for the session."""
    global _RUNTIME_API_KEY
    _RUNTIME_API_KEY = api_key.strip() if api_key else None


def get_active_api_key() -> str:
    """Return the active Gemini API key from runtime override, settings, or environment."""
    if _RUNTIME_API_KEY:
        return _RUNTIME_API_KEY
    settings = get_settings()
    cfg_key = getattr(settings, "gemini_api_key", "")
    if cfg_key:
        return cfg_key.strip()
    return (
        os.environ.get("FINPULSE_GEMINI_API_KEY")
        or os.environ.get("GEMINI_API_KEY")
        or os.environ.get("GOOGLE_API_KEY")
        or _dotenv_value("FINPULSE_GEMINI_API_KEY")
        or _dotenv_value("GEMINI_API_KEY")
        or ""
    ).strip()


def is_gemini_configured() -> bool:
    """Return True if a non-empty Gemini API key is available."""
    return bool(get_active_api_key())


def _candidate_endpoints(model: str, api_key: str) -> list[str]:
    vertex_url = f"https://aiplatform.googleapis.com/v1/publishers/google/models/{model}:generateContent?key={api_key}"
    studio_url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={api_key}"
    if api_key.startswith("AQ."):
        return [vertex_url, studio_url]
    return [studio_url, vertex_url]


def generate_text(
    prompt: str,
    system_instruction: str | None = None,
    temperature: float = 0.1,
    max_output_tokens: int = 1024,
    timeout: float = 15.0,
) -> str | None:
    """Call Gemini generateContent REST endpoint and return the text response, or None on failure."""
    api_key = get_active_api_key()
    if not api_key:
        return None

    model = getattr(get_settings(), "gemini_model", "gemini-2.5-flash") or "gemini-2.5-flash"
    payload: dict[str, Any] = {
        "contents": [{"role": "user", "parts": [{"text": prompt}]}],
        "generationConfig": {
            "temperature": temperature,
            "maxOutputTokens": max_output_tokens,
        },
    }
    if system_instruction:
        payload["systemInstruction"] = {"parts": [{"text": system_instruction}]}

    for url in _candidate_endpoints(model, api_key):
        try:
            with httpx.Client(timeout=timeout) as client:
                resp = client.post(url, json=payload)
                if resp.status_code == 200:
                    data = resp.json()
                    candidates = data.get("candidates") or []
                    if candidates:
                        parts = candidates[0].get("content", {}).get("parts") or []
                        text = "".join(p.get("text", "") for p in parts).strip()
                        if text:
                            return text
        except Exception:
            continue
    return None


def _strip_code_fences(text: str) -> str:
    match = re.search(r"```(?:python)?\s*\n(.*?)```", text, flags=re.DOTALL | re.IGNORECASE)
    if match:
        return match.group(1).strip()
    return text.strip()


def synthesize_quant_python(
    user_query: str,
    extracted_items: dict[str, Any],
    citations: list[Any],
) -> str | None:
    """Use Gemini to synthesize a grounded Python script for the sandbox, or None if unavailable."""
    if not is_gemini_configured():
        return None

    items_lines = []
    for key, item in extracted_items.items():
        items_lines.append(
            f"- {key} = {item.value} ({item.unit}, from {item.source_filename} p.{item.page_number})"
        )
    items_block = "\n".join(items_lines) if items_lines else "(No structured line items extracted yet)"

    citations_lines = []
    for c in citations[:4]:
        citations_lines.append(f"[{c.source_filename} p.{c.page_number}]: {c.snippet[:240]}")
    citations_block = "\n".join(citations_lines) if citations_lines else "(No document chunks indexed yet)"

    system_instruction = (
        "You are a quantitative financial analyst writing Python 3 code for a restricted sandbox.\n"
        "Rules:\n"
        "1. Allowed imports ONLY: math, statistics, numpy (as np), pandas (as pd). Do NOT import os, sys, io, etc.\n"
        "2. Use the exact extracted filing numbers provided when available, and add an inline comment with the source filename and page number.\n"
        "3. If a required number is not in the extracted items, define it clearly with a `# ASSUMPTION:` comment.\n"
        "4. Store all final numeric metrics in a dictionary named `__result__` (values must be finite floats/ints).\n"
        "5. Print a concise summary using `print(...)`.\n"
        "6. Output ONLY valid Python code."
    )
    prompt = (
        f"Task: {user_query}\n\n"
        f"Extracted Filing Line Items:\n{items_block}\n\n"
        f"Retrieved Filing Snippets:\n{citations_block}\n\n"
        "Write the complete Python script setting `__result__`:"
    )

    raw = generate_text(prompt, system_instruction=system_instruction, temperature=0.1, max_output_tokens=900)
    if not raw:
        return None
    code = _strip_code_fences(raw)
    if "__result__" not in code:
        code += "\n__result__ = {}\n"
    return code


def answer_document_question(question: str, citations: list[Any]) -> str | None:
    """Synthesize a page-cited answer to a user question over retrieved filing chunks."""
    if not is_gemini_configured() or not citations:
        return None

    context_blocks = []
    for idx, c in enumerate(citations[:5], 1):
        snippet = getattr(c, "snippet", "") or getattr(c, "text", "")
        fname = getattr(c, "source_filename", "filing.pdf")
        page = getattr(c, "page_number", 1)
        context_blocks.append(f"Excerpt {idx} [{fname}, p.{page}]:\n{snippet}")

    system_instruction = (
        "You are an institutional financial risk analyst. Answer the user's question strictly using the provided "
        "filing excerpts. Cite every factual claim or number inline as `[filename, p.X]`. If the answer is not "
        "in the excerpts, state clearly what is missing rather than guessing."
    )
    prompt = f"Question: {question}\n\nFiling Excerpts:\n" + "\n\n".join(context_blocks)
    return generate_text(prompt, system_instruction=system_instruction, temperature=0.1, max_output_tokens=600)


def generate_cro_briefing(metrics_summary: dict[str, Any]) -> str | None:
    """Generate a concise 3-bullet Chief Risk Officer briefing from live computed engine metrics."""
    if not is_gemini_configured():
        return None

    system_instruction = (
        "You are a Chief Risk Officer (CRO) assistant. Given live quantitative outputs from FinPulse's "
        "Market Risk (Monte Carlo VaR/CVaR), Credit Risk (LightGBM PD + SHAP), Systemic Contagion (DebtRank), "
        "and AML Transaction engines, write a concise 3-bullet executive risk briefing. Use only the numbers "
        "provided; never invent metrics."
    )
    prompt = f"Live FinPulse Risk Metrics:\n{metrics_summary}\n\nWrite a 3-bullet CRO briefing:"
    return generate_text(prompt, system_instruction=system_instruction, temperature=0.15, max_output_tokens=450)
