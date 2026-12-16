from fastapi import FastAPI
from pydantic import BaseModel, ConfigDict, Field

from app.triage import classify

app = FastAPI(title="Proofline", version="0.1.0")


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
