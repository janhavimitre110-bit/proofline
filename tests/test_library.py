from fastapi.testclient import TestClient
import pytest
from app.main import app
from app.catalog import CATALOG

client = TestClient(app)


def test_discovery():
    response = client.get("/scenarios")
    assert response.status_code == 200
    cases = response.json()
    assert len({c["id"] for c in cases}) == len(cases) >= 40
    assert all(c["title"] and c["group"] and c["description"] for c in cases)


def test_repair(tmp_path, monkeypatch):
    monkeypatch.setenv("PROOFLINE_DB", str(tmp_path / "runs.db"))
    result = client.post("/cases/median").json()
    assert result["verified"] and "4 passed" in result["after"]
    assert client.get("/history").json()[0]["scenario"] == "median"




@pytest.mark.parametrize("key", CATALOG)
def test_full_pipeline(key, tmp_path, monkeypatch):
    monkeypatch.setenv("PROOFLINE_DB", str(tmp_path / "runs.db"))
    response = client.post("/cases/" + key)
    assert response.status_code == 200, response.text
    data = response.json()
    assert data["verified"] and data["patch"] and data["reproduced"]
    assert "3 passed" in data["baseline"] and "4 passed" in data["after"]
    assert data["suite"].count("def test_") == 4


@pytest.mark.parametrize("key", CATALOG)
def test_overfit_rejected(key, monkeypatch, tmp_path):
    from app import library
    case = CATALOG[key]

    def constant(prompt, data, schema):
        label = next(k for k, value in data["choices"].items() if value == ascii(case.rows[-1][1]))
        return "stub", schema(selection=label)

    monkeypatch.setattr(library, "generate", constant)
    result = library.check_library(tmp_path, key, True)
    assert not result["verified"] and not result["patch"] and not result["fixed"]


def test_catalog_ai_requires_docker(monkeypatch):
    monkeypatch.setenv("PROOFLINE_RUNNER", "local")
    assert client.post("/cases/mean?ai=true").status_code == 503
