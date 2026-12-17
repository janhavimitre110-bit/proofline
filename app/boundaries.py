import difflib
from pathlib import Path
import subprocess
import tempfile
from typing import Literal

from fastapi import HTTPException
from pydantic import BaseModel

from app.analysis import generate
from app.catalog import CATALOG
from app.library import check_library
from app.reproduce import _run, _runner, slots


class Comparison(BaseModel):
    operator: Literal["<", ">", "<=", ">="]


# Last tuple is the regression. Other inputs must already pass.
CASES = {
    "expiry": ("expired", ">", ">=", [
        ((0,), False), ((59,), False), ((61,), True), ((60,), True)]),
    "calendar": ("valid_day", "<", "<=", [
        ((0, 31), False), ((1, 28), True), ((30, 29), False), ((29, 29), True)]),
}


def run_boundary(case, ai):
    if ai and _runner() != "docker":
        raise HTTPException(503, "AI repairs require Docker")
    if not slots.acquire(blocking=False):
        raise HTTPException(429, "Workers busy")
    try:
        with tempfile.TemporaryDirectory() as tmp:
            if case in CATALOG:
                return check_library(Path(tmp), case, ai)
            return _check(Path(tmp), case, ai)
    except subprocess.TimeoutExpired:
        raise HTTPException(504, "Test timed out") from None
    finally:
        slots.release()


def _check(folder, case, ai):
    function, old, fix, cases = CASES[case]
    name = f"examples/{case}.py"
    before = (Path(__file__).resolve().parents[1] / name).read_text(encoding="utf-8")
    # The v1 Docker image only accepts this fixed module name.
    source = folder / "checkout.py"
    source.write_text(before, encoding="utf-8")
    header = f"from checkout import {function}\n\n"
    tests = []
    for i, (args, expected) in enumerate(cases):
        values = ", ".join(map(str, args))
        tests.append(f"def test_case_{i}():\n    assert {function}({values}) is {expected}\n")
    test = header + tests[-1]
    (folder / "test_controls.py").write_text(header + "\n".join(tests[:-1]), encoding="utf-8")
    (folder / "test_checkout.py").write_text(test, encoding="utf-8")
    baseline = _run(folder, "test_controls.py")
    if baseline.returncode:
        raise HTTPException(409, "Control failure. Repair stopped.")
    red = _run(folder, "test_checkout.py")
    if red.returncode != 1 or "FAILED test_checkout.py::test_case_3 - assert False is True" not in red.stdout:
        raise HTTPException(409, "Expected boundary failure absent. Repair stopped.")
    model = None
    if ai:
        model, answer = generate(
            f"Choose a replacement for the final {old} comparison to satisfy the test and docstring.",
            {"source": before, "test": test, "failure": red.stdout}, Comparison)
        fix = answer.operator
    if before.count(f" {old} ") != 1:
        raise HTTPException(409, "Unexpected comparison count")
    after = before.replace(f" {old} ", f" {fix} ")
    source.write_text(after, encoding="utf-8")
    green = _run(folder, "test_controls.py", "test_checkout.py")
    approved = old != fix and green.returncode == 0 and "4 passed" in green.stdout
    patch = "".join(difflib.unified_diff(before.splitlines(True), after.splitlines(True),
                                         "a/" + name, "b/" + name))
    return dict(fixture=name, runner=_runner(), model=model, strategy="gemini" if ai else "rule",
                test=test, baseline=baseline.stdout, log=red.stdout, after=green.stdout,
                reproduced=True, verified=approved, patch=patch if approved else None,
                review={"approved": approved, "operator_changed": old != fix, "function": function})
