"""Local sentence-transformer embedding service."""

from __future__ import annotations

from sentence_transformers import SentenceTransformer


class EmbeddingService:
    """Create normalized, local embeddings with all-MiniLM-L6-v2."""

    def __init__(self, model_name: str) -> None:
        self.model_name = model_name
        self._model: SentenceTransformer | None = None

    @property
    def model(self) -> SentenceTransformer:
        """Load the embedding model lazily to keep initial page loads light."""
        if self._model is None:
            self._model = SentenceTransformer(self.model_name)
        return self._model

    def embed_documents(self, documents: list[str]) -> list[list[float]]:
        """Embed knowledge chunks."""
        return self.model.encode(documents, normalize_embeddings=True).tolist()

    def embed_query(self, query: str) -> list[float]:
        """Embed one employee question."""
        return self.model.encode(query, normalize_embeddings=True).tolist()
