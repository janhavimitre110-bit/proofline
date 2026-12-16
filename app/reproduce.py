"""Only run the reviewed checkout fixture with validated integer arguments."""
import difflib
import os
from pathlib import Path
import subprocess
import sys
import tempfile
from threading import BoundedSemaphore

from fastapi import HTTPException

slots = BoundedSemaphore(2)
fixture = Path(__file__).resolve().parents[1] / "examples" / "checkout.py"


def reproduce(amount: int, discount: int, *, repair=False):
    if not slots.acquire(blocking=False):
        raise HTTPException(429, "Checkout workers busy")
    try:
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            (folder / "checkout.py").write_bytes(fixture.read_bytes())
            expected = amount * 100 - amount * discount
            test = (
                "from checkout import checkout\n\n"
                "def test_total():\n"
                f"    assert checkout({amount:d}, {discount:d})['total_paise'] == {expected:d}\n"
            )
            (folder / "test_checkout.py").write_text(test, encoding="utf-8")
            if repair:
                (folder / "test_controls.py").write_text(CONTROLS, encoding="utf-8")
                baseline = _run(folder, "test_controls.py")
                if baseline.returncode:
                    raise HTTPException(500, "Baseline failed. No repair attempted.")
            run = _run(folder, "test_checkout.py")
            reproduced = (run.returncode == 1 and "checkout.py:" in run.stdout
                          and "FAILED test_checkout.py::test_total - ZeroDivisionError" in run.stdout)
            if run.returncode and not reproduced:
                raise HTTPException(500, "Unexpected test failure. Check the demo fixture and pytest.")
            result = dict(fixture="examples/checkout.py", test=test, log=run.stdout,
                          reproduced=reproduced, verified=False)
            if repair:
                result.update(baseline=baseline.stdout, patch=None, after=None)
                if reproduced:
                    result.update(_verify(folder))
            return result
    except subprocess.TimeoutExpired:
        raise HTTPException(504, "Checkout test timed out") from None
    finally:
        slots.release()


def _run(folder, *targets):
    env = {k: os.environ[k] for k in ("PATH", "SYSTEMROOT", "TEMP", "TMP") if k in os.environ}
    env["PYTEST_DISABLE_PLUGIN_AUTOLOAD"] = "1"
    return subprocess.run(
        [sys.executable, "-B", "-m", "pytest", "-q", "--tb=short", "--confcutdir=.", *targets],
        cwd=folder, env=env, capture_output=True, text=True, timeout=15,
    )


CONTROLS = """from checkout import checkout

def test_partial():
    assert checkout(500, 25) == {"total_paise": 37500, "first_item_share": 0.5}

def test_full_price():
    assert checkout(500, 0) == {"total_paise": 50000, "first_item_share": 0.5}

def test_odd_total():
    assert checkout(1, 97) == {"total_paise": 3, "first_item_share": 1 / 3}
"""


def _verify(folder):
    source = folder / "checkout.py"
    before = source.read_text(encoding="utf-8")
    target = "    share = first_item / total\n"
    if before.count(target) != 1:
        raise HTTPException(409, "Unsupported checkout implementation")
    after = before.replace(target, "    share = first_item / total if total else 0.0\n")
    source.write_text(after, encoding="utf-8")
    check = _run(folder, "test_checkout.py", "test_controls.py")
    passed = check.returncode == 0 and "4 passed" in check.stdout
    patch = "".join(difflib.unified_diff(
        before.splitlines(True), after.splitlines(True),
        "a/examples/checkout.py", "b/examples/checkout.py",
    ))
    return dict(after=check.stdout, verified=passed, patch=patch if passed else None)
