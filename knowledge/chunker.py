"""Build token-sized semantic chunks while retaining worksheet row references."""

from __future__ import annotations

from dataclasses import dataclass

from knowledge.parser import ParsedSection


@dataclass(frozen=True)
class KnowledgeChunk:
    """One retrievable unit of company knowledge."""

    chunk_id: str
    worksheet_name: str
    text: str
    row_start: int
    row_end: int


class SemanticChunker:
    """Keep complete records together and target approximately 500–800 tokens."""

    def __init__(self, target_tokens: int = 650, overlap_tokens: int = 100) -> None:
        self.target_tokens = target_tokens
        self.overlap_tokens = overlap_tokens

    def chunk(self, sections: list[ParsedSection]) -> list[KnowledgeChunk]:
        """Group adjacent worksheet records into overlap-aware knowledge chunks."""
        chunks: list[KnowledgeChunk] = []
        current: list[ParsedSection] = []
        current_tokens = 0
        sequence = 1

        for section in sections:
            section_tokens = self._tokens(section.text)
            if current and current_tokens + section_tokens > self.target_tokens:
                chunks.append(self._build(current, sequence))
                sequence += 1
                current = self._tail_for_overlap(current)
                current_tokens = sum(self._tokens(item.text) for item in current)
            current.append(section)
            current_tokens += section_tokens

        if current:
            chunks.append(self._build(current, sequence))
        return chunks

    @staticmethod
    def _tokens(text: str) -> int:
        """Use a stable word approximation without adding another tokenizer dependency."""
        return len(text.split())

    def _tail_for_overlap(self, sections: list[ParsedSection]) -> list[ParsedSection]:
        selected: list[ParsedSection] = []
        count = 0
        for section in reversed(sections):
            selected.insert(0, section)
            count += self._tokens(section.text)
            if count >= self.overlap_tokens:
                break
        return selected

    @staticmethod
    def _build(sections: list[ParsedSection], sequence: int) -> KnowledgeChunk:
        first, last = sections[0], sections[-1]
        return KnowledgeChunk(
            chunk_id=f"{first.worksheet_name}-{sequence}",
            worksheet_name=first.worksheet_name,
            text="\n".join(section.text for section in sections),
            row_start=first.row_start,
            row_end=last.row_end,
        )
