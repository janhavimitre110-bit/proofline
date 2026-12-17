import pytest
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)
source = "def eligible(age):\n    return age > 18"
checks = [[17, False], [18, True], [19, True]]


def solve(code=source, rows=checks):
    return client.post("/custom", json={"source": code, "checks": rows})


def test_unique_repair():
    result = solve().json()
    assert result["verified"] and "age >= 18" in result["patch"]
    assert result["before"] == [False, False, True]
    assert result["after"] == [False, True, True]
    assert "predicate(18) is True" in result["test"]


def test_no_failure():
    result = solve(source.replace(">", ">=")).json()
    assert not result["reproduced"] and not result["patch"]


@pytest.mark.parametrize("rows", [
    [[17, False], [18, True]], [[17, True], [18, False], [19, True], [20, False]]
])
def test_uncertain(rows):
    result = solve(rows=rows).json()
    assert not result["verified"] and not result["patch"]


@pytest.mark.parametrize("code", [source + "\n    print(1)", "import os", source.replace("age >", "x >"), source.replace("eligible", "for")])
def test_unsupported(code):
    assert solve(code).status_code == 422


@pytest.mark.parametrize("rows", [[[1, True], [1, False]], [[True, True], [2, 1]], []])
def test_bad_checks(rows):
    assert solve(rows=rows).status_code == 422


def test_probe_separates_candidates():
    result = solve(rows=checks[:2]).json()
    assert result["probe"] == 19
    assert set(result["candidates"]) == {">=", "=="}


def test_reserved_name():
    assert solve(source.replace("age", "__debug__")).status_code == 422


def test_negative_threshold_and_windows_newlines():
    result = solve("def cold(t):\r\n    return t < -5\r\n",
                   [[-6, True], [-5, True], [-4, False]]).json()
    assert "t <= -5" in result["fixed"]
