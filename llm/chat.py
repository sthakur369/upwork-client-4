"""Gemini client for grounded answers."""

from __future__ import annotations

from google import genai

from knowledge.vector_store import RetrievedChunk
from llm.prompts import NO_ANSWER, SYSTEM_PROMPT, build_context


class GroundedChatService:
    """Generate answers only after relevant local retrieval succeeds."""

    def answer(
        self,
        question: str,
        chunks: list[RetrievedChunk],
        gemini_api_key: str,
        model_name: str,
    ) -> str:
        """Return a grounded response, or the mandatory no-answer message."""
        if not chunks:
            return NO_ANSWER
        if not gemini_api_key:
            raise ValueError("Add a Gemini API key on the Home page to ask a question.")
        try:
            client = genai.Client(api_key=gemini_api_key)
            response = client.models.generate_content(
                model=model_name,
                config={"system_instruction": SYSTEM_PROMPT, "temperature": 0},
                contents=(
                    f"Spreadsheet context:\n{build_context(chunks)}\n\n"
                    f"Employee question: {question}"
                ),
            )
            return response.text or NO_ANSWER
        except Exception as exc:
            raise ValueError(f"Gemini could not generate an answer: {exc}") from exc
