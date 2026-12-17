"""FinPulse UI Theme, visual styling, and epistemic status badges — Universal Glassy Dashboard V2.

High-contrast Smoked-Champagne & Emerald 3D Frosted Glassmorphism across all 12 views:
- Warm bronze/champagne & emerald ambient light canvas (.stApp)
- Frosted smoked-champagne outer glass shell (.block-container & .gv2-shell)
- Translucent frosted glass Bento cards (.gv2-card, st.metric, st.container, st.expander)
  with crisp white (#ffffff), warm ivory (#e7e5e4), and emerald (#34d399) typography
- Hero Emerald/Teal gradient cards (.gv2-hero-card & first st.metric in each metric row)
- Responsive breakpoints for laptop/tablet viewports, styled dropdown popovers, uploaders & code blocks
- Global top floating Welcome/AI pill bar & bottom floating pill dock
"""

from __future__ import annotations

import plotly.io as pio
import streamlit as st


CUSTOM_CSS = """
<style>
    /* Google Fonts */
    @import url('https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;600;700&family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');

    html, body, [class*="css"] {
        font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif;
        color: #f8fafc;
    }

    /* ==========================================================================
       1. AMBIENT WARM CHAMPAGNE / BRONZE + EMERALD GLASS CANVAS (GLOBAL)
       ========================================================================== */
    .stApp {
        background:
            radial-gradient(circle at 14% 14%, rgba(218, 186, 148, 0.34) 0%, transparent 46%),
            radial-gradient(circle at 86% 18%, rgba(17, 138, 112, 0.28) 0%, transparent 44%),
            radial-gradient(circle at 50% 62%, rgba(188, 156, 122, 0.24) 0%, transparent 56%),
            radial-gradient(circle at 82% 86%, rgba(13, 148, 136, 0.22) 0%, transparent 48%),
            linear-gradient(135deg, #12100e 0%, #1c1917 50%, #0f1419 100%) !important;
        background-attachment: fixed !important;
    }

    header[data-testid="stHeader"] {
        background: transparent !important;
    }

    /* ==========================================================================
       2. GLOBAL FROSTED SMOKED-CHAMPAGNE OUTER SHELL (.block-container)
       ========================================================================== */
    div[data-testid="stAppViewBlockContainer"],
    .main .block-container {
        background: linear-gradient(
            140deg,
            rgba(72, 62, 52, 0.56) 0%,
            rgba(46, 40, 36, 0.64) 48%,
            rgba(28, 27, 32, 0.72) 100%
        ) !important;
        backdrop-filter: blur(40px) saturate(190%) !important;
        -webkit-backdrop-filter: blur(40px) saturate(190%) !important;
        border: 1.5px solid rgba(255, 248, 238, 0.26) !important;
        border-radius: 32px !important;
        padding: 24px 28px 68px 28px !important;
        margin-top: 14px !important;
        margin-bottom: 64px !important;
        max-width: 97% !important;
        box-shadow:
            0 30px 70px rgba(0, 0, 0, 0.55),
            inset 0 1px 2px rgba(255, 250, 240, 0.32) !important;
        color: #f8fafc !important;
    }

    /* High-Contrast Typography across all views */
    .main h1, .main h2, .main h3, .main h4, .main h5, .main h6,
    div[data-testid="stMarkdownContainer"] h1,
    div[data-testid="stMarkdownContainer"] h2,
    div[data-testid="stMarkdownContainer"] h3,
    div[data-testid="stMarkdownContainer"] h4,
    div[data-testid="stMarkdownContainer"] h5 {
        color: #ffffff !important;
        font-family: 'Plus Jakarta Sans', sans-serif !important;
        letter-spacing: -0.02em !important;
        text-shadow: 0 2px 10px rgba(0, 0, 0, 0.25);
    }
    div[data-testid="stMarkdownContainer"] p,
    div[data-testid="stMarkdownContainer"] li,
    div[data-testid="stMarkdownContainer"] blockquote,
    label[data-testid="stWidgetLabel"] p {
        color: #e7e5e4 !important;
    }
    div[data-testid="stMarkdownContainer"] strong {
        color: #ffffff !important;
    }
    div[data-testid="stMarkdownContainer"] code {
        background: rgba(16, 185, 129, 0.16) !important;
        color: #6ee7b7 !important;
        border: 1px solid rgba(52, 211, 153, 0.32) !important;
        border-radius: 6px !important;
        padding: 2px 6px !important;
        font-family: 'JetBrains Mono', monospace !important;
        font-size: 0.82em !important;
    }
    div[data-testid="stCaptionContainer"] p,
    .stCaption {
        color: #d6d3d1 !important;
    }
    hr {
        border-color: rgba(255, 255, 255, 0.14) !important;
    }

    /* ==========================================================================
       3. FROSTED GLASS SIDEBAR (HIGH CONTRAST)
       ========================================================================== */
    section[data-testid="stSidebar"] {
        background: linear-gradient(
            165deg,
            rgba(58, 50, 42, 0.76) 0%,
            rgba(34, 30, 28, 0.85) 55%,
            rgba(22, 22, 26, 0.92) 100%
        ) !important;
        backdrop-filter: blur(36px) saturate(190%) !important;
        -webkit-backdrop-filter: blur(36px) saturate(190%) !important;
        border-right: 1.5px solid rgba(255, 248, 238, 0.22) !important;
        box-shadow: 12px 0 40px rgba(0, 0, 0, 0.45), inset -1px 0 0 rgba(255, 255, 255, 0.18) !important;
    }
    section[data-testid="stSidebar"] h1,
    section[data-testid="stSidebar"] h2,
    section[data-testid="stSidebar"] h3,
    section[data-testid="stSidebar"] p,
    section[data-testid="stSidebar"] span,
    section[data-testid="stSidebar"] label {
        color: #f8fafc !important;
    }
    /* Sidebar Radio Navigation Items styled as Frosted Glass Pills */
    section[data-testid="stSidebar"] div[role="radiogroup"] > label {
        background: rgba(255, 255, 255, 0.08) !important;
        border: 1px solid rgba(255, 255, 255, 0.16) !important;
        border-radius: 14px !important;
        padding: 7px 12px !important;
        margin-bottom: 5px !important;
        transition: all 0.22s ease !important;
        box-shadow: 0 4px 12px rgba(0, 0, 0, 0.18) !important;
    }
    section[data-testid="stSidebar"] div[role="radiogroup"] > label:hover {
        background: rgba(255, 255, 255, 0.16) !important;
        border-color: rgba(255, 255, 255, 0.30) !important;
        transform: translateX(3px);
    }
    section[data-testid="stSidebar"] div[role="radiogroup"] > label[data-checked="true"],
    section[data-testid="stSidebar"] div[role="radiogroup"] > label:has(input:checked) {
        background: linear-gradient(135deg, #118a70 0%, #0d9488 100%) !important;
        border-color: rgba(255, 255, 255, 0.55) !important;
        box-shadow: 0 8px 20px rgba(17, 138, 112, 0.38), inset 0 1px 0 rgba(255, 255, 255, 0.45) !important;
    }
    section[data-testid="stSidebar"] div[role="radiogroup"] > label:has(input:checked) p,
    section[data-testid="stSidebar"] div[role="radiogroup"] > label:has(input:checked) span {
        color: #ffffff !important;
        font-weight: 700 !important;
    }

    /* ==========================================================================
       4. TOP FLOATING WELCOME & AI PROMPT BAR + BOTTOM DOCK
       ========================================================================== */
    .gv2-top-bar {
        display: flex;
        align-items: center;
        justify-content: space-between;
        flex-wrap: wrap;
        gap: 12px;
        background: linear-gradient(90deg, rgba(255, 255, 255, 0.12) 0%, rgba(255, 248, 238, 0.18) 50%, rgba(255, 255, 255, 0.12) 100%);
        backdrop-filter: blur(28px) saturate(190%);
        -webkit-backdrop-filter: blur(28px) saturate(190%);
        border: 1px solid rgba(255, 255, 255, 0.28);
        border-radius: 9999px;
        padding: 8px 14px;
        margin-bottom: 18px;
        box-shadow: 0 14px 34px rgba(0, 0, 0, 0.35), inset 0 1px 0 rgba(255, 255, 255, 0.35);
    }
    .gv2-user-pill {
        display: inline-flex;
        align-items: center;
        gap: 10px;
        background: rgba(255, 255, 255, 0.14);
        border: 1px solid rgba(255, 255, 255, 0.28);
        border-radius: 9999px;
        padding: 5px 14px 5px 6px;
        font-size: 0.78rem;
        font-weight: 700;
        color: #ffffff;
    }
    .gv2-avatar {
        width: 26px;
        height: 26px;
        border-radius: 50%;
        background: linear-gradient(135deg, #10b981, #0d9488);
        color: #ffffff;
        display: inline-flex;
        align-items: center;
        justify-content: center;
        font-size: 0.72rem;
        font-weight: 800;
    }
    .gv2-ai-search {
        flex: 1;
        min-width: 240px;
        max-width: 580px;
        display: flex;
        align-items: center;
        gap: 10px;
        background: rgba(15, 23, 42, 0.45);
        border: 1px solid rgba(255, 255, 255, 0.24);
        border-radius: 9999px;
        padding: 6px 16px;
        font-size: 0.76rem;
        font-weight: 500;
        color: #f8fafc;
    }
    .gv2-ai-orb {
        width: 20px;
        height: 20px;
        border-radius: 50%;
        background: radial-gradient(circle at 30% 30%, #a855f7, #3b82f6, #10b981);
        box-shadow: 0 0 12px rgba(16, 185, 129, 0.65);
        flex-shrink: 0;
    }
    .gv2-close-btn {
        height: 30px;
        border-radius: 9999px;
        padding: 0 12px;
        background: rgba(16, 185, 129, 0.20);
        border: 1px solid rgba(52, 211, 153, 0.45);
        color: #6ee7b7;
        display: inline-flex;
        align-items: center;
        justify-content: center;
        gap: 6px;
        font-size: 0.72rem;
        font-weight: 800;
    }

    /* Inner Frosted Shell & Responsive Bento Grids */
    .gv2-shell {
        background: linear-gradient(
            145deg,
            rgba(255, 248, 238, 0.09) 0%,
            rgba(255, 255, 255, 0.04) 100%
        );
        backdrop-filter: blur(32px) saturate(190%);
        -webkit-backdrop-filter: blur(32px) saturate(190%);
        border: 1.5px solid rgba(255, 250, 240, 0.24);
        border-radius: 28px;
        padding: 20px 22px 18px 22px;
        box-shadow: 0 20px 50px rgba(0, 0, 0, 0.38), inset 0 1px 2px rgba(255, 255, 255, 0.26);
        color: #ffffff;
        position: relative;
        margin-bottom: 16px;
    }
    .gv2-grid-top {
        display: grid;
        grid-template-columns: 1.15fr 1.15fr 1.05fr;
        gap: 14px;
        margin-bottom: 14px;
    }
    .gv2-grid-bottom {
        display: grid;
        grid-template-columns: 1.15fr 2.22fr;
        gap: 14px;
    }
    @media (max-width: 1180px) {
        .gv2-grid-top {
            grid-template-columns: 1fr 1fr;
        }
        .gv2-grid-bottom {
            grid-template-columns: 1fr;
        }
    }
    @media (max-width: 768px) {
        .gv2-grid-top {
            grid-template-columns: 1fr;
        }
    }

    /* ==========================================================================
       5. FROSTED GLASS BENTO CARDS & HERO EMERALD CARDS (GLOBAL)
       ========================================================================== */
    .gv2-card,
    .glass-card {
        background: linear-gradient(
            145deg,
            rgba(255, 252, 245, 0.13) 0%,
            rgba(255, 255, 255, 0.06) 100%
        ) !important;
        backdrop-filter: blur(28px) saturate(190%) !important;
        -webkit-backdrop-filter: blur(28px) saturate(190%) !important;
        border: 1px solid rgba(255, 250, 240, 0.24) !important;
        border-radius: 22px !important;
        padding: 18px 20px !important;
        color: #ffffff !important;
        box-shadow: 0 14px 34px rgba(0, 0, 0, 0.32), inset 0 1px 0 rgba(255, 255, 255, 0.28) !important;
        transition: transform 0.28s cubic-bezier(0.16, 1, 0.3, 1), box-shadow 0.28s ease !important;
    }
    .gv2-card:hover,
    .glass-card:hover {
        transform: translateY(-4px);
        border-color: rgba(52, 211, 153, 0.45) !important;
        box-shadow: 0 20px 44px rgba(0, 0, 0, 0.45), inset 0 1px 0 rgba(255, 255, 255, 0.42) !important;
    }

    .gv2-hero-card,
    .glass-hero-card {
        background: linear-gradient(135deg, #118a70 0%, #0d9488 100%) !important;
        border: 1px solid rgba(255, 255, 255, 0.48) !important;
        border-radius: 22px !important;
        padding: 18px 20px !important;
        color: #ffffff !important;
        box-shadow: 0 16px 36px rgba(17, 138, 112, 0.38), inset 0 1px 0 rgba(255, 255, 255, 0.50) !important;
        transition: transform 0.28s cubic-bezier(0.16, 1, 0.3, 1), box-shadow 0.28s ease !important;
    }
    .gv2-hero-card:hover,
    .glass-hero-card:hover {
        transform: translateY(-4px);
        box-shadow: 0 22px 48px rgba(17, 138, 112, 0.52), inset 0 1px 0 rgba(255, 255, 255, 0.65) !important;
    }

    /* Native Streamlit Metric Cards Styled as Smoked-Champagne Glass Bento Cards */
    div[data-testid="stMetric"] {
        background: linear-gradient(
            145deg,
            rgba(255, 252, 245, 0.13) 0%,
            rgba(255, 255, 255, 0.06) 100%
        ) !important;
        backdrop-filter: blur(28px) saturate(190%) !important;
        -webkit-backdrop-filter: blur(28px) saturate(190%) !important;
        border: 1px solid rgba(255, 250, 240, 0.24) !important;
        border-radius: 22px !important;
        padding: 18px 20px !important;
        box-shadow: 0 14px 32px rgba(0, 0, 0, 0.32), inset 0 1px 0 rgba(255, 255, 255, 0.28) !important;
        transition: all 0.28s cubic-bezier(0.16, 1, 0.3, 1) !important;
    }
    div[data-testid="stMetric"]:hover {
        transform: translateY(-4px);
        border-color: rgba(52, 211, 153, 0.45) !important;
        box-shadow: 0 20px 42px rgba(0, 0, 0, 0.45), inset 0 1px 0 rgba(255, 255, 255, 0.42) !important;
    }
    div[data-testid="stMetricLabel"] p,
    div[data-testid="stMetricLabel"] {
        font-size: 0.78rem !important;
        font-weight: 600 !important;
        color: #d6d3d1 !important;
        letter-spacing: 0.01em !important;
        margin-bottom: 4px !important;
    }
    div[data-testid="stMetricValue"],
    div[data-testid="stMetricValue"] div {
        font-family: 'Plus Jakarta Sans', sans-serif !important;
        font-weight: 800 !important;
        color: #ffffff !important;
        font-size: 1.58rem !important;
        letter-spacing: -0.02em !important;
    }
    div[data-testid="stMetricDelta"] {
        font-size: 0.76rem !important;
        font-weight: 700 !important;
    }

    /* First Metric Card in a Direct Metric Row -> Hero Emerald Gradient Card! */
    div[data-testid="stHorizontalBlock"] > div[data-testid="stColumn"]:first-child:not(:has(div[data-testid="stHorizontalBlock"])) div[data-testid="stMetric"],
    div[data-testid="stHorizontalBlock"] > div[data-testid="column"]:first-child:not(:has(div[data-testid="stHorizontalBlock"])) div[data-testid="stMetric"] {
        background: linear-gradient(135deg, #118a70 0%, #0d9488 100%) !important;
        border: 1px solid rgba(255, 255, 255, 0.52) !important;
        box-shadow: 0 16px 36px rgba(17, 138, 112, 0.38), inset 0 1px 0 rgba(255, 255, 255, 0.50) !important;
    }
    div[data-testid="stHorizontalBlock"] > div[data-testid="stColumn"]:first-child:not(:has(div[data-testid="stHorizontalBlock"])) div[data-testid="stMetric"] div[data-testid="stMetricLabel"] p,
    div[data-testid="stHorizontalBlock"] > div[data-testid="stColumn"]:first-child:not(:has(div[data-testid="stHorizontalBlock"])) div[data-testid="stMetric"] div[data-testid="stMetricLabel"] {
        color: rgba(255, 255, 255, 0.92) !important;
    }

    /* ==========================================================================
       6. CONTAINERS, EXPANDERS, PLOTLY CHARTS, TABLES, CODE & INPUTS
       ========================================================================== */
    div[data-testid="stExpander"] {
        background: rgba(255, 252, 245, 0.08) !important;
        backdrop-filter: blur(26px) saturate(185%) !important;
        -webkit-backdrop-filter: blur(26px) saturate(185%) !important;
        border: 1px solid rgba(255, 250, 240, 0.22) !important;
        border-radius: 20px !important;
        box-shadow: 0 12px 30px rgba(0, 0, 0, 0.28), inset 0 1px 0 rgba(255, 255, 255, 0.22) !important;
    }
    div[data-testid="stExpander"] summary,
    div[data-testid="stExpander"] summary p {
        color: #ffffff !important;
        font-weight: 700 !important;
    }

    /* Bordered Containers (`st.container(border=True)`) */
    div[data-testid="stVerticalBlockBorderWrapper"],
    div[data-testid="stVerticalBlock"] > div[data-testid="stContainer"] {
        background: linear-gradient(
            145deg,
            rgba(255, 252, 245, 0.11) 0%,
            rgba(255, 255, 255, 0.05) 100%
        ) !important;
        backdrop-filter: blur(26px) saturate(185%) !important;
        -webkit-backdrop-filter: blur(26px) saturate(185%) !important;
        border-radius: 22px !important;
        border: 1px solid rgba(255, 250, 240, 0.24) !important;
        box-shadow: 0 14px 32px rgba(0, 0, 0, 0.30), inset 0 1px 0 rgba(255, 255, 255, 0.24) !important;
    }

    /* Plotly Charts wrapped in Frosted Glass Cards */
    div[data-testid="stPlotlyChart"] {
        background: linear-gradient(
            145deg,
            rgba(255, 252, 245, 0.10) 0%,
            rgba(255, 255, 255, 0.04) 100%
        ) !important;
        backdrop-filter: blur(26px) saturate(185%) !important;
        -webkit-backdrop-filter: blur(26px) saturate(185%) !important;
        border: 1px solid rgba(255, 250, 240, 0.22) !important;
        border-radius: 22px !important;
        padding: 12px 14px !important;
        box-shadow: 0 14px 32px rgba(0, 0, 0, 0.30), inset 0 1px 0 rgba(255, 255, 255, 0.22) !important;
    }

    /* Native Video / YouTube Live Broadcast Player (`st.video`) */
    div[data-testid="stVideo"],
    div[data-testid="stVideo"] iframe,
    div[data-testid="stVideo"] video {
        border-radius: 16px !important;
        overflow: hidden !important;
        border: 1px solid rgba(255, 250, 240, 0.26) !important;
        box-shadow: 0 12px 28px rgba(0, 0, 0, 0.42) !important;
    }

    /* DataFrames & Tables (Matches Glide DataGrid dark canvas for 100% crisp text) */
    div[data-testid="stDataFrame"],
    div[data-testid="stTable"] {
        background: rgba(24, 24, 27, 0.74) !important;
        backdrop-filter: blur(24px) !important;
        border: 1px solid rgba(255, 250, 240, 0.24) !important;
        border-radius: 18px !important;
        padding: 6px !important;
        box-shadow: 0 12px 28px rgba(0, 0, 0, 0.32), inset 0 1px 0 rgba(255, 255, 255, 0.18) !important;
    }

    /* Code Blocks (st.code) */
    div[data-testid="stCode"],
    div[data-testid="stCodeBlock"],
    pre {
        background: rgba(15, 18, 24, 0.82) !important;
        border: 1px solid rgba(255, 250, 240, 0.22) !important;
        border-radius: 16px !important;
        color: #e2e8f0 !important;
    }

    /* Text Inputs, Number Inputs, Selectboxes, Textareas, Dropdown Popovers, File Uploaders */
    div[data-baseweb="input"] > div,
    div[data-baseweb="select"] > div,
    div[data-baseweb="textarea"] {
        background: rgba(24, 24, 27, 0.72) !important;
        border: 1px solid rgba(255, 250, 240, 0.28) !important;
        border-radius: 14px !important;
        color: #ffffff !important;
        box-shadow: 0 4px 14px rgba(0, 0, 0, 0.25), inset 0 1px 0 rgba(255, 255, 255, 0.18) !important;
    }
    div[data-baseweb="input"] input,
    div[data-baseweb="select"] span,
    div[data-baseweb="select"] div,
    div[data-baseweb="textarea"] textarea {
        color: #ffffff !important;
        font-weight: 600 !important;
    }
    div[data-baseweb="popover"] > div,
    ul[data-testid="stSelectboxVirtualDropdown"],
    ul[role="listbox"] {
        background: rgba(24, 24, 28, 0.96) !important;
        backdrop-filter: blur(24px) !important;
        border: 1px solid rgba(255, 248, 238, 0.26) !important;
        border-radius: 14px !important;
        color: #ffffff !important;
    }
    ul[role="listbox"] li {
        color: #f8fafc !important;
    }
    ul[role="listbox"] li:hover,
    ul[role="listbox"] li[aria-selected="true"] {
        background: rgba(17, 138, 112, 0.35) !important;
        color: #ffffff !important;
    }
    section[data-testid="stFileUploaderDropzone"] {
        background: rgba(24, 24, 27, 0.65) !important;
        border: 1.5px dashed rgba(52, 211, 153, 0.55) !important;
        border-radius: 18px !important;
        color: #f8fafc !important;
    }
    section[data-testid="stFileUploaderDropzone"] button {
        background: rgba(17, 138, 112, 0.35) !important;
        border: 1px solid rgba(52, 211, 153, 0.55) !important;
        color: #ffffff !important;
        border-radius: 9999px !important;
        font-weight: 700 !important;
    }

    /* Info / Success / Warning / Error Alerts in Frosted Glass */
    div[data-testid="stAlert"] {
        background: rgba(24, 24, 27, 0.72) !important;
        backdrop-filter: blur(22px) !important;
        border: 1px solid rgba(255, 250, 240, 0.24) !important;
        border-radius: 18px !important;
        color: #ffffff !important;
        box-shadow: 0 10px 26px rgba(0, 0, 0, 0.28) !important;
    }
    div[data-testid="stAlert"] p,
    div[data-testid="stAlert"] li {
        color: #f8fafc !important;
    }

    /* ==========================================================================
       7. GLOSSY PILL ACTION BUTTONS & FLOATING PILL TABS
       ========================================================================== */
    .stButton > button,
    .stDownloadButton > button {
        background: linear-gradient(135deg, #118a70 0%, #0d9488 100%) !important;
        border: 1px solid rgba(255, 255, 255, 0.45) !important;
        color: #ffffff !important;
        font-weight: 700 !important;
        font-size: 0.82rem !important;
        border-radius: 9999px !important;
        padding: 0.55rem 1.4rem !important;
        transition: all 0.25s cubic-bezier(0.16, 1, 0.3, 1) !important;
        box-shadow: 0 8px 22px rgba(17, 138, 112, 0.35), inset 0 1px 0 rgba(255, 255, 255, 0.45) !important;
    }
    .stButton > button p,
    .stButton > button span,
    .stDownloadButton > button p,
    .stDownloadButton > button span {
        color: #ffffff !important;
        font-weight: 700 !important;
    }
    .stButton > button:hover:not(:disabled),
    .stDownloadButton > button:hover:not(:disabled) {
        background: linear-gradient(135deg, #0d9488 0%, #059669 100%) !important;
        box-shadow: 0 12px 30px rgba(17, 138, 112, 0.52), inset 0 1px 0 rgba(255, 255, 255, 0.65) !important;
        transform: translateY(-2px);
    }
    .stButton > button:disabled {
        background: rgba(255, 255, 255, 0.10) !important;
        border: 1px solid rgba(255, 255, 255, 0.18) !important;
        color: rgba(255, 255, 255, 0.45) !important;
        box-shadow: none !important;
        cursor: not-allowed !important;
    }
    .stButton > button:disabled p,
    .stButton > button:disabled span {
        color: rgba(255, 255, 255, 0.45) !important;
    }

    /* Tabs Styled as Floating Frosted Glass Pill Dock */
    div[data-baseweb="tab-list"] {
        gap: 6px !important;
        background: rgba(255, 252, 245, 0.10) !important;
        backdrop-filter: blur(24px) !important;
        border: 1px solid rgba(255, 250, 240, 0.25) !important;
        border-radius: 9999px !important;
        padding: 6px 8px !important;
        box-shadow: 0 12px 30px rgba(0, 0, 0, 0.30) !important;
        margin-bottom: 14px !important;
        flex-wrap: wrap !important;
    }
    div[data-baseweb="tab"] {
        background: transparent !important;
        border-radius: 9999px !important;
        border: none !important;
        color: #e7e5e4 !important;
        font-weight: 600 !important;
        font-size: 0.78rem !important;
        padding: 7px 16px !important;
        transition: all 0.22s ease !important;
    }
    div[data-baseweb="tab"]:hover {
        background: rgba(255, 255, 255, 0.14) !important;
        color: #ffffff !important;
    }
    div[data-baseweb="tab"][aria-selected="true"] {
        background: linear-gradient(135deg, #118a70 0%, #0d9488 100%) !important;
        color: #ffffff !important;
        font-weight: 700 !important;
        box-shadow: 0 4px 14px rgba(17, 138, 112, 0.45) !important;
    }
    div[data-baseweb="tab"][aria-selected="true"] p {
        color: #ffffff !important;
    }

    /* ==========================================================================
       8. HELPER CLASSES FOR BENTO CARDS, SUBWALLETS, DOCK & BADGES
       ========================================================================== */
    .gv2-icon-circle {
        width: 30px;
        height: 30px;
        border-radius: 50%;
        display: inline-flex;
        align-items: center;
        justify-content: center;
        font-size: 0.80rem;
        background: rgba(255, 255, 255, 0.16);
        border: 1px solid rgba(255, 255, 255, 0.28);
        color: #ffffff;
        box-shadow: 0 2px 8px rgba(0,0,0,0.18);
    }
    .gv2-icon-circle-hero {
        width: 30px;
        height: 30px;
        border-radius: 50%;
        display: inline-flex;
        align-items: center;
        justify-content: center;
        font-size: 0.80rem;
        background: rgba(255, 255, 255, 0.24);
        color: #ffffff;
    }
    .gv2-pill-green {
        display: inline-block;
        padding: 2px 8px;
        border-radius: 9999px;
        font-size: 0.68rem;
        font-weight: 700;
        background: rgba(16, 185, 129, 0.24);
        border: 1px solid rgba(52, 211, 153, 0.40);
        color: #6ee7b7;
    }
    .gv2-pill-hero {
        display: inline-block;
        padding: 2px 8px;
        border-radius: 9999px;
        font-size: 0.68rem;
        font-weight: 700;
        background: rgba(255, 255, 255, 0.24);
        color: #ffffff;
    }
    .gv2-pill-amber {
        display: inline-block;
        padding: 2px 8px;
        border-radius: 9999px;
        font-size: 0.68rem;
        font-weight: 700;
        background: rgba(245, 158, 11, 0.24);
        border: 1px solid rgba(251, 191, 36, 0.40);
        color: #fde68a;
    }
    .gv2-btn-dark {
        flex: 1;
        text-align: center;
        background: linear-gradient(135deg, #118a70 0%, #0d9488 100%);
        border: 1px solid rgba(255, 255, 255, 0.40);
        color: #ffffff;
        font-size: 0.78rem;
        font-weight: 700;
        padding: 9px 14px;
        border-radius: 9999px;
        box-shadow: 0 6px 16px rgba(17, 138, 112, 0.32);
    }
    .gv2-btn-light {
        flex: 1;
        text-align: center;
        background: rgba(255, 255, 255, 0.16);
        color: #ffffff;
        border: 1px solid rgba(255, 255, 255, 0.30);
        font-size: 0.78rem;
        font-weight: 700;
        padding: 9px 14px;
        border-radius: 9999px;
        box-shadow: 0 4px 12px rgba(0, 0, 0, 0.18);
    }
    .gv2-subwallet {
        background: rgba(255, 255, 255, 0.10);
        border: 1px solid rgba(255, 255, 255, 0.22);
        border-radius: 14px;
        padding: 9px 10px;
    }
    .gv2-dock {
        display: flex;
        align-items: center;
        justify-content: center;
        gap: 6px;
        margin-top: 22px;
        margin-bottom: 6px;
    }
    .gv2-dock-inner {
        display: inline-flex;
        align-items: center;
        flex-wrap: wrap;
        gap: 4px;
        background: rgba(255, 252, 245, 0.12);
        backdrop-filter: blur(24px);
        border: 1px solid rgba(255, 250, 240, 0.28);
        border-radius: 9999px;
        padding: 5px 8px;
        box-shadow: 0 14px 32px rgba(0, 0, 0, 0.35), inset 0 1px 0 rgba(255, 255, 255, 0.25);
    }
    .gv2-dock-item {
        padding: 6px 14px;
        border-radius: 9999px;
        font-size: 0.73rem;
        font-weight: 600;
        color: #e7e5e4;
    }
    .gv2-dock-item-active {
        padding: 6px 16px;
        border-radius: 9999px;
        font-size: 0.73rem;
        font-weight: 700;
        background: linear-gradient(135deg, #118a70 0%, #0d9488 100%);
        color: #ffffff;
        box-shadow: 0 4px 14px rgba(17, 138, 112, 0.45);
    }

    /* Epistemic Badges - Glowing Frosted Glass Pills */
    .epistemic-badge {
        display: inline-flex;
        align-items: center;
        gap: 6px;
        padding: 5px 14px;
        border-radius: 9999px;
        font-size: 0.71rem;
        font-weight: 700;
        letter-spacing: 0.04em;
        text-transform: uppercase;
        margin-bottom: 8px;
        margin-right: 6px;
        backdrop-filter: blur(14px);
        -webkit-backdrop-filter: blur(14px);
        box-shadow: 0 4px 14px rgba(0, 0, 0, 0.25);
    }
    .badge-calc {
        background: rgba(16, 185, 129, 0.20);
        color: #6ee7b7 !important;
        border: 1px solid rgba(52, 211, 153, 0.50);
    }
    .badge-pred {
        background: rgba(99, 102, 241, 0.22);
        color: #a5b4fc !important;
        border: 1px solid rgba(129, 140, 248, 0.50);
    }
    .badge-evid {
        background: rgba(168, 85, 247, 0.22);
        color: #d8b4fe !important;
        border: 1px solid rgba(192, 132, 252, 0.50);
    }
    .badge-synth {
        background: rgba(245, 158, 11, 0.22);
        color: #fde68a !important;
        border: 1px solid rgba(251, 191, 36, 0.50);
    }
    .badge-block {
        background: rgba(239, 68, 68, 0.24);
        color: #fca5a5 !important;
        border: 1px solid rgba(248, 113, 113, 0.55);
    }
    .badge-flag {
        background: rgba(245, 158, 11, 0.24);
        color: #fde68a !important;
        border: 1px solid rgba(251, 191, 36, 0.55);
    }
    .badge-rerun {
        background: rgba(6, 182, 212, 0.22);
        color: #67e8f9 !important;
        border: 1px solid rgba(34, 211, 238, 0.55);
    }
    .badge-pass {
        background: rgba(16, 185, 129, 0.22);
        color: #6ee7b7 !important;
        border: 1px solid rgba(52, 211, 153, 0.55);
    }
    .pulse-dot {
        height: 8px;
        width: 8px;
        background-color: #34d399;
        border-radius: 50%;
        display: inline-block;
        box-shadow: 0 0 8px #34d399;
        animation: pulse-glow 2s infinite ease-in-out;
    }
    @keyframes pulse-glow {
        0%, 100% { opacity: 1; transform: scale(1); }
        50% { opacity: 0.45; transform: scale(0.85); }
    }
</style>
"""


