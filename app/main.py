from app.catalog import CATALOG
from pathlib import Path as FilePath
from fastapi.responses import FileResponse
import httpx
from fastapi import HTTPException, Path
from pydantic import ValidationError
from fastapi import FastAPI
from pydantic import BaseModel, ConfigDict, Field, StrictInt, StrictBool
from app.custom import infer

from app.triage import classify
from app.locator import locate
from app.analysis import diagnose
from app.reproduce import reproduce
from app.boundaries import run_boundary
from app.history import recent, record
from app.usage import track

app = FastAPI(title="Proofline", version="1.1.0")


class Issue(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")
    title: str = Field(min_length=1, max_length=200)
    body: str = Field(default="", max_length=10000)


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/triage")
def triage(issue: Issue):
    return {"title": issue.title, "category": classify(issue.title, issue.body)}


@app.get("/github/{owner}/{repo}/issues/{number}")
def github_issue(
    owner: str = Path(pattern=r"^[A-Za-z0-9-]{1,39}$"),
    repo: str = Path(pattern=r"^[A-Za-z0-9_.-]{1,100}$"),
    number: int = Path(gt=0),
):
    if repo in {".", ".."}:
        raise HTTPException(422, "Invalid repository")
    url = f"https://api.github.com/repos/{owner}/{repo}/issues/{number}"
    try:
        response = httpx.get(url, timeout=8)
        if response.status_code == 404:
            raise HTTPException(404, "Public issue unavailable")
        if response.status_code == 429 or response.headers.get("x-ratelimit-remaining") == "0" and response.status_code == 403:
            raise HTTPException(429, "GitHub rate limit reached")
        if response.status_code != 200:
            raise HTTPException(502, "GitHub request failed")
        data = response.json()
        if not isinstance(data, dict):
            raise ValueError
        if "pull_request" in data:
            raise HTTPException(422, "Choose an issue instead of a pull request")
        issue = Issue(title=data["title"], body=data.get("body") or "")
    except ValidationError:
        raise HTTPException(422, "Issue exceeds input limits or has invalid fields")
    except (httpx.HTTPError, ValueError, KeyError):
        raise HTTPException(502, "Unable to read GitHub issue")
    return {**triage(issue), "body": issue.body, "source": url}


@app.post("/locate")
def locate_issue(issue: Issue):
    """Find the innermost matching frame in Proofline's own app package."""
    return {**triage(issue), "location": locate(issue.body)}


@app.post("/analyze")
def analyze(issue: Issue):
    """Send title and body to Google Gemini. Remove confidential information first."""
    with track() as calls:
        return {**locate_issue(issue), **diagnose(issue.title, issue.body), "usage": calls}


class CheckoutCase(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    amount: int = Field(gt=0, le=1000000, examples=[500], description="Whole rupees")
    discount: int = Field(ge=0, le=100, examples=[100], description="Percentage")


@app.post("/reproduce")
def reproduce_checkout(case: CheckoutCase):
    """Run one generated regression test against the bundled checkout demo."""
    return reproduce(case.amount, case.discount)


@app.post("/repair")
def repair_checkout(case: CheckoutCase):
    """Propose a diff only after reproducing the demo crash and passing the checkout suite."""
    return record("checkout", False, lambda: reproduce(case.amount, case.discount, repair=True))


@app.post("/repair/ai")
def repair_ai(case: CheckoutCase):
    """Send the sample checkout source and reproduced failure to Gemini. Requires Docker."""
    return record("checkout", True, lambda: reproduce(case.amount, case.discount, repair=True, ai=True))


@app.get("/", include_in_schema=False)
def dashboard():
    return FileResponse(FilePath(__file__).with_name("dashboard.html"))


@app.post("/cases/{case}")
def repair_boundary(case: str, ai: bool = False):
    """Verify a reviewed scenario. AI mode sends sample details to Google."""
    if case not in CATALOG and case not in ("expiry", "calendar"):
        raise HTTPException(422, "Unknown scenario")
    return record(case, ai, lambda: run_boundary(case, ai))


@app.get("/history")
def history():
    """Return the last 100 repair attempts, newest first."""
    return recent()


class CustomRule(BaseModel):
    model_config = ConfigDict(extra="forbid")
    source: str = Field(max_length=500)
    checks: list[tuple[StrictInt, StrictBool]] = Field(min_length=2, max_length=50)


@app.post("/custom")
def repair_custom(rule: CustomRule):
    """Check a comparison against examples using a closed set of operators."""
    try:
        return infer(rule.source, rule.checks)
    except ValueError as exc:
        raise HTTPException(422, str(exc)) from exc


@app.get("/scenarios")
def scenarios():
    """Discover the additional fixtures served by /cases/{case}."""
    return [dict(id=key, title=item.title, group=item.group, description=item.description)
            for key, item in CATALOG.items()]
