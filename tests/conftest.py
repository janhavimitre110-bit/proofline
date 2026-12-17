import pytest


@pytest.fixture(autouse=True)
def temporary_history(tmp_path, monkeypatch):
    monkeypatch.setenv("PROOFLINE_DB", str(tmp_path / "history.sqlite3"))
