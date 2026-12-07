"""
config.py
---------
All tunables in one place. Secrets are read from environment variables
(or a local .env file) first, then from Streamlit secrets as a fallback.
"""

import os

from dotenv import load_dotenv

load_dotenv()


def _get_secret(name: str) -> str | None:
    """Read a secret from env vars, falling back to Streamlit secrets.

    Never raises: st.secrets throws if no secrets.toml exists, which would
    otherwise crash the app (and every test) on import.
    """
    value = os.getenv(name)
    if value:
        return value
    try:
        import streamlit as st

        return st.secrets.get(name)
    except Exception:
        return None


# Semantic version (MAJOR.MINOR.PATCH). Bump it with each release and
# add a matching entry to CHANGELOG.md.
__version__ = "1.0.0"

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.getenv("RAG_DB_PATH", os.path.join(BASE_DIR, "app_data.db"))

LLAMA_CLOUD_API_KEY = _get_secret("LLAMA_CLOUD_API_KEY")
GROQ_API_KEY = _get_secret("GROQ_API_KEY")
ANTHROPIC_API_KEY = _get_secret("ANTHROPIC_API_KEY")

# Chunk sizes are in tokens (LlamaIndex SentenceSplitter counts tokens).
CHUNK_SIZE_TOKENS = 512
CHUNK_OVERLAP_TOKENS = 100

EMBEDDING_DIM = 1024
TOP_K_DEFAULT = 4

# LLM providers: "groq" or "anthropic"
LLM_PROVIDER_DEFAULT = os.getenv("LLM_PROVIDER", "groq").lower()
LLM_MAX_TOKENS = 1024
GROQ_MODEL = "llama-3.3-70b-versatile"
ANTHROPIC_MODEL = os.getenv("ANTHROPIC_MODEL", "claude-sonnet-5-5")

# Upload limits
MAX_UPLOAD_MB = 20

PBKDF2_ITERATIONS = 200_000
SALT_BYTES = 16
MIN_PASSWORD_LENGTH = 8
