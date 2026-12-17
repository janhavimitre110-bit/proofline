import json
import os
import sqlite3

import httpx
from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_migrate_history():
    with sqlite3.connect(os.environ["PROOFLINE_DB"]) as db:
        db.execute("""CREATE TABLE runs (id INTEGER PRIMARY KEY, created TEXT,
            scenario TEXT, strategy TEXT, runner TEXT, model TEXT, status TEXT,
            elapsed_ms INTEGER, http_status INTEGER)""")
        db.execute("INSERT INTO runs (id, scenario) VALUES (1, 'expiry')")
    result = client.post("/repair", json={"amount": 500, "discount": 25}).json()
    assert result["usage"] == []
    new, old = client.get("/history").json()
    assert old["usage"] is None and old["scenario"] == "expiry"
    assert new["usage"] == []


def test_provider_usage(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "dummy")
    answer = dict(likely_cause="a", suggested_fix="b", regression_test="c")
    data = {"candidates": [{"content": {"parts": [{"text": json.dumps(answer)}]}}],
            "usageMetadata": {"promptTokenCount": 12, "candidatesTokenCount": 3,
                              "thoughtsTokenCount": 2, "totalTokenCount": 17}}
    monkeypatch.setattr(httpx, "post", lambda *a, **kw: httpx.Response(200, json=data))
    usage = client.post("/analyze", json={"title": "example"}).json()["usage"]
    assert len(usage) == 1 and usage[0]["total"] == 17 and usage[0]["thinking"] == 2
    assert client.get("/history").json() == []


def test_failed_call(monkeypatch):
    from app.history import record
    from app.analysis import diagnose
    from fastapi import HTTPException
    import pytest

    monkeypatch.setenv("GEMINI_API_KEY", "dummy")
    monkeypatch.setattr(httpx, "post", lambda *a, **kw: httpx.Response(429))
    with pytest.raises(HTTPException):
        record("checkout", True, lambda: diagnose("private", "text"))
    row = client.get("/history").json()[0]
    assert row["usage"][0]["total"] is None
    assert "private" not in str(row)
