# Changelog

All notable changes to this project are documented here.
The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project uses [Semantic Versioning](https://semver.org/).

## [Unreleased]

## [1.0.0] - 2026-12-07

First versioned release.

### Added
- Choice of LLM provider in the sidebar: Groq or Anthropic Claude.
- Delete button for uploaded documents (removes their chunks too).
- 20 MB upload size limit.
- Version number shown in the app sidebar.
- Test suite (pytest) that needs no API keys, plus ruff linting.
- GitHub Actions CI on Python 3.11 and 3.12.
- `LICENSE` (MIT), `CONTRIBUTING.md`, `SECURITY.md`, `.env.example`, `CHANGELOG.md`.

### Changed
- Rewrote the README with setup, API key table, architecture and project layout.
- Trimmed `requirements.txt` to the packages the app actually uses.
- Vector search is vectorised with NumPy (faster on larger collections).
- Minimum password length raised from 4 to 8 characters.

### Fixed
- App crashed on start because `scikit-learn` was missing from requirements.
- App crashed locally when no `.streamlit/secrets.toml` existed.
- Sidebar asked for an "Anthropic API key" but sent it to Groq.
- A failed upload could leave a document saved with no chunks.
- Chunking failed on shared installs (CI, Streamlit Cloud) because NLTK refused
  LlamaIndex's group-writable data folder.
- Chunk viewer could show another user's chunks by document id.

### Security
- Constant-time password hash comparison.
- Same error for unknown user and wrong password (no username enumeration).
- Password hash and salt are no longer kept in the Streamlit session.

## [0.1.0] - 2026-07-01

Initial project: Streamlit + SQLite RAG app with login, PDF/JSON/Markdown upload,
chunk viewer, retrieval with scores, Groq answers and QA history.

[Unreleased]: https://github.com/Prabinthapadev21/MultiDocument-rag-chatbot/compare/v1.0.0...HEAD
[1.0.0]: https://github.com/Prabinthapadev21/MultiDocument-rag-chatbot/releases/tag/v1.0.0