def _configure_glassy_plotly_template() -> None:
    """Configure Plotly templates for high-contrast translucent frosted glass cards."""
    for tpl_name in ("plotly", "plotly_white", "plotly_dark"):
        if tpl_name in pio.templates:
            tpl = pio.templates[tpl_name]
            tpl.layout.paper_bgcolor = "rgba(0,0,0,0)"
            tpl.layout.plot_bgcolor = "rgba(255,255,255,0.05)"
            tpl.layout.font.color = "#f8fafc"
            tpl.layout.font.family = "Plus Jakarta Sans, sans-serif"
            tpl.layout.colorway = ["#10b981", "#38bdf8", "#f59e0b", "#a855f7", "#f43f5e", "#14b8a6"]
            tpl.layout.xaxis.gridcolor = "rgba(255, 255, 255, 0.10)"
            tpl.layout.yaxis.gridcolor = "rgba(255, 255, 255, 0.10)"
    pio.templates.default = "plotly_dark"


def apply_theme():
    """Inject Universal Glassy Dashboard V2 styling into the Streamlit app."""
    _configure_glassy_plotly_template()
    st.markdown(CUSTOM_CSS, unsafe_allow_html=True)


def badge_calculated(text: str = "Calculated Result (Deterministic Math)"):
    st.markdown(f'<span class="epistemic-badge badge-calc">🟢 {text}</span>', unsafe_allow_html=True)


