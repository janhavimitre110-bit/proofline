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

## Gemini analysis
Install requirements and put GEMINI_API_KEY in the ignored .env file beside this README. Set GEMINI_MODEL if your project needs a different structured-output model. The default is gemini-3.1-flash-lite. Restart Uvicorn after changes. Existing environment variables take precedence.

POST /analyze sends the submitted title and body to Google. Use sanitized sample data only. Keep the unauthenticated server on localhost. Check your project's quota and billing before use. Other routes work without Gemini.

    {"title":"Checkout crashes","body":"A 100% coupon on a 500 rupee order triggers ZeroDivisionError. Expected total is zero."}

The response includes the local category and location plus an unverified hypothesis, suggested fix and regression test. No code is applied or executed. A 429 indicates quota or rate limiting, 502 an unusable response, 503 configuration or availability problems and 504 a timeout.
