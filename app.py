"""Streamlit entry point for the Internal Company Knowledge Assistant."""

from __future__ import annotations

import streamlit as st

from knowledge.services import get_pipeline
from utils.config import APP_TITLE, DEFAULT_GEMINI_MODEL, EMBEDDING_MODEL
from utils.helpers import (
    inject_css,
    initialize_session_state,
    persist_connection_settings,
    render_status_card,
)


st.set_page_config(page_title=APP_TITLE, page_icon="🧠", layout="wide")
inject_css()
initialize_session_state()


pipeline = get_pipeline()

st.title("🧠 Internal Company Knowledge Assistant")
st.caption("Private answers, grounded exclusively in your public Google Spreadsheet.")

with st.sidebar:
    st.header("Knowledge settings")
    api_key = st.text_input(
        "Gemini API key",
        type="password",
        key="gemini_api_key_input",
        on_change=persist_connection_settings,
    )
    model_name = st.text_input(
        "Gemini model",
        value=st.session_state.gemini_model,
        key="gemini_model_input",
        on_change=persist_connection_settings,
    )
    persist_connection_settings()
    spreadsheet_url = st.text_input(
        "Google Spreadsheet URL",
        placeholder="https://docs.google.com/spreadsheets/d/.../edit",
        key="spreadsheet_url",
    )

    load_col, refresh_col = st.columns(2)
    load = load_col.button("Load knowledge", use_container_width=True)
    refresh = refresh_col.button("Refresh knowledge", use_container_width=True)

    if load or refresh:
        if not spreadsheet_url:
            st.error("Paste a public Google Spreadsheet URL first.")
        else:
            label = "Refreshing company knowledge..." if refresh else "Loading company knowledge..."
            with st.spinner(label):
                try:
                    result = pipeline.ingest(spreadsheet_url)
                    st.session_state.knowledge_loaded = True
                    st.session_state.knowledge_summary = result.summary
                    st.session_state.worksheet_records = result.worksheet_records
                    st.session_state.retrieval_log = []
                    st.session_state.chat_messages = []
                    st.success(
                        f"Knowledge ready — {result.summary.chunk_count} chunks from "
                        f"{result.summary.worksheet_count} worksheets."
                    )
                except Exception as exc:  # User-facing errors are deliberately friendly.
                    st.error(f"Could not load this spreadsheet: {exc}")

    st.divider()
    render_status_card(st.session_state.knowledge_summary, st.session_state.knowledge_loaded)
    st.caption(f"Embedding model: `{EMBEDDING_MODEL}`")

if not st.session_state.knowledge_loaded:
    st.info(
        "Start by pasting a publicly accessible Google Spreadsheet URL in the sidebar. "
        "Every worksheet will be converted to readable knowledge and indexed locally."
    )
    st.markdown("""
### How it works
1. **Load** a public spreadsheet with SOPs, process maps, and operational data.
2. **Ask** a question in the Chat page. Only the most relevant spreadsheet content is supplied to the model.
3. **Inspect** exactly what was learned and retrieved in the explorer and inspector pages.
""")
else:
    st.success("Your company knowledge base is ready. Open **Chat** from the sidebar to begin.")
    summary = st.session_state.knowledge_summary
    a, b, c = st.columns(3)
    a.metric("Worksheets", summary.worksheet_count)
    b.metric("Indexed chunks", summary.chunk_count)
    c.metric("Last updated", summary.updated_at.strftime("%d %b %Y, %H:%M"))
