import json

import httpx
import pytest
from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)
issue = {"title": "Checkout fails", "body": "ZeroDivisionError"}
answer = {"likely_cause": "Zero divisor", "suggested_fix": "Guard zero",
          "regression_test": "Check a free order"}


@pytest.fixture(autouse=True)
def setup(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "fake-test-key")
    monkeypatch.setenv("GEMINI_MODEL", "gemini-test")
    monkeypatch.setattr(httpx, "post", lambda *a, **kw: pytest.fail("Unexpected call"))


def test_success(monkeypatch):
    def post(url, **options):
        assert url.endswith("/gemini-test:generateContent")
        assert options["headers"]["x-goog-api-key"] == "fake-test-key"
        assert "fake-test-key" not in url + str(options["json"])
        assert issue["body"] in str(options["json"]["contents"])
        parts = [{"text": json.dumps(answer)}]
        return httpx.Response(200, json={"candidates": [{"content": {"parts": parts}}]})

    monkeypatch.setattr(httpx, "post", post)
    result = client.post("/analyze", json=issue).json()
    assert result["analysis"] == answer
    assert result["verified"] is False


@pytest.mark.parametrize("status,expected", [(200,502),(400,503),(403,503),(404,503),(429,429),(503,503)])
def test_errors(monkeypatch, status, expected):
    monkeypatch.setattr(httpx, "post", lambda *a, **kw: httpx.Response(status, text="fake-test-key"))
    response = client.post("/analyze", json=issue)
    assert response.status_code == expected
    assert "fake-test-key" not in response.text


def test_missing_key(monkeypatch):
    monkeypatch.delenv("GEMINI_API_KEY")
    assert client.post("/analyze", json=issue).status_code == 503
    assert client.post("/triage", json=issue).status_code == 200


def test_timeout(monkeypatch):
    def timeout(*args, **kwargs):
        raise httpx.ReadTimeout("timeout")
    monkeypatch.setattr(httpx, "post", timeout)
    assert client.post("/analyze", json=issue).status_code == 504
