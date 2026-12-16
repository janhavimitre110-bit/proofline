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

## Public GitHub issues
Try GET /github/psf/requests/issues/1 in Swagger. The reader uses anonymous GitHub API access and returns the title, category and source. Pull requests are rejected. Keyword matching can miss context.

## Traceback lookup
POST /locate accepts the same fields as /triage. Try the following synthetic report in Swagger.

    {"title":"Crash","body":"Traceback (most recent call last):\n  File \"app/triage.py\", line 4, in classify"}

The deepest matching frame points to a candidate function in this checkout's app/*.py files. A null location means no match. Source versions can differ, and a stack frame alone cannot prove the root cause.
