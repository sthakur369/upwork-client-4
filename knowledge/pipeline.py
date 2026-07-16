"""Orchestrate sheet loading, semantic conversion, embedding, and storage."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime

from knowledge.chunker import KnowledgeChunk, SemanticChunker
from knowledge.embeddings import EmbeddingService
from knowledge.parser import WorksheetParser
from knowledge.sheet_loader import GoogleSheetLoader
from knowledge.vector_store import ChromaVectorStore
from utils.config import TOP_K


@dataclass(frozen=True)
class KnowledgeSummary:
    """Current knowledge-base status shown in the app."""

    spreadsheet_name: str
    worksheet_count: int
    chunk_count: int
    updated_at: datetime


@dataclass(frozen=True)
class IngestionResult:
    """Data needed by the UI after a successful refresh."""

    summary: KnowledgeSummary
    worksheet_records: dict[str, list[KnowledgeChunk]]


class KnowledgePipeline:
    """Rebuild the local knowledge base from a public spreadsheet."""

    def __init__(self, embeddings: EmbeddingService, vector_store: ChromaVectorStore) -> None:
        self.loader = GoogleSheetLoader()
        self.parser = WorksheetParser()
        self.chunker = SemanticChunker()
        self.embeddings = embeddings
        self.vector_store = vector_store

    def ingest(self, url: str) -> IngestionResult:
        """Load all tabs and replace old embeddings without restarting the app."""
        spreadsheet = self.loader.load(url)
        grouped: dict[str, list[KnowledgeChunk]] = {}
        all_chunks: list[KnowledgeChunk] = []
        for worksheet_name, frame in spreadsheet.worksheets.items():
            chunks = self.chunker.chunk(self.parser.parse(worksheet_name, frame))
            if chunks:
                grouped[worksheet_name] = chunks
                all_chunks.extend(chunks)
        if not all_chunks:
            raise ValueError("The worksheets did not contain any readable records.")
        self.vector_store.replace(
            spreadsheet.spreadsheet_name,
            all_chunks,
            self.embeddings.embed_documents([chunk.text for chunk in all_chunks]),
        )
        return IngestionResult(
            KnowledgeSummary(
                spreadsheet.spreadsheet_name,
                len(grouped),
                len(all_chunks),
                datetime.now(),
            ),
            grouped,
        )

    def retrieve(self, question: str):
        """Retrieve up to the configured number of relevant knowledge chunks."""
        from knowledge.retriever import KnowledgeRetriever

        return KnowledgeRetriever(self.embeddings, self.vector_store).retrieve(question, TOP_K)
