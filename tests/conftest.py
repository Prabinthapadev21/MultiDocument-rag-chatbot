import os
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)


@pytest.fixture
def db(tmp_path, monkeypatch):
    """Point the app at a fresh, empty SQLite file for each test."""
    from database import db_utils

    monkeypatch.setattr(db_utils, "DB_PATH", str(tmp_path / "test.db"))
    db_utils.init_db()
    return db_utils


@pytest.fixture
def retriever():
    from retrieval.retriever import Retriever

    return Retriever()
