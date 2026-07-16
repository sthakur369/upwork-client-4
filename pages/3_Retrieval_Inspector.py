"""Inspect semantic retrieval for previous employee questions."""

from __future__ import annotations

import streamlit as st

from utils.helpers import initialize_session_state, inject_css


st.set_page_config(page_title="Retrieval Inspector", page_icon="🔎", layout="wide")
inject_css()
initialize_session_state()
st.title("Retrieval Inspector")
st.caption("Verify the evidence used to answer each question.")

if not st.session_state.retrieval_log:
    st.info("Ask a question in Chat to see its semantic retrieval trace here.")
    st.stop()

for index, item in enumerate(st.session_state.retrieval_log):
    with st.expander(f"Question: {item['question']}", expanded=index == 0):
        if not item["chunks"]:
            st.warning("No sufficiently relevant chunks were found. The assistant returned the safe no-answer response.")
        for rank, chunk in enumerate(item["chunks"], start=1):
            left, right = st.columns([1, 4])
            left.metric(f"#{rank} match", f"{chunk.similarity:.0%}")
            right.markdown(f"**{chunk.worksheet_name}** · rows {chunk.row_start}–{chunk.row_end} · `{chunk.chunk_id}`")
            st.code(chunk.text, language=None)
