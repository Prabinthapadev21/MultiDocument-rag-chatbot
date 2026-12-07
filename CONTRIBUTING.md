# Contributing

Thanks for helping improve this project! Bug reports, docs fixes and features are all welcome.

## Getting set up

```bash
git clone https://github.com/Prabinthapadev21/MultiDocument-rag-chatbot.git
cd MultiDocument-rag-chatbot
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements-dev.txt
cp .env.example .env
```

## Before opening a pull request

```bash
ruff check .
pytest
```

- Keep each change focused; one fix or feature per PR.
- Add or update a test in `tests/` for any behaviour change. Tests must not call
  real APIs; mock the LLM call (see `tests/test_qa_engine.py`).
- Respect the module boundaries: the UI calls `services/`, services call
  `ingestion/` and `retrieval/`, and only `database/db_utils.py` opens SQLite.
- Never commit `.env`, `secrets.toml` or `*.db` files.

## Good first issues

- A `.docx` loader in `ingestion/loaders.py`
- Streaming answers in the QA page
- A FAISS or Chroma backend for `retrieval/vector_store.py`
- Exporting QA history to CSV

## Releasing a new version (maintainers)

1. Bump `__version__` in `config.py` (bug fix → PATCH, new feature → MINOR, breaking change → MAJOR).
2. Move the `Unreleased` notes in `CHANGELOG.md` under a new version heading with today's date.
3. Commit, then tag and push: `git tag -a vX.Y.Z -m "vX.Y.Z" && git push origin vX.Y.Z`.
4. On GitHub, open **Releases → Draft a new release**, pick the tag, and paste the changelog notes.

## Reporting bugs

Open an issue with steps to reproduce, what you expected, what happened, and your
Python version. Please report security problems privately (see [SECURITY.md](SECURITY.md)).
