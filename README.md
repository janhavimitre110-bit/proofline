# Proofline
[![CI](https://github.com/janhavimitre110-bit/proofline/actions/workflows/ci.yml/badge.svg?branch=starter)](https://github.com/janhavimitre110-bit/proofline/actions/workflows/ci.yml)

A ₹500 order works with a 25% coupon and crashes with a 100% coupon. How can a reviewer tell whether a proposed fix handles both cases? Proofline puts the failing test, patch and before-and-after results together in a draft pull request.

**Inspect the live example** · [Bug report #2](https://github.com/janhavimitre110-bit/proofline/issues/2) → [Docker verification](https://github.com/janhavimitre110-bit/proofline/actions/runs/50055841261) → [Draft PR #3](https://github.com/janhavimitre110-bit/proofline/pull/3) · [Codex evidence](EVIDENCE_PACK.md)

Proofline can triage public GitHub issues. The Repair lab runs 43 bundled Python scenarios. Custom rule accepts your own comparison and examples. Only the checkout example supports draft publication. The app keeps the original examples intact so you can repeat the experiment.

## Explore the 43 scenarios

In **Repair lab**, search by topic, name or symptom. Try **CSV** for a quoted comma, **mean** for an empty sample or **century** for the year 1900. Clear the search to restore the full list.

![Proofline verifying the quoted CSV regression](docs/library.png)

The three original scenarios cover checkout, token expiry and leap day. The [catalog](docs/scenarios.md) adds 40 more. Each new case runs three controls, reproduces one failure, and reruns all four checks on a temporary copy. Download the fixed module and suite into an empty folder and run `python -m pytest` in your activated environment.

Local mode uses a reviewed solution. In Docker mode Gemini can choose between two reviewed expressions, including a constant that only fits the failure. Proofline withholds the patch if a control fails. The catalog never executes issue text or model-generated source.

Use `python benchmark.py --all` to check all 43 locally with the default runner. For a subset try `python benchmark.py --case csv --case century`. With Gemini configured, select individual cases for AI comparisons. Bulk AI runs with `--all` are disabled to avoid unintended quota use.

## Try your own boundary bug

[Watch the 36-second walkthrough](https://github.com/janhavimitre110-bit/proofline/raw/starter/docs/walkthrough.mp4) · [Benchmark results](docs/local-results.json)

Open **Custom rule**. A customer aged 18 should qualify under an inclusive minimum age policy. The function currently checks `age > 18`.

| Example | What it tells us |
| --- | --- |
| 17 false | Customers below the threshold should fail. |
| 18 true | The original rule fails. Both `==` and `>=` fit these two examples. |
| 19 true | Only `>=` survives. Download the proposed rule and regression test. |

![Custom rule showing how three examples select an inclusive threshold](docs/custom.png)

Replace the sample with a two-line Python function that returns a comparison between its single argument and an integer constant of up to ten digits. Enter 2–50 distinct integer inputs and booleans. Proofline evaluates six comparison operators locally. It never executes submitted source. It withholds changes when the original already passes, no operator fits, or several candidates remain.

The result covers the supplied examples under integer semantics. Review the downloads in an empty folder, then run `python -m pytest` with pytest installed. Custom checks stay out of server history and cannot publish a PR.

## Start the ZIP

Extract the archive to a writable folder and open a terminal beside `run.py`. Use Python 3.12 or 3.13 with venv and an internet connection for installation.

| Platform | Command |
| --- | --- |
| Windows PowerShell | `python run.py` |
| macOS or Linux | `python3 run.py` |

The launcher creates a project environment in `.venv`, installs dependencies and starts [Proofline](http://127.0.0.1:8000/). Open that link once Uvicorn starts. [Try the checkout demo](#try-the-checkout-demo) without keys or Docker. Stop with Ctrl+C. If port 8000 is busy, stop the previous server first. Use a Git clone for draft publishing.

## Run from a Git clone

Use Git and Python 3.12 or 3.13. The default demo needs no API key, Docker or GitHub sign-in. Keep this unauthenticated app on localhost.

```sh
git clone https://github.com/janhavimitre110-bit/proofline.git
cd proofline
```

**Windows PowerShell**

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe -m uvicorn app.main:app
```

**macOS or Linux**

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m pytest -q
python -m uvicorn app.main:app
```

## Try the checkout demo

1. Open the [Repair lab](http://127.0.0.1:8000/). Select **Checkout discount**, ₹500, **100%** and **Local rule**. Click **Run repair**.
2. Read **Logs**. Three existing tests pass. The new test hits a division by zero because the discounted total is zero.
3. Compare **Patch** and **Test**. The guard gives a free order zero share. All four tests should pass. **Verified** means these checks passed in a temporary copy.
4. Change the discount to **25%** and run again. The order totals ₹375. Expect **No failure** in **Run history**. There is no crash to patch.
5. Compare both attempts in **Run history** and download the JSON. The local rule uses zero Gemini calls.

## Architecture

```mermaid
flowchart TD
    A[Browser or API client] --> B[FastAPI]
    B --> C[Public issue triage]
    C --> D[Local classification]
    C --> E[Optional Gemini suggestions]
    B --> F[Repair lab]
    F --> G[Temporary example and regression test]
    G --> H[Local rule or constrained Gemini proposal]
    H --> I[Run checks locally or in Docker]
    I --> J[Patch and logs in dashboard]
    I --> K[SQLite run history]
```

Gemini repairs require Docker. The separate GitHub workflow uses the checkout rule and runs without a Gemini key.

```mermaid
flowchart LR
    A[Owner applies codex-fix] --> B{Eligible open issue?}
    B -->|No| C[Skip]
    B -->|Yes| D[Reproduce and test in Docker]
    D -->|Verified| E[Draft PR for review]
    D -->|Unverified| F[No publication]
```

## Explore the API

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

## Reproduce a checkout crash
POST /reproduce with {"amount":500,"discount":100} to generate and run a pytest case for the bundled demo. Amount is in rupees and discount is a percentage. Try 25 instead of 100 for a passing control. Read test and log together. Reproduced means the expected division error occurred. Verified stays false until a repair has been checked.

This endpoint uses a deterministic template and a temporary directory. It accepts only integers and runs the trusted example. It does not execute AI output or clone repositories. Docker mode is optional. Keep the API local.

## Verify a checkout repair
POST /repair with {"amount":500,"discount":100}. Three controls run first. The generated test must reproduce ZeroDivisionError before a fixed rule guards the zero denominator in a temporary copy. For this example a free order has zero allocated share. Review the unified diff in patch and compare log with after. Verification covers the generated total assertion and three controls only. The original fixture stays buggy for repeated demos. A 25% discount produces no patch.

## Docker test isolation
Start Docker Desktop with Linux containers. Stop Uvicorn and run from the repository root in PowerShell.

    docker build -t proofline-runner:1 sandbox
    $env:PROOFLINE_RUNNER = "docker"
    .\.venv\Scripts\python.exe -m uvicorn app.main:app --reload

Check the runner field of /repair and /reproduce. For a persistent choice set PROOFLINE_RUNNER=docker in .env and restart. Default local mode requires no Docker. Docker mode returns an error when unavailable and never retries locally.

Each pytest stage receives the fixture and selected tests over stdin in a fresh non-root Linux container without networking or host mounts. The root filesystem is read-only, with scratch space in /tmp. Resource flags require support from the daemon. Only the trusted demo is supported. Keep the API local and never expose the Docker socket.

## Compare a Gemini proposal with the fixed rule
Keep the server on localhost. With Docker mode enabled and Gemini configured, POST /repair/ai with {"amount":500,"discount":100}. Compare with /repair using the same input. The AI route sends the demo checkout source and failure log to Google only after reproducing the crash. It can consume API quota. Use only the supplied example without private data.

The strategy identifies the selected route. A null model means no model proposal was used. The AI route accepts only a conditional expression using two known variables, zero, comparisons and division. It parses and reconstructs the expression before Docker tests a temporary copy. A free order must have zero total and zero share. Only a passing proposal yields a patch. A 502 can mean an invalid proposal. No rule fallback, repository write or PR occurs. This demo covers one assignment in one example. A passing suite does not establish general correctness.

Run the full suite with PROOFLINE_RUNNER=docker. Two integration cases simulate Gemini replies and run the resulting changes in real containers.

## Review and draft PRs
Both repair routes return review checks and draft text after successful verification. Review checks one changed assignment, the restricted expression syntax and the checkout tests. Treat approval as limited to the bundled example.

On a clean starter branch with Docker enabled, preview a fresh run locally.

    .\.venv\Scripts\python.exe -m app.draft

Add --ai for a new Gemini request. The default uses the local rule. Preview creates a disposable clone containing the proposed change and a new regression test. It does not push.

Optional publication requires Git push access and an authenticated GitHub CLI. Running python -m app.draft --publish creates a NEW run and pushes a separate branch to janhavimitre110-bit/proofline, then opens a draft against starter. Adding --ai may produce a different patch from a prior preview. No automatic merge. Close the demo PR without merging because the reproduction suite expects the original fixture to remain broken.

## Dashboard
Open http://127.0.0.1:8000/ after starting Uvicorn. Run the 100% case, inspect the patch and download JSON. Try 25% to see a passing control. Local rule is the default. Gemini requires Docker and a configured key. PR preview is read-only.

[Example draft PR #1](https://github.com/janhavimitre110-bit/proofline/pull/1) contains the guarded division and the regression test.

## Boundary examples
Select Token expiry or Leap day in the dashboard. POST /cases/expiry checks the exact 60-second expiration boundary. POST /cases/calendar checks day 29 against a supplied month length of 29. The example does not compute leap years. Each uses three passing controls and a failing assertion. Add ?ai=true to request one comparison operator from Gemini with Docker enabled. Only a passing repair yields a diff. The runner stages each example as checkout.py for compatibility with the existing Docker image, so the internal test imports use that alias. The diff shows the actual example path. Draft publishing remains checkout-only.

## Public issue triage
Open GitHub issue, paste a public issue URL or choose the example, then click Fetch issue. Proofline retrieves the title and description from GitHub and classifies them locally. Edit sensitive details out of both fields before choosing Analyze with Gemini. Suggestions are unverified. This tab does not run the remote repository or publish changes. Repair lab remains limited to bundled examples. Downloaded repair evidence includes elapsed_ms measured by the browser for the request.

## Run history
The Run history tab and GET /history show the latest 100 API repair attempts since installation. SQLite stores timestamps, scenario, requested strategy, reported model and runner when available, outcome, HTTP status and server duration. Public issue text, keys, logs and diffs are excluded. History is shared by anyone who can reach the server. Keep it on localhost. The default .proofline.sqlite3 file is ignored by Git. PROOFLINE_DB overrides its location. CLI, analysis-only and validation requests are excluded.

Reports explicitly labeled feature request get a separate prompt about desired behavior and acceptance criteria. This keyword heuristic can misclassify reports. Model answers still require review.

## Gemini usage
Repair lab → Usage and Run history → Tokens show Gemini request attempts and provider-reported counts. Expand a total for input, output and thinking. Totals come directly from usageMetadata. A dash means unavailable, including runs before the automatic SQLite migration. Zero calls means no model request. An attempted request may fail without a reported count. Issue analysis shows usage transiently. Counts do not measure Codex development effort or billing.

## Label automation for the checkout demo
The workflow in .github/workflows/checkout.yml must be on the default branch for GitHub issue events. It checks out starter, which must remain trusted and writable only by trusted contributors. The repository owner triggers it by applying codex-fix to an open issue titled exactly:

    Checkout crashes at 100% discount [amount=500]

Use a positive whole amount up to 1000000. The title selects a reviewed demo, the body is ignored, and no Gemini key is needed. Docker verifies the rule patch before publication. Allow GitHub Actions to create pull requests in repository settings if permitted. Expect a draft targeting starter on proofline/issue-N. Never merge demo fixes. Existing issue branches are skipped. If a push succeeds but draft creation fails, open a draft from the existing branch manually.

Before activation, preview an existing labeled issue on a clean starter checkout with Docker mode enabled and gh authenticated. Replace 2 with its number.

    python -m app.automation 2

Only --publish enables remote changes from this command. PR #1 is not an issue.

## Compare repairs

From an activated project environment run `python benchmark.py`. The command tests checkout, expiry and leap day once each, writes JSON to stdout and exits unsuccessfully if a repair fails verification. It uses temporary history. [One Linux run](docs/local-results.json) verified all three locally with zero provider calls. Timings are single observations.

To compare both methods on the same Docker runner, build the image as described above, set `PROOFLINE_RUNNER=docker` and supply `GEMINI_API_KEY` privately. Run `python benchmark.py --gemini`. This sends bundled source and failure details to Google and consumes quota. Compare verification, seconds, calls and tokens per scenario. Missing usage is unknown. The comparison excludes custom rules and public issue text.

## Continuous integration

[CI](.github/workflows/ci.yml) runs on pushes and pull requests under Python 3.12 and 3.13. Each job runs the local suite, builds the Docker image and exercises both acceptance and rejection using simulated provider responses. Download JUnit reports under the run's Artifacts section.
