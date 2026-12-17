"""Run the bundled examples with no external requests unless --gemini is set."""
import argparse
import json
import os
from tempfile import TemporaryDirectory
from pathlib import Path
from time import perf_counter

from fastapi.testclient import TestClient

from app.main import app
from app.catalog import CATALOG


def measure(client, ai, names):
    for name in names:
        start = perf_counter()
        if name == "checkout":
            response = client.post("/repair/ai" if ai else "/repair",
                                   json={"amount": 500, "discount": 100})
        else:
            response = client.post(f"/cases/{name}", params={"ai": ai})
        data = response.json()
        calls = data.get("usage")
        totals = [call["total"] for call in calls] if calls is not None else None
        yield dict(case=name, method="gemini" if ai else "rule",
                   seconds=round(perf_counter()-start, 3), http=response.status_code,
                   runner=data.get("runner"), model=data.get("model"),
                   verified=data.get("verified", False),
                   reproduced=data.get("reproduced"),
                   calls=len(calls) if calls is not None else None,
                   tokens=sum(totals) if totals is not None and None not in totals else None)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--gemini", action="store_true",
                        help="Also send sample code and test failures to Google using Gemini quota")
    base = ["checkout", "expiry", "calendar"]
    selection = parser.add_mutually_exclusive_group()
    selection.add_argument("--all", action="store_true", help="Include every catalog scenario")
    selection.add_argument("--case", choices=base + list(CATALOG), action="append")
    args = parser.parse_args()
    if args.all and args.gemini:
        parser.error("Select individual AI cases with --case to limit quota use.")
    names = base + list(CATALOG) if args.all else args.case or base
    if args.gemini and (not os.getenv("GEMINI_API_KEY") or os.getenv("PROOFLINE_RUNNER") != "docker"):
        parser.error("Set GEMINI_API_KEY and PROOFLINE_RUNNER=docker before comparing methods.")
    with TemporaryDirectory() as tmp, TestClient(app) as client:
        os.environ["PROOFLINE_DB"] = str(Path(tmp) / "benchmark.db")
        rows = list(measure(client, False, names))
        if args.gemini:
            rows.extend(measure(client, True, names))
        print(json.dumps(rows, indent=2))
        return int(any(not row["verified"] for row in rows))


if __name__ == "__main__":
    raise SystemExit(main())
