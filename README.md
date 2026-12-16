# proofline
An AI-powered bug-to-PR triage agent that reproduces reported bugs, generates regression tests, verifies fixes in isolated environments, and opens draft pull requests.

## Starter milestone
The API validates issue text and routes reports to manual review. Automated repairs and GitHub integration are planned.

Run these commands from PowerShell in the repository root.

    python -m venv .venv
    .\.venv\Scripts\python.exe -m pip install -r requirements.txt
    .\.venv\Scripts\python.exe -m pytest -q
    .\.venv\Scripts\python.exe -m uvicorn app.main:app --reload

Open http://127.0.0.1:8000/docs and try POST /triage with the example below.

    {"title":"Checkout fails","body":"Traceback (most recent call last):\nValueError: invalid coupon"}

## First exercise
Remove the xfail decorator above test_traceback in tests/test_api.py. Run the tests to see the failure. Update classify in app/triage.py so a Python traceback header anywhere in the body yields python_error. Preserve needs_review for ordinary reports. Run the tests again and record the outcome.
