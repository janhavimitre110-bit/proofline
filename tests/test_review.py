import pytest
from fastapi.testclient import TestClient
from app.main import app


def test_preview():
    response = TestClient(app).post("/repair", json={"amount": 500, "discount": 100})
    result = response.json()
    assert result["review"]["approved"]
    assert "ZeroDivisionError" in result["draft"]["body"]


@pytest.mark.parametrize("change", ["0", "open('example')", "total\nextra = 1"])
def test_reject_changes(change):
    from app.review import audit
    before = "    share = first_item / total\n"
    assert not audit(before, f"    share = {change}\n", True)["approved"]


def test_preview_requires_approved_run(tmp_path):
    from app.draft import prepare
    with pytest.raises(SystemExit):
        prepare(tmp_path, tmp_path / "demo", {"runner": "local"})
