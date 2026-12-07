import pytest

from ingestion.chunker import chunk_text


def test_empty_text_gives_no_chunks():
    assert chunk_text("") == []
    assert chunk_text("   \n  ") == []


def test_short_text_is_one_chunk():
    assert chunk_text("Kathmandu is the capital of Nepal.") == ["Kathmandu is the capital of Nepal."]


def test_long_text_is_split_into_several_chunks():
    text = " ".join(f"Sentence number {i} talks about topic {i}." for i in range(400))
    chunks = chunk_text(text, chunk_size=128, overlap=16)
    assert len(chunks) > 1
    assert all(c.strip() for c in chunks)


def test_overlap_must_be_smaller_than_chunk_size():
    with pytest.raises(ValueError):
        chunk_text("some text", chunk_size=50, overlap=50)
