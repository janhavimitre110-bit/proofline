"""Only repository-owned expressions and literals enter the test module."""
import difflib
from hashlib import sha256
from typing import Literal

from fastapi import HTTPException
from pydantic import BaseModel

from app.analysis import generate
from app.catalog import CATALOG
from app.reproduce import _run, _runner

IMPORTS = """import calendar
import csv
import json
import math
import statistics
import unicodedata
from datetime import timedelta
from decimal import Decimal, ROUND_HALF_UP
from urllib.parse import quote_plus, urlsplit


"""


class Choice(BaseModel):
    selection: Literal["A", "B"]


def source(key, expression):
    return IMPORTS + f"def repair_{key}(x):\n    return {expression}\n"


def tests(key, rows):
    blocks = [f"from checkout import repair_{key}"]
    for i, (value, expected) in enumerate(rows):
        blocks.append(f"def test_{key}_{i}():\n"
                      f"    actual = repair_{key}({ascii(value)})\n"
                      f"    expected = {ascii(expected)}\n"
                      "    assert type(actual) is type(expected) and actual == expected")
    return "\n\n".join(blocks) + "\n"


def check_library(folder, key, ai):
    case = CATALOG[key]
    before = source(key, case.broken)
    module = folder / "checkout.py"
    module.write_text(before, encoding="utf-8")
    control = "test_controls.py"
    regression = "test_checkout.py"
    test = tests(key, case.rows[-1:])
    (folder / control).write_text(tests(key, case.rows[:-1]), encoding="utf-8")
    (folder / regression).write_text(test, encoding="utf-8")
    baseline = _run(folder, control)
    if baseline.returncode or "3 passed" not in baseline.stdout:
        raise HTTPException(409, "Controls failed. Check the fixture.")
    red = _run(folder, regression)
    error = {"mean": "ZeroDivisionError", "ratio": "ZeroDivisionError", "first": "IndexError"}.get(key, "assert")
    signature = f"FAILED {regression}::test_{key}_0 - "
    expected = ("AssertionError", "assert ") if error == "assert" else (error,)
    if red.returncode != 1 or not any(signature + kind in red.stdout for kind in expected):
        raise HTTPException(409, "Expected regression absent. No change made.")

    expression, model = case.fixed, None
    if ai:
        # A constant fits the reported failure but violates existing behavior.
        options = [expression, ascii(case.rows[-1][1])]
        if sha256(key.encode()).digest()[0] % 2:
            options.reverse()
        choices = dict(zip("AB", options))
        model, answer = generate(
            "Select the expression that fixes the regression and preserves all controls.",
            dict(task=case.description, source=before, examples=case.rows, choices=choices), Choice)
        expression = choices[answer.selection]
    after = source(key, expression)
    module.write_text(after, encoding="utf-8")
    green = _run(folder, control, regression)
    approved = green.returncode == 0 and "4 passed" in green.stdout
    patch = "".join(difflib.unified_diff(before.splitlines(True), after.splitlines(True),
                                         "a/checkout.py", "b/checkout.py"))
    return dict(fixture=f"catalog/{key}", runner=_runner(), model=model,
                strategy="gemini" if ai else "rule", test=test, baseline=baseline.stdout,
                log=red.stdout, after=green.stdout, verified=approved, reproduced=True,
                patch=patch if approved else None, fixed=after if approved else None,
                suite=tests(key, case.rows), original=before,
                review=dict(approved=approved, requirement=case.description, examples=case.rows))
