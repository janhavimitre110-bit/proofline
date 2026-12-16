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


def test_repair():
    from app.reproduce import fixture
    before = fixture.read_bytes()
    result = client.post("/repair", json={"amount": 500, "discount": 100}).json()
    assert result["verified"] and result["reproduced"]
    assert "ZeroDivisionError" in result["log"]
    assert "4 passed" in result["after"]
    assert "+    share =" in result["patch"]
    assert fixture.read_bytes() == before


def test_no_unnecessary_patch():
    result = client.post("/repair", json={"amount": 500, "discount": 25}).json()
    assert not result["reproduced"] and not result["verified"]
    assert result["patch"] is None
