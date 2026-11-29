import sys

import pytest

import database.db


@pytest.fixture
def app(tmp_path, monkeypatch):
    """The Flask app on a freshly seeded temporary database."""
    # Importing app initializes and seeds the database, so redirect it first.
    monkeypatch.setattr(database.db, "DB_PATH", tmp_path / "test.db")
    sys.modules.pop("app", None)
    from app import app as flask_app

    flask_app.config["TESTING"] = True
    yield flask_app
    sys.modules.pop("app", None)
