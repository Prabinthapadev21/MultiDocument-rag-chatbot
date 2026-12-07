import json

import pytest

from ingestion.loaders import load_document


def test_json_is_flattened_to_key_value_lines():
    data = {"name": "RAG", "tags": ["a", "b"], "meta": {"version": 2}}
    text = load_document(json.dumps(data).encode(), "json")
    assert "name: RAG" in text
    assert "tags[0]: a" in text
    assert "tags[1]: b" in text
    assert "meta.version: 2" in text


def test_markdown_passes_through():
    md = "# Title\n\nSome **bold** text."
    assert load_document(md.encode(), "markdown") == md


def test_doc_type_is_case_insensitive():
    assert load_document(b"hello", " TXT ") == "hello"


def test_invalid_json_raises():
    with pytest.raises(json.JSONDecodeError):
        load_document(b"{not json", "json")


def test_unsupported_type_raises():
    with pytest.raises(ValueError):
        load_document(b"data", "docx")
