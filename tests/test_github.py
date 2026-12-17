import httpx
import pytest
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


@pytest.mark.parametrize("text,category", [
    ("Connection refused", "network_error"),
    ("Button alignment", "ui_bug"),
    ("High CPU", "performance_issue"),
])
def test_categories(text, category):
    assert client.post("/triage", json={"title": text}).json()["category"] == category


@pytest.mark.parametrize("status,data,expected", [
    (200, {"title": "Timeout", "body": None}, 200),
    (200, {"pull_request": {}}, 422),
    (404, {}, 404),
    (429, {}, 429),
    (500, {}, 502),
])
def test_import(monkeypatch, status, data, expected):
    def fake_get(url, **kwargs):
        assert url == "https://api.github.com/repos/example/project/issues/42"
        return httpx.Response(status, json=data)

    monkeypatch.setattr(httpx, "get", fake_get)
    response = client.get("/github/example/project/issues/42")
    assert response.status_code == expected
    if expected == 200:
        assert response.json()["category"] == "network_error"


def test_issue_preview(monkeypatch):
    def get(url, **kwargs):
        return httpx.Response(200, json={"title": "Bug", "body": "High CPU"})
    monkeypatch.setattr(httpx, "get", get)
    data = client.get("/github/example/project/issues/42").json()
    assert data["body"] == "High CPU"
    assert data["category"] == "performance_issue"
    assert "GitHub issue" in client.get("/").text
