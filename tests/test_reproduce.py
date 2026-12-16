import pytest
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


@pytest.mark.parametrize("discount,expected", [(100, True), (25, False)])
def test_checkout(discount, expected):
    response = client.post("/reproduce", json={"amount": 500, "discount": discount})
    assert response.status_code == 200
    data = response.json()
    assert data["reproduced"] is expected
    assert data["verified"] is False
    assert "checkout(500," in data["test"]
    assert ("ZeroDivisionError" in data["log"]) is expected


def test_invalid_input():
    assert client.post("/reproduce", json={"amount": "code", "discount": 100}).status_code == 422


def test_division_report():
    issue = {"title": "Checkout", "body": "ZeroDivisionError: division by zero"}
    assert client.post("/triage", json=issue).json()["category"] == "python_error"
