import pytest
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


@pytest.mark.parametrize("case,op", [("expiry", ">="), ("calendar", "<=")])
def test_boundary(case, op):
    result = client.post("/cases/" + case).json()
    assert result["verified"] and result["reproduced"]
    assert "assert False is True" in result["log"]
    assert op in result["patch"]
    assert "4 passed" in result["after"]


def test_unknown_case():
    assert client.post("/cases/other").status_code == 422


def test_wrong_proposal(monkeypatch):
    from app import boundaries
    monkeypatch.setattr(boundaries, "_runner", lambda: "docker")
    monkeypatch.setattr(boundaries, "generate", lambda *args: ("stub", boundaries.Comparison(operator="<")))
    result = client.post("/cases/expiry?ai=true").json()
    assert not result["verified"] and result["patch"] is None
