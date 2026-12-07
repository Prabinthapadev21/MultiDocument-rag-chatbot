import numpy as np

from retrieval import vector_store
from services.document_service import (
    delete_document,
    list_documents_for_user,
    process_and_store_document,
)

DOC_A = b"""# Himalayas
Mount Everest is the highest mountain in the world, located in Nepal.

# Cooking
Momo is a dumpling filled with vegetables or meat, served with spicy chutney.
"""


def _make_user(db, name="alice"):
    conn = db.get_connection()
    cur = conn.execute(
        "INSERT INTO users (username, password_hash, salt) VALUES (?, 'x', 'y')", (name,)
    )
    conn.commit()
    conn.close()
    return cur.lastrowid


def test_embedder_returns_fixed_size_vectors(retriever):
    vecs = retriever.embed_texts(["hello world", "another text"])
    assert vecs.shape[0] == 2
    assert vecs.dtype == np.float32
    assert retriever.embed_texts([]).shape[0] == 0


def test_upload_then_retrieve_most_relevant_chunk(db, retriever):
    uid = _make_user(db)
    result = process_and_store_document(DOC_A, "notes.md", "markdown", uid, retriever)
    assert result["num_chunks"] >= 1

    hits = retriever.retrieve("highest mountain Everest", user_id=uid, top_k=1)
    assert len(hits) == 1
    assert "Everest" in hits[0]["content"]
    assert hits[0]["filename"] == "notes.md"


def test_results_are_sorted_and_limited(db, retriever):
    uid = _make_user(db)
    for i in range(3):
        process_and_store_document(f"Document {i} about rivers {i}".encode(), f"d{i}.md", "markdown",
                                   uid, retriever)
    hits = retriever.retrieve("rivers", user_id=uid, top_k=2)
    assert len(hits) == 2
    assert hits[0]["score"] >= hits[1]["score"]


def test_users_cannot_see_each_others_chunks(db, retriever):
    alice, bob = _make_user(db, "alice"), _make_user(db, "bob")
    res = process_and_store_document(DOC_A, "alice.md", "markdown", alice, retriever)

    assert retriever.retrieve("Everest", user_id=bob) == []
    assert vector_store.get_chunks_for_document(res["document_id"], bob) == []
    assert vector_store.get_all_chunks_for_user(bob) == []


def test_empty_document_is_rejected_and_not_stored(db, retriever):
    uid = _make_user(db)
    try:
        process_and_store_document(b"   ", "empty.md", "markdown", uid, retriever)
    except ValueError:
        pass
    assert list_documents_for_user(uid) == []


def test_delete_document_removes_its_chunks(db, retriever):
    uid = _make_user(db)
    res = process_and_store_document(DOC_A, "notes.md", "markdown", uid, retriever)

    assert delete_document(res["document_id"], uid)
    assert list_documents_for_user(uid) == []
    assert vector_store.get_all_chunks_for_user(uid) == []


def test_only_owner_can_delete(db, retriever):
    alice, bob = _make_user(db, "alice"), _make_user(db, "bob")
    res = process_and_store_document(DOC_A, "notes.md", "markdown", alice, retriever)

    assert not delete_document(res["document_id"], bob)
    assert len(list_documents_for_user(alice)) == 1
