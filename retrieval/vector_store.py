"""
retrieval/vector_store.py
----------------------------
Persists chunks + their embeddings in the `chunks` SQLite table, and
performs cosine-similarity search over a user's chunks. For app-scale
data volumes, loading a user's vectors into memory for search is fast
enough — no separate vector DB needed. The interface below is narrow
enough that swapping in FAISS/Chroma later only touches this file.
"""

import os
import sqlite3
import sys

import numpy as np

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from database.db_utils import get_connection


def _serialize(vec: np.ndarray) -> bytes:
    return vec.astype(np.float32).tobytes()


def _deserialize(blob: bytes) -> np.ndarray:
    return np.frombuffer(blob, dtype=np.float32)


def add_chunks(
    document_id: int,
    user_id: int,
    chunks: list[str],
    embeddings: np.ndarray,
    conn: sqlite3.Connection | None = None,
) -> list[int]:
    """Store chunk texts + embeddings for a document. Returns list of new chunk ids.

    Pass an open `conn` to make this part of a larger transaction; the caller
    is then responsible for committing.
    """
    if len(chunks) != len(embeddings):
        raise ValueError("chunks and embeddings must have the same length")

    own_conn = conn is None
    conn = conn or get_connection()
    ids = []
    try:
        for idx, (content, emb) in enumerate(zip(chunks, embeddings, strict=True)):
            cur = conn.execute(
                """INSERT INTO chunks (document_id, user_id, chunk_index, content, embedding)
                   VALUES (?, ?, ?, ?, ?)""",
                (document_id, user_id, idx, content, _serialize(emb)),
            )
            ids.append(cur.lastrowid)
        if own_conn:
            conn.commit()
        return ids
    finally:
        if own_conn:
            conn.close()


def get_chunks_for_document(document_id: int, user_id: int) -> list[dict]:
    """Chunks of one document, scoped to its owner."""
    conn = get_connection()
    try:
        rows = conn.execute(
            """SELECT id, chunk_index, content FROM chunks
               WHERE document_id = ? AND user_id = ? ORDER BY chunk_index""",
            (document_id, user_id),
        ).fetchall()
        return [dict(r) for r in rows]
    finally:
        conn.close()


def get_all_chunks_for_user(user_id: int) -> list[dict]:
    conn = get_connection()
    try:
        rows = conn.execute(
            """SELECT c.id, c.document_id, c.chunk_index, c.content, d.filename
               FROM chunks c JOIN documents d ON c.document_id = d.id
               WHERE c.user_id = ? ORDER BY c.document_id, c.chunk_index""",
            (user_id,),
        ).fetchall()
        return [dict(r) for r in rows]
    finally:
        conn.close()


def search(query_embedding: np.ndarray, user_id: int, top_k: int = 4) -> list[dict]:
    """
    Cosine-similarity search over all chunks belonging to `user_id`.
    Returns top_k chunk dicts sorted by descending similarity score.
    """
    conn = get_connection()
    try:
        rows = conn.execute(
            """SELECT c.id, c.document_id, c.chunk_index, c.content, c.embedding, d.filename
               FROM chunks c JOIN documents d ON c.document_id = d.id
               WHERE c.user_id = ?""",
            (user_id,),
        ).fetchall()
    finally:
        conn.close()

    if not rows or top_k <= 0:
        return []

    # Vectorised cosine similarity: one matrix product instead of a Python loop.
    matrix = np.vstack([_deserialize(row["embedding"]) for row in rows])
    q = query_embedding.astype(np.float32)
    norms = np.linalg.norm(matrix, axis=1) * np.linalg.norm(q) + 1e-8
    scores = (matrix @ q) / norms

    top = np.argsort(-scores)[:top_k]
    return [
        {
            "id": rows[i]["id"],
            "document_id": rows[i]["document_id"],
            "chunk_index": rows[i]["chunk_index"],
            "content": rows[i]["content"],
            "filename": rows[i]["filename"],
            "score": float(scores[i]),
        }
        for i in top
    ]
