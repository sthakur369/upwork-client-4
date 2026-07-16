"""ChromaDB persistence and similarity search."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import chromadb

from knowledge.chunker import KnowledgeChunk


@dataclass(frozen=True)
class RetrievedChunk:
    """A search result with provenance and a user-friendly similarity score."""

    chunk_id: str
    text: str
    worksheet_name: str
    row_start: int
    row_end: int
    similarity: float


class ChromaVectorStore:
    """Store one active spreadsheet collection on local disk."""

    collection_name = "company_knowledge"

    def __init__(self, persist_path: Path) -> None:
        persist_path.mkdir(parents=True, exist_ok=True)
        self.client = chromadb.PersistentClient(path=str(persist_path))

    def replace(self, spreadsheet_name: str, chunks: list[KnowledgeChunk], embeddings: list[list[float]]) -> None:
        """Recreate the active collection for a refresh."""
        try:
            self.client.delete_collection(self.collection_name)
        except Exception:
            pass
        collection = self.client.create_collection(
            self.collection_name,
            metadata={"spreadsheet_name": spreadsheet_name},
        )
        collection.add(
            ids=[chunk.chunk_id for chunk in chunks],
            documents=[chunk.text for chunk in chunks],
            embeddings=embeddings,
            metadatas=[
                {
                    "worksheet_name": chunk.worksheet_name,
                    "row_start": chunk.row_start,
                    "row_end": chunk.row_end,
                    "spreadsheet_name": spreadsheet_name,
                }
                for chunk in chunks
            ],
        )

    def search(self, query_embedding: list[float], limit: int = 5) -> list[RetrievedChunk]:
        """Return the most semantically relevant chunks."""
        try:
            collection = self.client.get_collection(self.collection_name)
        except Exception:
            return []
        result = collection.query(query_embeddings=[query_embedding], n_results=limit)
        ids = result.get("ids", [[]])[0]
        if not ids:
            return []
        documents = result["documents"][0]
        metadata = result["metadatas"][0]
        distances = result["distances"][0]
        return [
            RetrievedChunk(
                chunk_id=chunk_id,
                text=document,
                worksheet_name=item["worksheet_name"],
                row_start=int(item["row_start"]),
                row_end=int(item["row_end"]),
                similarity=max(0.0, min(1.0, 1 - (distance / 2))),
            )
            for chunk_id, document, item, distance in zip(ids, documents, metadata, distances)
        ]

    def all_chunks(self) -> list[RetrievedChunk]:
        """Return every persisted chunk for the knowledge explorer."""
        try:
            collection = self.client.get_collection(self.collection_name)
        except Exception:
            return []
        result = collection.get(include=["documents", "metadatas"])
        return [
            RetrievedChunk(
                chunk_id=chunk_id,
                text=document,
                worksheet_name=metadata["worksheet_name"],
                row_start=int(metadata["row_start"]),
                row_end=int(metadata["row_end"]),
                similarity=0.0,
            )
            for chunk_id, document, metadata in zip(
                result["ids"], result["documents"], result["metadatas"]
            )
        ]
