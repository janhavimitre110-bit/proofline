"""Only run the reviewed checkout fixture with validated integer arguments."""
import os
from pathlib import Path
import subprocess
import sys
import tempfile
from threading import BoundedSemaphore

from fastapi import HTTPException

slots = BoundedSemaphore(2)
fixture = Path(__file__).resolve().parents[1] / "examples" / "checkout.py"


def reproduce(amount: int, discount: int):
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
            env = {k: os.environ[k] for k in ("PATH", "SYSTEMROOT", "TEMP", "TMP") if k in os.environ}
            env["PYTEST_DISABLE_PLUGIN_AUTOLOAD"] = "1"
            run = subprocess.run(
                [sys.executable, "-m", "pytest", "-q", "--tb=short", "--confcutdir=.", "test_checkout.py"],
                cwd=folder, env=env, capture_output=True, text=True, timeout=15,
            )
            reproduced = (run.returncode == 1 and "checkout.py:" in run.stdout
                          and "FAILED test_checkout.py::test_total - ZeroDivisionError" in run.stdout)
            if run.returncode and not reproduced:
                raise HTTPException(500, "Unexpected test failure. Check the demo fixture and pytest.")
            return dict(fixture="examples/checkout.py", test=test, log=run.stdout,
                        reproduced=reproduced, verified=False)
    except subprocess.TimeoutExpired:
        raise HTTPException(504, "Checkout test timed out") from None
    finally:
        slots.release()
