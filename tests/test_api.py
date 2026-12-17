import pytest
from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_health():
    assert client.get("/health").json() == {"status": "ok"}


def test_unknown_issue():
    response = client.post("/triage", json={"title": " Checkout fails "})
    assert response.json() == {"title": "Checkout fails", "category": "needs_review"}


@pytest.mark.parametrize("issue", [{}, {"title": "  "}, {"title": "x" * 201}])
def test_invalid_issue(issue):
    assert client.post("/triage", json=issue).status_code == 422



def test_traceback():
    issue = {"title": "Checkout fails", "body": "Traceback (most recent call last):\nValueError: invalid coupon"}
    assert client.post("/triage", json=issue).json()["category"] == "python_error"


def test_dashboard():
    response = client.get("/")
    assert response.status_code == 200
    assert "Proofline" in response.text
