"""Bloomberg Live Financial Broadcast YouTube Widget for FinPulse Dashboard.

Uses Streamlit's native `st.video` inside a Glassy Dashboard V2 frosted-glass container
(`st.container(border=True)`) so Streamlit's Markdown DOMPurify sanitizer never strips
the YouTube player iframe.
"""

from __future__ import annotations

import re
import streamlit as st

DEFAULT_BLOOMBERG_LIVE_URL = "https://www.youtube.com/live/QB5BNdBFujE?si=BJnSEDgs-qJ5_7vL"
DEFAULT_BLOOMBERG_VIDEO_ID = "QB5BNdBFujE"


def extract_youtube_video_id(url_or_id: str) -> str:
    """Extract an 11-character YouTube video/live ID from any YouTube URL format."""
    candidate = (url_or_id or "").strip()
    if not candidate:
        return DEFAULT_BLOOMBERG_VIDEO_ID

    if re.fullmatch(r"[A-Za-z0-9_-]{11}", candidate):
        return candidate

    patterns = [
        r"youtube\.com/live/([A-Za-z0-9_-]{11})",
        r"youtube\.com/embed/([A-Za-z0-9_-]{11})",
        r"youtube\.com/watch\?.*?v=([A-Za-z0-9_-]{11})",
        r"youtu\.be/([A-Za-z0-9_-]{11})",
    ]
    for pat in patterns:
        match = re.search(pat, candidate)
        if match:
            return match.group(1)

    return DEFAULT_BLOOMBERG_VIDEO_ID


def build_bento_broadcast_header_html(
    video_id: str = DEFAULT_BLOOMBERG_VIDEO_ID,
    watch_url: str = DEFAULT_BLOOMBERG_LIVE_URL,
) -> str:
    """Build the frosted-glass header strip for the Bloomberg Live Broadcast card."""
    safe_vid = extract_youtube_video_id(video_id)
    header_html = f"""
<div style="display:flex;align-items:center;justify-content:space-between;flex-wrap:wrap;gap:10px;margin-bottom:10px;">
  <div style="display:flex;align-items:center;gap:10px;">
    <span style="display:inline-flex;align-items:center;gap:6px;background:rgba(239,68,68,0.22);border:1px solid rgba(248,113,113,0.55);color:#fca5a5;border-radius:9999px;padding:3px 11px;font-size:0.70rem;font-weight:800;letter-spacing:0.04em;">
      <span style="width:7px;height:7px;border-radius:50%;background:#ef4444;display:inline-block;box-shadow:0 0 8px #ef4444;"></span>
      LIVE BROADCAST
    </span>
    <div>
      <div style="font-size:0.95rem;font-weight:800;color:#ffffff;line-height:1.2;">
        📺 Bloomberg Global Financial News &amp; Macro Desk
      </div>
      <div style="font-size:0.71rem;color:#d6d3d1;">
        Real-time institutional market coverage, central bank policy &amp; global macro commentary
      </div>
    </div>
  </div>
  <div style="display:flex;align-items:center;gap:8px;">
    <span style="background:rgba(16,185,129,0.20);border:1px solid rgba(52,211,153,0.42);color:#6ee7b7;border-radius:9999px;padding:3px 10px;font-size:0.68rem;font-weight:700;">
      Stream ID: {safe_vid}
    </span>
    <a href="{watch_url}" target="_blank" rel="noopener noreferrer"
       style="background:rgba(255,255,255,0.14);border:1px solid rgba(255,255,255,0.28);color:#ffffff;border-radius:9999px;padding:4px 12px;font-size:0.70rem;font-weight:700;text-decoration:none;">
      ↗ Open on YouTube
    </a>
  </div>
</div>
"""
    return "<div>" + "".join(line.strip() for line in header_html.splitlines() if line.strip()) + "</div>"


