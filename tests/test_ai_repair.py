import json
import os

import httpx
import pytest
from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)
case = {"amount": 500, "discount": 100}


def test_requires_docker(monkeypatch):
    monkeypatch.setenv("PROOFLINE_RUNNER", "local")
    assert client.post("/repair/ai", json=case).status_code == 503


@pytest.mark.parametrize("text", ["open('file')", "total.value", "1 ** 200", "1.0 if total == 0 else first_item / total", "0\npass"])
def test_reject_expression(text):
    from app.proposal import validated_expression
    with pytest.raises(ValueError):
        validated_expression(text)


@pytest.mark.skipif(os.getenv("PROOFLINE_RUNNER") != "docker", reason="requires Docker")
@pytest.mark.parametrize("expression,verified", [
    ("0.0 if total == 0 else first_item / total", True),
    ("total == 0 if total == 0 else first_item / total", False),
])
def test_ai_checkout(monkeypatch, expression, verified):
    monkeypatch.setenv("GEMINI_API_KEY", "fake-test-key")

    def post(url, **options):
        assert "ZeroDivisionError" in str(options["json"]["contents"])
        parts = [{"text": json.dumps({"expression": expression})}]
        return httpx.Response(200, json={"candidates": [{"content": {"parts": parts}}]})

    monkeypatch.setattr(httpx, "post", post)
    response = client.post("/repair/ai", json=case)
    assert response.status_code == 200
    result = response.json()
    assert result["verified"] is verified
    assert bool(result["patch"]) is verified
    assert result["model"] and result["strategy"] == "gemini"