def badge_model_prediction(text: str = "Model Prediction (AI / ML Inference)"):
    st.markdown(f'<span class="epistemic-badge badge-pred">🔵 {text}</span>', unsafe_allow_html=True)


def badge_retrieved_evidence(text: str = "Retrieved Document Evidence (Grounded)"):
    st.markdown(f'<span class="epistemic-badge badge-evid">🟣 {text}</span>', unsafe_allow_html=True)


def badge_synthetic_data(text: str = "Synthetic / Prototype Data (Not Real Banks)"):
    st.markdown(f'<span class="epistemic-badge badge-synth">🟡 {text}</span>', unsafe_allow_html=True)


def render_guardrail_badge(action: str):
    act = action.upper()
    if act == "PASS":
        st.markdown('<span class="epistemic-badge badge-pass">✅ Guardrail Verdict: PASS</span>', unsafe_allow_html=True)
    elif act == "FLAG":
        st.markdown('<span class="epistemic-badge badge-flag">⚠️ Guardrail Verdict: FLAG (Review Required)</span>', unsafe_allow_html=True)
    elif act == "RERUN":
        st.markdown('<span class="epistemic-badge badge-rerun">🔄 Guardrail Verdict: RERUN (Resimulation Triggered)</span>', unsafe_allow_html=True)
    elif act == "BLOCK":
        st.markdown('<span class="epistemic-badge badge-block">🛑 Guardrail Verdict: BLOCK (Safety Invariant Violated)</span>', unsafe_allow_html=True)
    else:
        st.markdown(f'<span class="epistemic-badge">{action}</span>', unsafe_allow_html=True)


