"""Browse the exact worksheet content that was indexed."""

from __future__ import annotations

import streamlit as st

from utils.helpers import initialize_session_state, inject_css


st.set_page_config(page_title="Knowledge Explorer", page_icon="🗂️", layout="wide")
inject_css()
initialize_session_state()
st.title("Knowledge Explorer")
st.caption("A transparent view of the readable chunks created from each worksheet.")

if not st.session_state.knowledge_loaded:
    st.info("Load a spreadsheet from the Home page to explore its knowledge.")
    st.stop()

summary = st.session_state.knowledge_summary
st.markdown(f"**Spreadsheet:** {summary.spreadsheet_name}")
for worksheet_name, chunks in st.session_state.worksheet_records.items():
    with st.expander(f"{worksheet_name} · {len(chunks)} chunks", expanded=False):
        for chunk in chunks:
            st.markdown(f"**{chunk.chunk_id}** · original rows {chunk.row_start}–{chunk.row_end}")
            st.text_area("Extracted text", chunk.text, height=150, key=f"explore-{chunk.chunk_id}", disabled=True)
