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

from llama_index.core.node_parser import SentenceSplitter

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
