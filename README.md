# Multi-Document RAG Chatbot

[![CI](https://github.com/Prabinthapadev21/MultiDocument-rag-chatbot/actions/workflows/ci.yml/badge.svg)](https://github.com/Prabinthapadev21/MultiDocument-rag-chatbot/actions/workflows/ci.yml)
[![Release](https://img.shields.io/github/v/release/Prabinthapadev21/MultiDocument-rag-chatbot?sort=semver)](https://github.com/Prabinthapadev21/MultiDocument-rag-chatbot/releases)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
![Python](https://img.shields.io/badge/python-3.11%20%7C%203.12-blue)

A small, readable **Retrieval-Augmented Generation** app built with Streamlit and SQLite.
Upload PDFs, JSON and Markdown files, see exactly how they were chunked, ask questions,
and see **which chunks were retrieved** for every answer.

It is meant to be easy to read and easy to change: every stage of the RAG pipeline
(load → chunk → embed → store → retrieve → answer) lives in its own small module.

## Features

- **Multi-user login** — SQLite-backed accounts, salted PBKDF2-SHA256 password hashing,
  constant-time comparison, and per-user data isolation.
- **Multi-format ingestion**
  - **PDF** → parsed with [LlamaParse](https://github.com/run-llama/llama_parse) into Markdown
    (keeps headings and tables).
  - **JSON** → flattened into readable `key.path: value` lines.
  - **Markdown / text** → used as-is.
- **Sentence-aware chunking** with LlamaIndex's `SentenceSplitter`.
- **Offline embeddings by default** — scikit-learn hashing vectorizer, no model download.
  Swap in `SentenceTransformerEmbedder` with one line for semantic embeddings.
- **Transparent retrieval** — retrieved chunks and similarity scores are shown next to every answer.
- **Pluggable LLM** — answer with **Groq** (Llama 3.3 70B) or **Anthropic Claude**, chosen in the sidebar.
- **Grounded answers** — the model is told to answer only from the context and cite `[chunk N]`.
- **Chunk viewer, document delete, and QA history.**

## How it works

```
 upload ──► loaders.py ──► chunker.py ──► embeddings.py ──► vector_store.py (SQLite)
                                                                   │
 question ──► retriever.py ──► cosine top-k ◄──────────────────────┘
                   │
                   └──► qa_engine.py ──► Groq / Claude ──► answer + cited chunks
```

## Quick start

Requires Python 3.11+.

```bash
git clone https://github.com/Prabinthapadev21/MultiDocument-rag-chatbot.git
cd MultiDocument-rag-chatbot

python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt

cp .env.example .env             # then add your API keys
streamlit run app.py
```

The SQLite database (`app_data.db`) is created automatically on first run.

### API keys

| Variable | Needed for | Get one |
|---|---|---|
| `GROQ_API_KEY` | Answers with `LLM_PROVIDER=groq` (default) | https://console.groq.com |
| `ANTHROPIC_API_KEY` | Answers with `LLM_PROVIDER=anthropic` | https://console.anthropic.com |
| `LLAMA_CLOUD_API_KEY` | PDF uploads only | https://cloud.llamaindex.ai |

Keys are read from `.env`, then from Streamlit secrets (`.streamlit/secrets.toml` or
Streamlit Cloud). You can also paste a key into the sidebar for the current session.
JSON and Markdown uploads, chunking, and retrieval work with **no keys at all**.

## Usage

1. **Register** and **log in**.
2. **Upload** — choose a file type, upload, click **Process & Store**.
3. **View Chunks** — inspect how each document was split.
4. **Ask a Question** — pick `top_k`, ask, and read the answer with its retrieved chunks.

## Project layout

```
.
├── app.py                    # Streamlit UI / entry point
├── config.py                 # all tunables + secret loading
├── auth/auth_service.py      # register / login
├── database/
│   ├── schema.sql            # users, documents, chunks, qa_history
│   └── db_utils.py           # connection + init
├── ingestion/
│   ├── loaders.py            # pdf / json / markdown -> text
│   └── chunker.py            # text -> sentence-aware chunks
├── retrieval/
│   ├── embeddings.py         # BaseEmbedder, HashingEmbedder, SentenceTransformerEmbedder
│   ├── vector_store.py       # store embeddings + cosine search
│   └── retriever.py          # embed query + search
├── qa/qa_engine.py           # prompt building + Groq / Claude call
├── services/
│   ├── document_service.py   # upload pipeline + delete
│   └── history_service.py    # QA history
└── tests/                    # pytest suite (no network or API keys needed)
```

### Swapping components

- **Embeddings:** change `get_default_embedder()` in `retrieval/embeddings.py`.
  If you change the embedder, re-upload your documents so stored vectors match.
- **Vector store:** replace `vector_store.py` with FAISS / Chroma / pgvector; `retriever.py`
  and the UI don't change.
- **LLM:** add a `_call_<provider>()` function in `qa/qa_engine.py` and list it in
  `SUPPORTED_PROVIDERS`.

## Development

```bash
pip install -r requirements-dev.txt
pytest          # run tests
ruff check .    # lint
```

CI runs both on every push and pull request. See [CONTRIBUTING.md](CONTRIBUTING.md).

## Limitations

- Vector search loads a user's embeddings into memory. That's fine for hundreds of
  documents; for much larger collections, switch to a dedicated vector store.
- The default hashing embedder matches words, not meaning. Use sentence-transformers
  for semantic search.

## Versioning

This project follows [Semantic Versioning](https://semver.org): `MAJOR.MINOR.PATCH`.
The current version is in `config.py` (`__version__`) and shown in the app sidebar.
See [CHANGELOG.md](CHANGELOG.md) for what changed in each release.

## License

[MIT](LICENSE)
