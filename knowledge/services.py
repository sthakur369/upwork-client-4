"""Shared, cached application service factory."""

from __future__ import annotations

import streamlit as st

from knowledge.embeddings import EmbeddingService
from knowledge.pipeline import KnowledgePipeline
from knowledge.vector_store import ChromaVectorStore
from utils.config import CHROMA_PATH, EMBEDDING_MODEL


@st.cache_resource(show_spinner=False)
def get_pipeline() -> KnowledgePipeline:
    """Create a reusable local pipeline for all Streamlit pages."""
    return KnowledgePipeline(
        EmbeddingService(EMBEDDING_MODEL),
        ChromaVectorStore(CHROMA_PATH),
    )
