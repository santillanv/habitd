import pytest


@pytest.fixture(autouse=True)
def temp_db(tmp_path, monkeypatch):
    """Every test gets its own empty database, never the real one."""
    monkeypatch.setattr("app.db.DB_PATH", tmp_path / "test.db")