def render_telemetry_banner(
    docs_indexed: int = 0,
    confidence: float | None = None,
    horizon_days: int | None = None,
    active_view: str = "1. Executive Overview",
):
    """Global Top Floating Welcome & AI Bar matching the Glassy Dashboard V2 reference image across ALL views."""
    conf_txt = f"{confidence:.1%}" if confidence is not None else "99.0%"
    hor_txt = f"{horizon_days}D" if horizon_days is not None else "1D"
    clean_view = active_view.split(".", 1)[-1].strip() if "." in active_view else active_view
    top_bar_html = (
        '<div class="gv2-top-bar">'
        '<div class="gv2-user-pill">'
        '<span class="gv2-avatar">FP</span>'
        '<span>Welcome, FinPulse CRO</span>'
        '<span style="font-size:0.65rem;opacity:0.7;">▾</span>'
        "</div>"
        '<div class="gv2-ai-search">'
        '<span class="gv2-ai-orb"></span>'
        f"<span>Active View: <strong>{clean_view}</strong> &bull; {docs_indexed} PDFs Indexed &bull; VaR {conf_txt} ({hor_txt})</span>"
        "</div>"
        '<div class="gv2-close-btn" title="FinPulse Engines Online">'
        '<span class="pulse-dot"></span><span>ENGINE ONLINE</span>'
        "</div>"
        "</div>"
    )
    st.markdown(top_bar_html, unsafe_allow_html=True)