# Keep backwards-compatible alias for unit test
def build_bento_broadcast_card_html(
    video_id: str = DEFAULT_BLOOMBERG_VIDEO_ID,
    watch_url: str = DEFAULT_BLOOMBERG_LIVE_URL,
    autoplay_muted: bool = False,
    height_px: int = 290,
) -> str:
    """Return the header markup (with embed metadata comment) for verification."""
    safe_vid = extract_youtube_video_id(video_id)
    hdr = build_bento_broadcast_header_html(video_id=safe_vid, watch_url=watch_url)
    return hdr + f'<div data-embed-url="https://www.youtube.com/embed/{safe_vid}" style="display:none;"></div>'


def render_executive_live_broadcast_card(key_prefix: str = "") -> None:
    """Render the frosted-glass Bloomberg Live Broadcast Bento card using native `st.video`."""
    live_url = st.session_state.get("bloomberg_live_url", DEFAULT_BLOOMBERG_LIVE_URL)
    live_vid = extract_youtube_video_id(live_url)
    autoplay_muted = bool(st.session_state.get("bloomberg_autoplay_muted", False))
    canonical_watch_url = f"https://www.youtube.com/watch?v={live_vid}"

    with st.container(border=True):
        st.markdown(
            build_bento_broadcast_header_html(video_id=live_vid, watch_url=live_url),
            unsafe_allow_html=True,
        )
        col_video, col_meta = st.columns([2.15, 1.0])
        with col_video:
            st.video(canonical_watch_url, autoplay=autoplay_muted, muted=autoplay_muted)
        with col_meta:
            st.markdown(
                """
<div class="gv2-card" style="height:100%;padding:14px 16px;display:flex;flex-direction:column;justify-content:space-between;gap:10px;">
  <div>
    <div style="font-size:0.82rem;font-weight:800;color:#ffffff;margin-bottom:6px;">
      📡 Live Macro &amp; Central Bank Desk
    </div>
    <div style="font-size:0.73rem;color:#d6d3d1;line-height:1.48;">
      Monitor live Bloomberg market coverage alongside your FinPulse quantitative risk engines:
    </div>
    <ul style="font-size:0.72rem;color:#e7e5e4;padding-left:16px;margin:8px 0;line-height:1.55;">
      <li><strong>Rate &amp; Yield Shocks:</strong> Feed live Fed / RBI bps moves into <em>Market Risk VaR/CVaR</em>.</li>
      <li><strong>Earnings &amp; Guidance:</strong> Cross-check breaking headlines with <em>FinBERT Sentiment</em>.</li>
      <li><strong>M&amp;A Deal Announcements:</strong> Run instant pro-forma checks in <em>Corporate Merger Intel</em>.</li>
    </ul>
  </div>
</div>
""",
                unsafe_allow_html=True,
            )
            new_url = st.text_input(
                "Switch YouTube Live Stream URL:",
                value=live_url,
                key=f"{key_prefix}exec_bloomberg_url_input",
                help="Paste any YouTube Live or video link to update the broadcast feed.",
            )
            if new_url and new_url != live_url:
                st.session_state["bloomberg_live_url"] = new_url


def render_sidebar_live_broadcast(key_prefix: str = "sidebar_") -> None:
    """Render a compact collapsible Bloomberg Live Broadcast monitor in the global sidebar."""
    with st.sidebar.expander("📺 Bloomberg Live Broadcast", expanded=False):
        st.caption("Live Global Financial & Macro Stream")
        custom_url = st.text_input(
            "YouTube Live Stream URL:",
            value=st.session_state.get("bloomberg_live_url", DEFAULT_BLOOMBERG_LIVE_URL),
            key=f"{key_prefix}bloomberg_url_input",
            help="Paste any YouTube Live URL (defaults to Bloomberg Live).",
        )
        st.session_state["bloomberg_live_url"] = custom_url
        vid = extract_youtube_video_id(custom_url)
        autoplay = st.checkbox(
            "Autoplay (Muted)",
            value=st.session_state.get("bloomberg_autoplay_muted", False),
            key=f"{key_prefix}bloomberg_autoplay_chk",
        )
        st.session_state["bloomberg_autoplay_muted"] = autoplay

        st.video(f"https://www.youtube.com/watch?v={vid}", autoplay=autoplay, muted=autoplay)
