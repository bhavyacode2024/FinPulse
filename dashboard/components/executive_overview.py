"""Executive Overview Component for FinPulse Dashboard — Glassy Dashboard V2 Replica.

Matches the exact warm champagne & emerald frosted-glass Bento layout from the user's reference image
with high-contrast crisp white (#ffffff), warm ivory (#e7e5e4), and emerald (#34d399) typography:
- Frosted glass shell with left vertical icon rail & "Good morning" header
- Left Column: Total Portfolio Exposure card (with Stress Test / Audit buttons + 3 sub-wallets),
  VaR Limit Utilization progress bar card, and Active Risk Engine cards ("My Cards" style)
- Center Column: 2x2 StatsCard grid (Hero Emerald/Teal card + 3 frosted glass cards)
- Right Column: Stacked emerald/slate vertical bar chart card
- Bottom-Right Wide Card: "Recent Activities" frosted glass table

Every metric displayed is computed live by FinPulse's risk engines (nothing is hardcoded).
"""

from __future__ import annotations

import re
import streamlit as st

from dashboard import live_metrics as lm
from dashboard.components.live_broadcast import render_executive_live_broadcast_card
from dashboard.theme import badge_synthetic_data


def _build_vertical_bars_svg(banks: list[str], distress: list[float]) -> str:
    """Build a crisp, zero-flicker stacked bar chart matching the 'Total Income / Profit & Loss' card."""
    bars_html: list[str] = []
    for b, d in zip(banks, distress):
        label = b.replace("bank_", "").title()[:5]
        # d is distress in [0, 1]; buffer is (1 - d)
        dist_h = max(8, int(round(d * 88)))
        buf_h = max(8, int(round((1.0 - d) * 62)))
        bars_html.append(
            f'<div style="display:flex;flex-direction:column;align-items:center;justify-content:flex-end;height:155px;flex:1;gap:3px;">'
            f'<div style="width:18px;height:{buf_h}px;background:linear-gradient(180deg,#34d399,#10b981);border-radius:5px 5px 2px 2px;" title="{label} Resilient Buffer: {(1-d)*100:.0f}%"></div>'
            f'<div style="width:18px;height:{dist_h}px;background:rgba(255,255,255,0.28);border:1px solid rgba(255,255,255,0.40);border-radius:2px 2px 5px 5px;" title="{label} DebtRank Distress: {d*100:.0f}%"></div>'
            f'<span style="font-size:0.68rem;font-weight:700;color:#e7e5e4;margin-top:4px;">{label}</span>'
            f"</div>"
        )
    return (
        '<div style="display:flex;align-items:flex-end;justify-content:space-between;gap:8px;'
        'padding:12px 10px 4px 10px;border-top:1px dashed rgba(255,255,255,0.18);margin-top:8px;">'
        + "".join(bars_html)
        + "</div>"
    )


