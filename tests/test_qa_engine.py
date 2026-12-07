import pytest

from qa import qa_engine

CHUNKS = [
    {"content": "Everest is 8,849 m tall.", "filename": "a.md"},
    {"content": "Momo is a dumpling.", "filename": "b.md"},
]


def test_context_block_numbers_chunks_and_names_sources():
    block = qa_engine.build_context_block(CHUNKS)
    assert "[chunk 1] (source: a.md)" in block
    assert "[chunk 2] (source: b.md)" in block
    assert "Everest is 8,849 m tall." in block


def test_no_chunks_returns_fallback_without_calling_llm():
    assert qa_engine.answer_question("anything", []) == qa_engine.NO_CONTEXT_ANSWER


def test_missing_api_key_raises(monkeypatch):
    monkeypatch.setattr(qa_engine, "GROQ_API_KEY", None)
    with pytest.raises(ValueError, match="GROQ_API_KEY"):
        qa_engine.answer_question("How tall?", CHUNKS, provider="groq")


def test_unsupported_provider_raises():
    with pytest.raises(ValueError, match="Unsupported"):
        qa_engine.answer_question("How tall?", CHUNKS, api_key="k", provider="nope")


@pytest.mark.parametrize("provider", ["groq", "anthropic"])
def test_dispatches_to_selected_provider(monkeypatch, provider):
    seen = {}

    def fake_call(api_key, user_message):
        seen["key"], seen["msg"] = api_key, user_message
        return "  8,849 m [chunk 1]  "

    monkeypatch.setattr(qa_engine, f"_call_{provider}", fake_call)
    answer = qa_engine.answer_question("How tall is Everest?", CHUNKS, api_key="test-key", provider=provider)

    assert answer == "8,849 m [chunk 1]"
    assert seen["key"] == "test-key"
    assert "How tall is Everest?" in seen["msg"]
    assert "[chunk 1]" in seen["msg"]


def test_blank_llm_answer_is_reported(monkeypatch):
    monkeypatch.setattr(qa_engine, "_call_groq", lambda k, m: "   ")
    assert qa_engine.answer_question("q", CHUNKS, api_key="k", provider="groq") == "(खाली जवाफ आयो)"
