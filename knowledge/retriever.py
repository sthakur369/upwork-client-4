"""High-level retrieval with a conservative relevance guard."""

from __future__ import annotations

from knowledge.embeddings import EmbeddingService
from knowledge.vector_store import ChromaVectorStore, RetrievedChunk


class KnowledgeRetriever:
    """Retrieve only credible spreadsheet context for a question."""

    def __init__(self, embeddings: EmbeddingService, vector_store: ChromaVectorStore) -> None:
        self.embeddings = embeddings
        self.vector_store = vector_store

    def retrieve(self, question: str, limit: int = 5) -> list[RetrievedChunk]:
        """Search the active knowledge base and reject weak semantic matches."""
        results = self.vector_store.search(self.embeddings.embed_query(question), limit)
        return [item for item in results if item.similarity >= 0.28]