def render_executive_overview(key_prefix: str = "") -> None:
    market = lm.get_market_result()
    credit = lm.get_credit_result()
    systemic = lm.get_systemic_result()
    aml = lm.get_transaction_result()
    capital_ratio = lm.network_capital_ratio()
    docs_count = lm.indexed_document_count()

    # VaR Limit utilization (reference watchlist threshold = 7.5% of portfolio)
    var_limit = round(market.portfolio_value * 0.075, 2)
    util_pct = min(100.0, max(4.0, (market.var_amount / max(var_limit, 1.0)) * 100.0))

    banks = list(systemic.final_distress.keys())
    distress = [systemic.final_distress[b] for b in banks]
    bars_markup = _build_vertical_bars_svg(banks, distress)

    aml_flagged = len(aml.flagged_subgraphs)
    ts_credit = lm.get_timestamp("credit_eval_result")
    ts_market = lm.get_timestamp("market_risk_result")
    ts_sys = lm.get_timestamp("systemic_risk_result")
    ts_aml = lm.get_timestamp("transaction_result")

    # Construct the complete Glassy Dashboard V2 Bento Layout (High-Contrast White/Ivory/Emerald on Smoked Champagne Glass)
    bento_html = f"""
<div class="gv2-shell">
  <div style="display:flex;gap:18px;align-items:stretch;">
    <div style="display:flex;flex-direction:column;align-items:center;justify-content:space-between;
                background:rgba(255,255,255,0.10);border:1px solid rgba(255,255,255,0.24);
                border-radius:9999px;padding:12px 7px;width:42px;flex-shrink:0;
                box-shadow:0 8px 24px rgba(0,0,0,0.25);">
      <div style="display:flex;flex-direction:column;align-items:center;gap:14px;">
        <div style="width:28px;height:28px;border-radius:50%;background:linear-gradient(135deg,#118a70,#0d9488);color:#ffffff;display:flex;align-items:center;justify-content:center;font-size:0.82rem;box-shadow:0 2px 8px rgba(17,138,112,0.45);">⚡</div>
        <span style="font-size:0.82rem;" title="Executive Overview">🏠</span>
        <span style="font-size:0.82rem;opacity:0.85;" title="Document Evidence ({docs_count} indexed)">📄</span>
        <span style="font-size:0.82rem;opacity:0.85;" title="Credit Risk">💳</span>
        <span style="font-size:0.82rem;opacity:0.85;" title="Market VaR">📈</span>
        <span style="font-size:0.82rem;opacity:0.85;" title="Systemic Contagion">🌐</span>
      </div>
      <div style="font-size:0.80rem;opacity:0.85;">⚙️</div>
    </div>

    <div style="flex:1;min-width:0;">
      <div style="margin-bottom:16px;">
        <div style="font-size:1.65rem;font-weight:800;color:#ffffff;letter-spacing:-0.02em;line-height:1.2;">
          Good morning, FinPulse CRO
        </div>
        <div style="font-size:0.82rem;color:#d6d3d1;margin-top:3px;">
          Stay on top of your risk engines, regulatory filings, and systemic exposures.
        </div>
      </div>

      <div class="gv2-grid-top">

        <div class="gv2-card" style="display:flex;flex-direction:column;justify-content:space-between;">
          <div>
            <div style="display:flex;align-items:center;justify-content:space-between;margin-bottom:4px;">
              <span style="font-size:0.78rem;font-weight:600;color:#d6d3d1;">Total Portfolio Value</span>
              <span style="background:rgba(255,255,255,0.14);border:1px solid rgba(255,255,255,0.28);border-radius:9999px;padding:2px 9px;font-size:0.68rem;font-weight:700;color:#ffffff;">🇺🇸 USD ▾</span>
            </div>
            <div style="font-size:1.95rem;font-weight:800;color:#ffffff;letter-spacing:-0.03em;line-height:1.15;">
              ${market.portfolio_value:,.2f}
            </div>
            <div style="margin-top:5px;margin-bottom:12px;">
              <span class="gv2-pill-green">↗ {market.confidence_level:.0%} Conf.</span>
              <span style="font-size:0.70rem;color:#d6d3d1;margin-left:6px;">{market.num_simulations:,} MC paths</span>
            </div>
            <div style="display:flex;gap:8px;margin-bottom:14px;">
              <div class="gv2-btn-dark">↗ Stress Test</div>
              <div class="gv2-btn-light">↙ Audit 10-K</div>
            </div>
          </div>

          <div>
            <div style="font-size:0.72rem;font-weight:700;color:#f8fafc;margin-bottom:7px;">
              Wallets <span style="color:#d6d3d1;font-weight:500;">| Total 3 tail metrics</span>
            </div>
            <div style="display:grid;grid-template-columns:1fr 1fr 1fr;gap:7px;">
              <div class="gv2-subwallet">
                <div style="font-size:0.65rem;font-weight:700;color:#e7e5e4;">🇺🇸 VaR ({market.confidence_level:.0%})</div>
                <div style="font-size:0.82rem;font-weight:800;color:#ffffff;margin-top:3px;">${market.var_amount:,.0f}</div>
                <div style="font-size:0.62rem;color:#d6d3d1;">Limit</div>
                <span class="gv2-pill-green" style="font-size:0.60rem;padding:1px 6px;margin-top:2px;">{market.var_percentage:.2f}%</span>
              </div>
              <div class="gv2-subwallet">
                <div style="font-size:0.65rem;font-weight:700;color:#e7e5e4;">🇪🇺 CVaR Tail</div>
                <div style="font-size:0.82rem;font-weight:800;color:#ffffff;margin-top:3px;">${market.cvar_amount:,.0f}</div>
                <div style="font-size:0.62rem;color:#d6d3d1;">Shortfall</div>
                <span class="gv2-pill-amber" style="font-size:0.60rem;padding:1px 6px;margin-top:2px;">{market.cvar_percentage:.2f}%</span>
              </div>
              <div class="gv2-subwallet">
                <div style="font-size:0.65rem;font-weight:700;color:#e7e5e4;">🇬🇧 Worst Loss</div>
                <div style="font-size:0.82rem;font-weight:800;color:#ffffff;margin-top:3px;">${market.worst_case_loss:,.0f}</div>
                <div style="font-size:0.62rem;color:#d6d3d1;">Extreme</div>
                <span class="gv2-pill-green" style="font-size:0.60rem;padding:1px 6px;margin-top:2px;">σ {market.effective_volatility:.0%}</span>
              </div>
            </div>
          </div>
        </div>

        <div style="display:grid;grid-template-columns:1fr 1fr;grid-template-rows:1fr 1fr;gap:12px;">
          <div class="gv2-hero-card" style="display:flex;flex-direction:column;justify-content:space-between;">
            <div style="display:flex;align-items:center;justify-content:space-between;">
              <span style="font-size:0.78rem;font-weight:600;color:rgba(255,255,255,0.92);">Capital Ratio</span>
              <span class="gv2-icon-circle-hero">↗</span>
            </div>
            <div style="font-size:1.75rem;font-weight:800;color:#ffffff;letter-spacing:-0.02em;margin:6px 0;">
              {capital_ratio:.2%}
            </div>
            <div>
              <span class="gv2-pill-hero">↗ +Basel III</span>
              <span style="font-size:0.68rem;color:rgba(255,255,255,0.90);margin-left:4px;">5-bank buffer</span>
            </div>
          </div>

          <div class="gv2-card" style="display:flex;flex-direction:column;justify-content:space-between;">
            <div style="display:flex;align-items:center;justify-content:space-between;">
              <span style="font-size:0.78rem;font-weight:600;color:#d6d3d1;">Expected Shortfall</span>
              <span class="gv2-icon-circle">💲</span>
            </div>
            <div style="font-size:1.65rem;font-weight:800;color:#ffffff;letter-spacing:-0.02em;margin:6px 0;">
              ${market.cvar_amount:,.0f}
            </div>
            <div>
              <span class="gv2-pill-amber">↘ {market.cvar_percentage:.2f}%</span>
              <span style="font-size:0.68rem;color:#d6d3d1;margin-left:4px;">99% CVaR</span>
            </div>
          </div>

          <div class="gv2-card" style="display:flex;flex-direction:column;justify-content:space-between;">
            <div style="display:flex;align-items:center;justify-content:space-between;">
              <span style="font-size:0.78rem;font-weight:600;color:#d6d3d1;">Credit Score</span>
              <span class="gv2-icon-circle">🛡️</span>
            </div>
            <div style="font-size:1.65rem;font-weight:800;color:#ffffff;letter-spacing:-0.02em;margin:6px 0;">
              {credit.credit_score}
            </div>
            <div>
              <span class="gv2-pill-green">↗ Grade {credit.rating_tier}</span>
              <span style="font-size:0.68rem;color:#d6d3d1;margin-left:4px;">PD {credit.default_probability:.1%}</span>
            </div>
          </div>

          <div class="gv2-card" style="display:flex;flex-direction:column;justify-content:space-between;">
            <div style="display:flex;align-items:center;justify-content:space-between;">
              <span style="font-size:0.78rem;font-weight:600;color:#d6d3d1;">Contagion Blast</span>
              <span class="gv2-icon-circle">🏦</span>
            </div>
            <div style="font-size:1.65rem;font-weight:800;color:#ffffff;letter-spacing:-0.02em;margin:6px 0;">
              {systemic.metrics.blast_radius} Banks
            </div>
            <div>
              <span class="gv2-pill-amber">↘ SVI {systemic.metrics.systemic_vulnerability_index:.2f}</span>
              <span style="font-size:0.68rem;color:#d6d3d1;margin-left:4px;">DebtRank</span>
            </div>
          </div>
        </div>

        <div class="gv2-card" style="display:flex;flex-direction:column;justify-content:space-between;">
          <div>
            <div style="font-size:0.92rem;font-weight:800;color:#ffffff;">Systemic Distress Profile</div>
            <div style="font-size:0.70rem;color:#d6d3d1;margin-bottom:8px;">
              View capital buffer vs DebtRank distress across institutions
            </div>
            <div style="display:flex;align-items:center;justify-content:space-between;font-size:0.72rem;font-weight:700;color:#e7e5e4;">
              <span>Buffer &amp; Distress</span>
              <span>
                <span style="color:#34d399;">●</span> Buffer &nbsp;
                <span style="color:rgba(255,255,255,0.65);">●</span> Distress
              </span>
            </div>
          </div>
          {bars_markup}
        </div>

      </div>

      <div class="gv2-grid-bottom">

        <div style="display:flex;flex-direction:column;gap:12px;">
          <div class="gv2-card" style="padding:14px 18px;">
            <div style="font-size:0.80rem;font-weight:700;color:#ffffff;margin-bottom:8px;">
              Portfolio VaR Limit Utilization
            </div>
            <div style="width:100%;height:9px;background:rgba(255,255,255,0.16);border-radius:9999px;overflow:hidden;margin-bottom:7px;">
              <div style="width:{util_pct:.1f}%;height:100%;background:linear-gradient(90deg,#118a70,#34d399);border-radius:9999px;"></div>
            </div>
            <div style="display:flex;justify-content:space-between;font-size:0.72rem;font-weight:700;color:#ffffff;">
              <span>${market.var_amount:,.2f} <span style="font-weight:400;color:#d6d3d1;">used</span></span>
              <span>${var_limit:,.2f}</span>
            </div>
          </div>

          <div class="gv2-card" style="padding:14px 18px;">
            <div style="display:flex;align-items:center;justify-content:space-between;margin-bottom:10px;">
              <span style="font-size:0.80rem;font-weight:700;color:#ffffff;">💳 Active Risk Engines</span>
              <span style="background:rgba(255,255,255,0.14);border:1px solid rgba(255,255,255,0.28);border-radius:9999px;padding:2px 9px;font-size:0.68rem;font-weight:700;color:#ffffff;">+ {docs_count} PDFs</span>
            </div>
            <div style="display:grid;grid-template-columns:1fr 1fr;gap:8px;">
              <div style="background:linear-gradient(135deg,#27272a,#18181b);border:1px solid rgba(255,255,255,0.22);color:#ffffff;border-radius:14px;padding:11px 12px;box-shadow:0 8px 18px rgba(0,0,0,0.35);">
                <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:12px;">
                  <span style="font-size:0.62rem;color:#d6d3d1;font-weight:700;">LIGHTGBM + SHAP</span>
                  <span style="font-size:0.75rem;">🔴🟠</span>
                </div>
                <div style="font-size:0.82rem;font-weight:800;color:#ffffff;">Grade {credit.rating_tier}</div>
                <div style="font-size:0.66rem;color:#d6d3d1;">PD {credit.default_probability:.2%}</div>
              </div>
              <div style="background:linear-gradient(135deg,#118a70,#0d9488);border:1px solid rgba(255,255,255,0.40);color:#ffffff;border-radius:14px;padding:11px 12px;box-shadow:0 8px 18px rgba(16,185,129,0.28);">
                <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:12px;">
                  <span style="font-size:0.62rem;font-weight:700;color:rgba(255,255,255,0.90);">DEBTRANK + GNN</span>
                  <span style="font-size:0.75rem;">🟢🔵</span>
                </div>
                <div style="font-size:0.82rem;font-weight:800;color:#ffffff;">{aml_flagged} AML Flags</div>
                <div style="font-size:0.66rem;font-weight:600;color:rgba(255,255,255,0.90);">{len(aml.circular_patterns)} Cycles</div>
              </div>
            </div>
          </div>
        </div>

        <div class="gv2-card" style="display:flex;flex-direction:column;justify-content:space-between;">
          <div>
            <div style="display:flex;align-items:center;justify-content:space-between;margin-bottom:12px;">
              <span style="font-size:0.94rem;font-weight:800;color:#ffffff;">Recent Engine Activities</span>
              <div style="display:flex;gap:8px;align-items:center;">
                <span style="font-size:0.72rem;color:#d6d3d1;">🔍 Live Telemetry</span>
                <span style="background:rgba(255,255,255,0.14);border:1px solid rgba(255,255,255,0.28);border-radius:9999px;padding:3px 10px;font-size:0.68rem;font-weight:700;color:#ffffff;">Filter ▾</span>
              </div>
            </div>

            <table style="width:100%;border-collapse:collapse;font-size:0.78rem;color:#ffffff;">
              <thead>
                <tr style="border-bottom:1px solid rgba(255,255,255,0.18);color:#d6d3d1;text-align:left;font-size:0.70rem;">
                  <th style="padding:7px 6px;">Run ID</th>
                  <th style="padding:7px 6px;">Engine Activity</th>
                  <th style="padding:7px 6px;">Primary Output</th>
                  <th style="padding:7px 6px;">Guardrail Status</th>
                  <th style="padding:7px 6px;">Computed At</th>
                </tr>
              </thead>
              <tbody>
                <tr style="border-bottom:1px solid rgba(255,255,255,0.10);">
                  <td style="padding:9px 6px;font-family:'JetBrains Mono',monospace;font-size:0.72rem;color:#d6d3d1;">INV_CRD_01</td>
                  <td style="padding:9px 6px;font-weight:700;color:#ffffff;">🔵 LightGBM Credit + TreeSHAP</td>
                  <td style="padding:9px 6px;font-weight:700;color:#ffffff;">{credit.rating_tier} (PD {credit.default_probability:.2%})</td>
                  <td style="padding:9px 6px;color:#34d399;font-weight:700;">● {credit.validation.action.value}</td>
                  <td style="padding:9px 6px;color:#d6d3d1;">{ts_credit}</td>
                </tr>
                <tr style="border-bottom:1px solid rgba(255,255,255,0.10);">
                  <td style="padding:9px 6px;font-family:'JetBrains Mono',monospace;font-size:0.72rem;color:#d6d3d1;">INV_MKT_02</td>
                  <td style="padding:9px 6px;font-weight:700;color:#ffffff;">🟢 Monte Carlo VaR / CVaR</td>
                  <td style="padding:9px 6px;font-weight:700;color:#ffffff;">${market.var_amount:,.0f} / ${market.cvar_amount:,.0f}</td>
                  <td style="padding:9px 6px;color:#34d399;font-weight:700;">● {market.validation.action.value}</td>
                  <td style="padding:9px 6px;color:#d6d3d1;">{ts_market}</td>
                </tr>
                <tr style="border-bottom:1px solid rgba(255,255,255,0.10);">
                  <td style="padding:9px 6px;font-family:'JetBrains Mono',monospace;font-size:0.72rem;color:#d6d3d1;">INV_SYS_03</td>
                  <td style="padding:9px 6px;font-weight:700;color:#ffffff;">🟠 Systemic DebtRank Contagion</td>
                  <td style="padding:9px 6px;font-weight:700;color:#ffffff;">{systemic.metrics.blast_radius} Defaults (SVI {systemic.metrics.systemic_vulnerability_index:.3f})</td>
                  <td style="padding:9px 6px;color:#34d399;font-weight:700;">● {systemic.validation.action.value}</td>
                  <td style="padding:9px 6px;color:#d6d3d1;">{ts_sys}</td>
                </tr>
                <tr>
                  <td style="padding:9px 6px;font-family:'JetBrains Mono',monospace;font-size:0.72rem;color:#d6d3d1;">INV_AML_04</td>
                  <td style="padding:9px 6px;font-weight:700;color:#ffffff;">🟣 GraphSAGE AML Surveillance</td>
                  <td style="padding:9px 6px;font-weight:700;color:#ffffff;">{aml_flagged} Subgraphs ({len(aml.circular_patterns)} Cycles)</td>
                  <td style="padding:9px 6px;color:#fbbf24;font-weight:700;">● {'FLAG' if aml_flagged else aml.validation.action.value}</td>
                  <td style="padding:9px 6px;color:#d6d3d1;">{ts_aml}</td>
                </tr>
              </tbody>
            </table>
          </div>
        </div>

      </div>
    </div>
  </div>
</div>
"""

    bento_no_comments = re.sub(r"<!--.*?-->", "", bento_html, flags=re.DOTALL)
    bento_html_clean = "<div>" + "".join(line.strip() for line in bento_no_comments.splitlines() if line.strip()) + "</div>"
    st.markdown(bento_html_clean, unsafe_allow_html=True)
    render_executive_live_broadcast_card(key_prefix=key_prefix)
    badge_synthetic_data("All Bento metrics above are computed live from FinPulse risk engines")

    from app.services import gemini_service

    if st.button(
        "✨ Generate Gemini CRO Risk Briefing",
        width="stretch",
        key=f"{key_prefix}exec_gemini_briefing_btn",
    ):
        summary_payload = {
            "portfolio_value_usd": market.portfolio_value,
            "var_99_usd": market.var_amount,
            "cvar_99_usd": market.cvar_amount,
            "credit_rating_tier": credit.rating_tier,
            "probability_of_default": round(credit.default_probability, 4),
            "systemic_blast_radius_banks": systemic.metrics.blast_radius,
            "systemic_vulnerability_index": round(systemic.metrics.systemic_vulnerability_index, 4),
            "network_capital_ratio": round(capital_ratio, 4),
            "aml_flagged_subgraphs": len(aml.flagged_subgraphs),
        }
        with st.spinner("Synthesizing CRO executive risk briefing with Gemini 2.5 Flash..."):
            briefing = gemini_service.generate_cro_briefing(summary_payload)
            if not briefing:
                briefing = (
                    f"- **Market Tail Exposure:** At {market.confidence_level:.0%} confidence, portfolio VaR is **${market.var_amount:,.0f}** "
                    f"and CVaR (Expected Shortfall) is **${market.cvar_amount:,.0f}** on a **${market.portfolio_value:,.0f}** base.\n"
                    f"- **Credit & Systemic Contagion:** Benchmark borrower stands at **{credit.rating_tier}** (PD **{credit.default_probability:.2%}**), "
                    f"while interbank DebtRank contagion from `{systemic.metrics.initial_shocked_node}` triggers **{systemic.metrics.blast_radius}** secondary bank defaults (SVI **{systemic.metrics.systemic_vulnerability_index:.4f}**).\n"
                    f"- **AML & Liquidity Surveillance:** GraphSAGE and topology scan flagged **{len(aml.flagged_subgraphs)}** suspicious subgraph(s) and **{len(aml.circular_patterns)}** circular flow loop(s)."
                )
            st.session_state[f"{key_prefix}cro_briefing_text"] = briefing

    if st.session_state.get(f"{key_prefix}cro_briefing_text"):
        st.markdown("##### ✨ Executive CRO Risk Briefing")
        st.info(st.session_state[f"{key_prefix}cro_briefing_text"])
