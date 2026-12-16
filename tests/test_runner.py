import subprocess
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_docker_unavailable(monkeypatch):
    monkeypatch.setenv("PROOFLINE_RUNNER", "docker")
    monkeypatch.setenv("GEMINI_API_KEY", "example-sentinel")

    def missing(command, **kwargs):
        assert command[:2] == ["docker", "run"]
        assert "--network=none" in command and "--read-only" in command
        assert "example-sentinel" not in str(kwargs)
        raise FileNotFoundError

    monkeypatch.setattr(subprocess, "run", missing)
    response = client.post("/repair", json={"amount": 500, "discount": 100})
    assert response.status_code == 503


def test_invalid_runner(monkeypatch):
    monkeypatch.setenv("PROOFLINE_RUNNER", "dokcer")
    assert client.post("/reproduce", json={"amount": 1, "discount": 25}).status_code == 503