def render_glass_dock(active_view: str = "1. Executive Overview") -> None:
    """Global Bottom Floating Pill Dock rendered at the bottom of the frosted shell across ALL views."""
    dock_items = [
        ("1. Executive Overview", "Overview"),
        ("2. Document Evidence", "Documents"),
        ("4. Credit Risk (LightGBM/SHAP)", "Credit"),
        ("5. Market Risk & VaR/CVaR", "Market VaR"),
        ("6. Systemic Risk & Contagion", "Contagion"),
        ("7. Fraud / Transaction Network", "AML Graph"),
        ("8. Guardrail Status & Invariants", "Guardrails"),
        ("10. RAG Quant Programming", "RAG Quant"),
        ("11. Corporate Merger Intelligence", "M&A Intel"),
    ]
    spans = []
    for view_key, short_label in dock_items:
        cls = "gv2-dock-item-active" if active_view == view_key else "gv2-dock-item"
        spans.append(f'<span class="{cls}">{short_label}</span>')
    spans.append('<span class="gv2-dock-item" style="background:rgba(255,255,255,0.14);font-weight:800;">+</span>')
    dock_html = f'<div class="gv2-dock"><div class="gv2-dock-inner">{"".join(spans)}</div></div>'
    st.markdown(dock_html, unsafe_allow_html=True)
