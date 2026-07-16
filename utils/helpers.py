"""Presentation and session-state helpers."""

from __future__ import annotations

import streamlit as st

from utils.config import DEFAULT_GEMINI_MODEL


def initialize_session_state() -> None:
    """Set safe defaults shared by every Streamlit page."""
    defaults = {
        "knowledge_loaded": False,
        "knowledge_summary": None,
        "worksheet_records": {},
        "chat_messages": [],
        "retrieval_log": [],
        "gemini_api_key": "",
        "gemini_model": DEFAULT_GEMINI_MODEL,
    }
    for key, value in defaults.items():
        st.session_state.setdefault(key, value)


def persist_connection_settings() -> None:
    """Copy page-bound widgets into session values that survive page navigation."""
    api_key = st.session_state.get("gemini_api_key_input", "").strip()
    model_name = st.session_state.get("gemini_model_input", "").strip()
    if api_key:
        st.session_state.gemini_api_key = api_key
    if model_name:
        st.session_state.gemini_model = model_name


def inject_css() -> None:
    """Apply a restrained SaaS visual system across the app."""
    st.markdown(
        """
        <style>
        .stApp { background: #f7f9fc; }
        [data-testid="stSidebar"] { background: #101828; }
        [data-testid="stSidebar"] * { color: #f8fafc; }
        [data-testid="stSidebar"] input { color: #0f172a !important; background: #ffffff; }
        .stButton > button { border-radius: 8px; border: 0; background: #2563eb; color: white; font-weight: 600; }
        .stChatMessage { border: 1px solid #e5e7eb; border-radius: 14px; padding: .55rem; background: white; }
        div[data-testid="stMetric"] { background: white; border: 1px solid #e5e7eb; padding: 1rem; border-radius: 12px; }
        .status-card { background: #172554; border-radius: 10px; padding: 14px; margin: 6px 0; }
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_status_card(summary, is_loaded: bool) -> None:
    """Render a compact sidebar health summary."""
    if is_loaded and summary:
        st.markdown(
            f"<div class='status-card'><b>● READY</b><br>{summary.worksheet_count} worksheets · "
            f"{summary.chunk_count} chunks<br><small>Updated {summary.updated_at.strftime('%H:%M')}</small></div>",
            unsafe_allow_html=True,
        )
    else:
        st.markdown("<div class='status-card'><b>○ NOT LOADED</b><br><small>Awaiting a public spreadsheet</small></div>", unsafe_allow_html=True)
