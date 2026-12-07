"""
ingestion/chunker.py
----------------------
Uses LlamaIndex's SentenceSplitter to create semantic chunks.

Unlike a simple word-based sliding window, this preserves:
- sentence boundaries
- paragraphs
- headings
- tables (from LlamaParse markdown output)

This generally improves retrieval quality for RAG systems.
"""

import os
import sys


def _use_private_nltk_dir() -> None:
    """Keep LlamaIndex's NLTK data in a folder only this user can write.

    By default LlamaIndex stores NLTK data inside its own package folder. On
    shared installs (GitHub Actions, Streamlit Cloud, Docker) that folder is
    often group-writable, and recent NLTK versions refuse to load from it,
    which breaks chunking. Set NLTK_DATA yourself to override this location.
    """
    if "NLTK_DATA" in os.environ:
        return
    path = os.path.join(os.path.expanduser("~"), ".cache", "rag-chatbot", "nltk_data")
    os.makedirs(path, mode=0o700, exist_ok=True)
    os.chmod(path, 0o700)
    os.environ["NLTK_DATA"] = path


# Must run before llama_index is imported: it reads NLTK_DATA at import time.
_use_private_nltk_dir()

from llama_index.core.node_parser import SentenceSplitter  # noqa: E402

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config import CHUNK_OVERLAP_TOKENS, CHUNK_SIZE_TOKENS


def chunk_text(
    text: str,
    chunk_size: int = CHUNK_SIZE_TOKENS,
    overlap: int = CHUNK_OVERLAP_TOKENS,
) -> list[str]:
    """Split text into sentence-aware chunks of roughly `chunk_size` tokens."""
    if not text or not text.strip():
        return []
    if overlap >= chunk_size:
        raise ValueError("overlap must be smaller than chunk_size")

    splitter = SentenceSplitter(chunk_size=chunk_size, chunk_overlap=overlap)
    return [c for c in splitter.split_text(text) if c.strip()]
