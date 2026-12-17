"""Only run the reviewed checkout fixture with validated integer arguments."""
import difflib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
from threading import BoundedSemaphore

from fastapi import HTTPException

from app.proposal import propose
from app.review import audit, preview

slots = BoundedSemaphore(2)
fixture = Path(__file__).resolve().parents[1] / "examples" / "checkout.py"


def reproduce(amount: int, discount: int, *, repair=False, ai=False):
    if ai and _runner() != "docker":
        raise HTTPException(503, "AI repairs require PROOFLINE_RUNNER=docker")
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
            if discount == 100:
                test += f"    assert checkout({amount:d}, 100)['first_item_share'] == 0.0\n"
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
            result = dict(runner=_runner(), fixture="examples/checkout.py", test=test, log=run.stdout,
                          reproduced=reproduced, verified=False)
            if repair:
                result.update(review=None, draft=None, strategy="gemini" if ai else "rule", model=None, baseline=baseline.stdout, patch=None, after=None)
                if reproduced:
                    result.update(_verify(folder, run.stdout, ai))
                    result["draft"] = preview(result)
            return result
    except subprocess.TimeoutExpired:
        raise HTTPException(504, "Checkout test timed out") from None
    finally:
        slots.release()


def _run(folder, *targets):
    if _runner() == "docker":
        return _docker(folder, targets)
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


def _verify(folder, failure, ai):
    source = folder / "checkout.py"
    before = source.read_text(encoding="utf-8")
    target = "    share = first_item / total\n"
    if before.count(target) != 1:
        raise HTTPException(409, "Unsupported checkout implementation")
    model, expression = (propose(before, failure) if ai else
                         (None, "first_item / total if total else 0.0"))
    after = before.replace(target, f"    share = {expression}\n")
    source.write_text(after, encoding="utf-8")
    check = _run(folder, "test_checkout.py", "test_controls.py")
    passed = check.returncode == 0 and "4 passed" in check.stdout
    patch = "".join(difflib.unified_diff(
        before.splitlines(True), after.splitlines(True),
        "a/examples/checkout.py", "b/examples/checkout.py",
    ))
    review = audit(before, after, passed)
    approved = review["approved"]
    return dict(model=model, after=check.stdout, verified=approved, review=review,
                patch=patch if approved else None)


def _runner():
    name = os.getenv("PROOFLINE_RUNNER", "local")
    if name not in {"local", "docker"}:
        raise HTTPException(503, "PROOFLINE_RUNNER must be local or docker")
    return name


def _docker(folder, targets):
    files = {name: (folder / name).read_text(encoding="utf-8")
             for name in ("checkout.py", *targets)}
    command = [
        "docker", "run", "--rm", "-i", "--pull=never", "--network=none",
        "--read-only", "--tmpfs", "/tmp:rw,noexec,nosuid,nodev,size=32m",
        "--cap-drop=ALL", "--security-opt=no-new-privileges",
        "--memory=256m", "--cpus=1", "--pids-limit=64",
        "proofline-runner:1", *targets,
    ]
    try:
        run = subprocess.run(command, input=json.dumps(files), capture_output=True,
                             text=True, timeout=35)
    except OSError:
        raise HTTPException(503, "Docker CLI unavailable") from None
    if run.returncode == 124:
        raise HTTPException(504, "Container test timed out")
    if run.returncode not in (0, 1) or not run.stdout.strip():
        raise HTTPException(503, "Check Docker and the proofline-runner:1 image")
    return run
