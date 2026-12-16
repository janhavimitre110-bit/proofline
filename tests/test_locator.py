import pytest
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


@pytest.mark.parametrize("path", ["app/triage.py", r"C:\Projects\proofline\app\triage.py"])
def test_location(path):
    body = f'File "{path}", line 4, in classify'
    result = client.post("/locate", json={"title": "Crash", "body": body})
    assert result.json()["location"] == {
        "file": "app/triage.py", "line": 4, "function": "classify"
    }


@pytest.mark.parametrize("body", [
    "Cookie support?", 'File "other.py", line 4',
    'File "app/triage.py", line 999', 'File "app/triage.py", line 4, in unrelated',
])
def test_unknown(body):
    result = client.post("/locate", json={"title": "Crash", "body": body})
    assert result.json()["location"] is None
