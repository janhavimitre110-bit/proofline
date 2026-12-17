from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_feature():
    issue = {"title": "Cookie support?", "body": "An feature request (not found in documentation)."}
    assert client.post("/triage", json=issue).json()["category"] == "feature_request"
    assert client.get("/history").json() == []


def test_history(monkeypatch):
    monkeypatch.setenv("PROOFLINE_RUNNER", "local")
    data = {"amount": 500, "discount": 25}
    client.post("/repair", json=data)
    assert client.post("/repair/ai", json=data).status_code == 503
    error, control = TestClient(app).get("/history").json()
    assert error["status"] == "error"
    assert control["status"] == "no_failure"
    assert control["elapsed_ms"] > 0 and control["model"] is None
    assert "log" not in control
