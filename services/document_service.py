"""
services/document_service.py
-------------------------------
The orchestration layer the Streamlit UI calls for "upload a file".
Wires together: loaders -> chunker -> embedder -> vector_store,
and also persists the parsed raw text of the source document.

Flow:
  PDF        -> load_pdf_bytes (PARSE) -> chunk_text -> embed -> store
  JSON / MD  -> load_*_bytes (already text) -> chunk_text -> embed -> store
"""

import os
import sys

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from database.db_utils import get_connection
from ingestion.chunker import chunk_text
from ingestion.loaders import load_document
from retrieval import vector_store
from retrieval.retriever import Retriever


def process_and_store_document(
    file_bytes: bytes,
    filename: str,
    doc_type: str,
    user_id: int,
    retriever: Retriever,
) -> dict:
    """
    Full ingestion pipeline for one uploaded file.
    Returns a summary dict: {document_id, num_chunks, preview_text}
    """
    # 1. Extract plain text (PDF is PARSED here; json/markdown pass through)
    raw_text = load_document(file_bytes, doc_type)
    if not raw_text.strip():
        raise ValueError("यो file बाट कुनै text निकाल्न सकिएन (खाली वा unsupported content)।")

    # 2. Chunk + embed before touching the DB, so a failure here can't
    #    leave a document row with no chunks behind.
    chunks = chunk_text(raw_text)
    if not chunks:
        raise ValueError("Text निकालियो तर chunk बनाउन सकिएन।")
    embeddings = retriever.embed_texts(chunks)

    # 3. Save the document and its chunks in a single transaction.
    conn = get_connection()
    try:
        cur = conn.execute(
            "INSERT INTO documents (user_id, filename, doc_type, raw_text) VALUES (?, ?, ?, ?)",
            (user_id, filename, doc_type, raw_text),
        )
        document_id = cur.lastrowid
        chunk_ids = vector_store.add_chunks(document_id, user_id, chunks, embeddings, conn=conn)
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()

    return {
        "document_id": document_id,
        "num_chunks": len(chunks),
        "chunk_ids": chunk_ids,
        "preview_text": raw_text[:500],
    }


def list_documents_for_user(user_id: int) -> list[dict]:
    conn = get_connection()
    try:
        rows = conn.execute(
            """SELECT id, filename, doc_type, uploaded_at FROM documents
               WHERE user_id = ? ORDER BY uploaded_at DESC, id DESC""",
            (user_id,),
        ).fetchall()
        return [dict(r) for r in rows]
    finally:
        conn.close()


def delete_document(document_id: int, user_id: int) -> bool:
    """Delete a document and its chunks. Only the owner can delete. Returns True if deleted."""
    conn = get_connection()
    try:
        conn.execute("DELETE FROM chunks WHERE document_id = ? AND user_id = ?", (document_id, user_id))
        cur = conn.execute("DELETE FROM documents WHERE id = ? AND user_id = ?", (document_id, user_id))
        conn.commit()
        return cur.rowcount > 0
    finally:
        conn.close()
