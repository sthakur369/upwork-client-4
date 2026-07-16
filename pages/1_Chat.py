"""Conversation page with transparent source expansion."""

from __future__ import annotations

import streamlit as st

from knowledge.services import get_pipeline
from llm.chat import GroundedChatService
from utils.helpers import initialize_session_state, inject_css


st.set_page_config(page_title="Chat · Knowledge Assistant", page_icon="💬", layout="wide")
inject_css()
initialize_session_state()
st.title("Ask your company knowledge base")
st.caption("Answers are generated only from retrieved Google Spreadsheet content.")

if not st.session_state.knowledge_loaded:
    st.warning("Load a knowledge base from the Home page before starting a conversation.")
    st.stop()

with st.sidebar:
    st.header("Connection")
    if st.session_state.gemini_api_key:
        st.success("Gemini API key connected")
        st.caption(f"Model: `{st.session_state.gemini_model}`")
    else:
        st.warning("No Gemini API key saved. Add one on the Home page.")

for message in st.session_state.chat_messages:
    with st.chat_message(message["role"], avatar="🧑‍💼" if message["role"] == "user" else "🧠"):
        st.markdown(message["content"])
        if message.get("sources"):
            with st.expander("Retrieved sources"):
                for chunk in message["sources"]:
                    st.markdown(f"**{chunk.worksheet_name}** · rows {chunk.row_start}–{chunk.row_end} · {chunk.similarity:.0%} match")
                    st.code(chunk.text, language=None)

if question := st.chat_input("Ask about an SOP, process, required field, or workflow..."):
    st.session_state.chat_messages.append({"role": "user", "content": question})
    with st.chat_message("user", avatar="🧑‍💼"):
        st.markdown(question)
    with st.chat_message("assistant", avatar="🧠"):
        with st.spinner("Reviewing company knowledge..."):
            try:
                chunks = get_pipeline().retrieve(question)
                answer = GroundedChatService().answer(
                    question,
                    chunks,
                    st.session_state.gemini_api_key,
                    st.session_state.gemini_model,
                )
                st.markdown(answer)
                if chunks:
                    with st.expander("Retrieved sources"):
                        for chunk in chunks:
                            st.markdown(f"**{chunk.worksheet_name}** · rows {chunk.row_start}–{chunk.row_end} · {chunk.similarity:.0%} match")
                            st.code(chunk.text, language=None)
                st.session_state.chat_messages.append({"role": "assistant", "content": answer, "sources": chunks})
                st.session_state.retrieval_log.insert(0, {"question": question, "chunks": chunks})
            except Exception as exc:
                st.error(str(exc))
