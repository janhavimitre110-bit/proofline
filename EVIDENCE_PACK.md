# Proofline · Codex evidence

## Live checkout demonstration

[Issue #2](https://github.com/janhavimitre110-bit/proofline/issues/2) reported a crash on a ₹500 order with a 100% discount. The [first run](https://github.com/janhavimitre110-bit/proofline/actions/runs/50055485114) succeeded but skipped the closed issue. Codex inspected the job log and identified the reason. The owner reopened the issue and reapplied `codex-fix`.

On the [second run](https://github.com/janhavimitre110-bit/proofline/actions/runs/50055841261), Docker ran three passing controls. The new test reproduced `ZeroDivisionError` at checkout.py line 8. A local rule assigned zero share when the total was zero. All four tests then passed. GitHub Actions opened [draft PR #3](https://github.com/janhavimitre110-bit/proofline/pull/3) against `starter` for human review. Leave it unmerged to preserve the demonstration.

## Lifecycle guide

These eight headings group the work for review. The entries below record results at each point in development.

| Stage | Decision and evidence |
| --- | --- |
| Understand | [Issue #2](https://github.com/janhavimitre110-bit/proofline/issues/2) illustrates the maintainer's question. Can a reviewer reproduce the reported failure and check the fix? |
| Plan | [Project instructions](AGENTS.md) require a failing test first and treat issue text as untrusted. |
| Build | [Traceback lookup](https://github.com/janhavimitre110-bit/proofline/commit/301fab1) uses Python syntax trees to identify a function without a model call. |
| Test | [Checkout controls](https://github.com/janhavimitre110-bit/proofline/commit/f700925) check that the repair preserves existing behavior. |
| Review | [Draft PR #1](https://github.com/janhavimitre110-bit/proofline/pull/1) shows the Gemini proposal and regression evidence available for human review. |
| Ship | [Setup instructions](README.md) cover running the local app. [Windows patch handling](https://github.com/janhavimitre110-bit/proofline/commit/ac8cfde) preserves line endings for Git. |
| Monitor | [Run history](https://github.com/janhavimitre110-bit/proofline/commit/53772c9) records provider calls and distinguishes missing token counts from zero. |
| Automate | [Workflow](.github/workflows/checkout.yml) limits publication to the owner-triggered checkout demo. [Review the bot's diff](https://github.com/janhavimitre110-bit/proofline/pull/3/files). |

Codex GPT-6 assisted development and inspected both live runs. The reasoning effort setting was unavailable. Gemini usage below measures application requests only. The automated checkout repair used no Gemini calls.

## Development log

### Build and test · 85baa37
Codex (GPT-6, reasoning setting unavailable) scaffolded FastAPI validation and a separate classification function for a hybrid build. The developer owns traceback recognition. No model calls occur in the API.

Cloud Python 3.12, python -m pytest -q — five passed and one expected failure. A Starlette warning flags future HTTP client compatibility. The traceback example still returns needs_review.

For the next entry capture the prompt, actual model and effort if visible, why selected, test output before and after, personal edits and commit ID.

### Classification and public issue import
Developer screenshot showed the traceback assertion failing. Codex verified 6 passing tests on 8e154c1. Added three category examples and five mocked GitHub responses. Before the route existed, four tests failed. After implementation, python -m pytest -q returned 14 passed with one deprecation warning. Live check of psf/requests issue 1 returned Cookie support? and needs_review. Codex GPT-6, effort unavailable. Classification uses local rules.

### Traceback lookup
Developer Swagger screenshot confirmed HTTP 200 for psf/requests issue 1. Codex GPT-6 (effort unavailable) used Python AST for local frame matching to avoid spending model calls on explicit line numbers. python -m pytest -q went from 6 failed and 14 passed to 20 passed with one warning. Synthetic paths cover Windows, relative paths and mismatched frames. Remote source lookup remains future work.

### Gemini analysis
Codex GPT-6, effort unavailable. Built an opt-in structured response endpoint, keeping local triage independent of provider availability. python -m pytest -q produced 9 failures and 20 passes before implementation, then 29 passes and one Starlette deprecation warning. Provider responses were mocked to avoid consuming quota or exposing keys. No live Gemini result or cost measured.

### Checkout reproduction
The developer's Swagger screenshot shows HTTP 200 from /analyze with gemini-3.1-flash-lite. The suggested cause was hypothetical. The report lacked a traceback and the classifier missed ZeroDivisionError. Codex GPT-6 (effort unavailable) added a classifier regression and a separate trusted demo with a zero-total allocation bug. The demo tests the failure pattern independently of Gemini.
Cloud python -m pytest -q moved from 4 failed and 29 passed to 33 passed with one deprecation warning. A 500 rupee basket failed at 100% off and passed at 25%. The reproduction uses no model calls. No patch has been verified.

### Checkout repair
The developer's screenshot showed a passing 25% control at 37,500 paise. Codex GPT-6 (effort unavailable) added tests before the route. Cloud python -m pytest -q went from 2 failed and 33 passed to 35 passed with one warning. A deterministic guard fixed the 100% crash in a temporary copy. The 25% case skipped repair. No model runs during this demo.

### Docker runner
The Windows Swagger screenshot showed 3 passing controls, one reproduced ZeroDivisionError and 4 passing tests after repair in local mode. Codex GPT-6 (effort unavailable) added two failing checks for unavailable Docker and invalid runner settings. Cloud python -m pytest -q passed 37 tests locally and 37 with PROOFLINE_RUNNER=docker using a built Linux runner. Both reported the Starlette test client warning. The rootless cloud daemon lacks cgroup support, so resource limits were requested but enforcement is unverified. Windows Docker Desktop remains untested.

### AI checkout proposal
The developer's Windows screenshot confirms Docker mode on /repair with three baseline passes, a reproduced ZeroDivisionError and four passes after the rule patch. Codex GPT-6 (effort unavailable) added /repair/ai and a zero-share assertion. A nonzero constant was rejected at syntax validation, so a second wrong expression was used to test rejection by pytest. Cloud python -m pytest -q passed 43 tests with two skipped locally and all 45 with PROOFLINE_RUNNER=docker. One Starlette warning remains. The AI tests mock the model response and use real Docker. Live Gemini patch generation remains unconfirmed.

### Live proposal and review
The developer's Windows Swagger screenshot for /repair/ai showed gemini-3.1-flash-lite returning a total > 0 guard. Docker reproduced division by zero and passed four checkout checks after repair. Codex GPT-6 (effort unavailable) added deterministic review and a draft CLI. Four review tests failed before implementation. Cloud python -m pytest -q passed 49 in Docker mode before a final local refusal test was added. The local run passed 48 with two Docker-only cases skipped. A fresh Docker rule repair applied to a separate clone and its exported regression passed. Draft publication has not been tested on GitHub.

### Windows draft preparation
Codex GPT-6 (effort unavailable) reproduced the Git apply error on Linux with CRLF input against an LF checkout. Sending normalized UTF-8 bytes preserved strict index matching. Both newline variants passed after the fix. Local python -m pytest -q reported 50 passed and 2 Docker-only skips. A simulated draft input with CRLF also applied to a disposable clone and its exported test passed. Native Windows confirmation pending.

### Published draft and repair dashboard
Verified [draft #1](https://github.com/janhavimitre110-bit/proofline/pull/1) against starter. The checkout and new regression from da69605 passed the isolated free-order test. The Windows publication produced garbled separators in the description. Future drafts send UTF-8 bytes to gh.
Codex GPT-6 (effort unavailable) added a FastAPI-served dashboard. The root route test initially failed. Headless Chromium with local rules confirmed the 100% case verified and the 25% case skipped repair at mobile width. No Gemini call was made during browser checks.

### Three dashboard scenarios
Developer screenshot confirmed a verified Gemini checkout run in the dashboard. Codex GPT-6 (effort unavailable) added token expiry and last-day validation. Three initial route tests failed. In Chromium all three local rule repairs showed three controls and four passing checks after repair. Cloud python -m pytest -q reported 55 passed and two Docker-only skips. Docker mode passed the four boundary tests including a simulated wrong operator. Live Gemini results for the two new examples remain unverified.

### GitHub issue dashboard
Developer screenshot confirms the Gemini Docker leap-day repair with four passing checks. Codex GPT-6 (effort unavailable) exposed the public issue body and added an editable preview. The new API test failed before implementation. Cloud python -m pytest -q passed 56 with two Docker-only skips and one warning. Chromium fetched psf/requests #1 live. A simulated analysis request confirmed that edited text was sent only after explicit selection. Live Gemini analysis from the new tab remains untested.

### History and issue review
Developer screenshot of psf/requests #1 showed Gemini inferring implementation details from a feature request. Codex GPT-6 (effort unavailable) added a feature request category, tailored prompt and SQLite summary storage. Two tests failed before implementation. Cloud python -m pytest -q passed 58 with two Docker-only skips and one warning. Chromium confirmed a verified local repair persisted across reload and the live issue classified as feature request. The revised Gemini response has not been verified live.

### Provider telemetry
Windows history showed four verified repairs and a checkout control with no failure. Codex GPT-6 (effort unavailable) added request-scoped counters and a nullable SQLite column. Three initial failures included the migration check. Cloud python -m pytest -q passed 61 with two Docker-only skips and one warning. Chromium showed a migrated row with missing usage, a local zero-call repair, and an expandable simulated Gemini count. Live provider counts remain unconfirmed.

### Label automation and live usage
Developer screenshot shows 355 checkout tokens and 255 leap-day tokens on two Gemini calls. The token expiry rule used zero. These are runtime counts only. Codex GPT-6 (effort unavailable) added an owner-label workflow using a fixed checkout rule to avoid sending issue text or secrets to a model. Five initial routing tests failed. Cloud pytest passed 67 with two Docker-only skips. Preview with a simulated labeled issue ran real Docker tests, reproduced division by zero and passed four checks after repair. This preview preceded the live runs documented above.

### Post-release improvements on starter

The audit identified a gap between public issue triage and three preselected repairs. Codex GPT-6 (effort unavailable) implemented a narrow user-defined rule editor. An exhaustive search over six operators makes ambiguity measurable without transmitting source. The developer's request was to improve the project across the audit findings. No historical reasoning settings were inferred.

- [CI fdb2a77](https://github.com/janhavimitre110-bit/proofline/commit/fdb2a77) ran the local tests and two Docker proposal checks on [both Python versions](https://github.com/janhavimitre110-bit/proofline/actions/runs/50060020392). Simulated responses exercise approval and rejection without quota.
- [Custom rules 5d176e0](https://github.com/janhavimitre110-bit/proofline/commit/5d176e0) began with 11 failing tests. A later negative test exposed acceptance of the reserved name `__debug__`. After correction, `python -m pytest -q` passed 81 tests with two Docker skips and one warning locally.
- Chromium checked the four dashboard views at widths 1440 and 375. Two examples left a tie. Adding 19 true selected the inclusive operator. The two browser downloads passed pytest together in a separate directory. The [walkthrough](docs/walkthrough.mp4) uses six captioned screenshots from this session.
- [Benchmark](docs/local-results.json) from `python benchmark.py` on Python 3.12 recorded three verified repairs, zero model calls. Live Gemini timing was outside this run. The earlier dashboard observations used different conditions and cannot establish relative speed.

### Scenario coverage and rejection tests

The request to expand coverage exposed a gap between the three bundled examples and user-defined comparisons. Codex GPT-6 (reasoning effort unavailable) introduced a reviewed catalog, searchable by requirement, and reused the existing temporary test runner. Each case has an intended patch plus an alternative that returns the regression's expected value for every input. Control tests must reject this shortcut.

Initial discovery returned HTTP 404 and the new median route failed. Exercising the full catalog caught differences in pytest failure formatting, an integer versus float median control, and CSV and JSON functions shadowing their modules. The final generated functions use a repair_ prefix.

- [Local run](docs/scenario-results.json) from `python benchmark.py --all` verified 43 of 43 examples with zero provider calls.
- [Docker sample](docs/docker-sample.json) from `python benchmark.py --case mean --case json --case casefold` with PROOFLINE_RUNNER=docker verified three of three. Runs overlapped other tests, so timings are unsuitable for speed comparisons.
- Chromium checked search, no results, verified CSV repair, history, checkout reset and a 375-pixel layout. The CSV module and suite downloaded into a separate directory passed four tests.
- Provider choices in rejection tests were simulated. No live Gemini quota was used. A verified result only covers the supplied examples. Draft publication remains limited to checkout.
- Local `python -m pytest -q` passed 164 tests with two Docker-only skips and one Starlette warning. All 40 constant proposals failed verification as intended.

### Live Gemini run · Quoted CSV

The developer ran **Quoted CSV** with **Gemini + Docker** on Windows. The dashboard screenshot showed three passing controls and one reproduced failure. Splitting on commas broke the quoted field in `"a,b",c`. Gemini selected the reviewed expression `next(csv.reader([x]))`, which preserves `a,b` as one field. All four checks passed in Docker. The dashboard reported 18.49 seconds for the entire run.

| Model | Input tokens | Output tokens | Thinking tokens | Reported total |
| --- | ---: | ---: | --- | ---: |
| gemini-3.1-flash-lite | 184 | 6 | Unavailable | 190 |

The developer transcribed the Usage tab for this single run. The dash means the provider did not report a thinking count. These figures describe Gemini usage inside Proofline. Codex development effort remains unmeasured. The [43-case benchmark](docs/scenario-results.json) used local rules.
