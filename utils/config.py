"""Application constants."""

from pathlib import Path

APP_TITLE = "Internal Company Knowledge Assistant"
DEFAULT_GEMINI_MODEL = "gemini-3.1-flash-lite"
EMBEDDING_MODEL = "sentence-transformers/all-MiniLM-L6-v2"
TOP_K = 5
ROOT_DIR = Path(__file__).resolve().parents[1]
CHROMA_PATH = ROOT_DIR / "chroma_db"
