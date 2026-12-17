"""Bounded local metadata for dashboard repairs. Never persist reports or output."""
from contextlib import closing, contextmanager
import logging
import os
from pathlib import Path
import sqlite3
from time import perf_counter

from fastapi import HTTPException


@contextmanager
def database():
    default = Path(__file__).resolve().parents[1] / ".proofline.sqlite3"
    with closing(sqlite3.connect(os.getenv("PROOFLINE_DB", default))) as db, db:
        db.row_factory = sqlite3.Row
        db.execute("""CREATE TABLE IF NOT EXISTS runs (
            id INTEGER PRIMARY KEY, created TEXT DEFAULT CURRENT_TIMESTAMP,
            scenario TEXT, strategy TEXT, runner TEXT, model TEXT, status TEXT,
            elapsed_ms INTEGER, http_status INTEGER)""")
        yield db


def recent():
    try:
        with database() as db:
            return [dict(row) for row in db.execute("SELECT * FROM runs ORDER BY id DESC LIMIT 100")]
    except sqlite3.Error:
        raise HTTPException(503, "Local history unavailable") from None


def record(scenario, ai, operation):
    start = perf_counter()
    result = {}
    status, code = "error", 500
    try:
        result = operation()
        status = "verified" if result["verified"] else "rejected" if result["reproduced"] else "no_failure"
        code = 200
        return result
    except HTTPException as exc:
        code = exc.status_code
        raise
    finally:
        elapsed = round((perf_counter() - start) * 1000)
        try:
            with database() as db:
                db.execute("""INSERT INTO runs
                    (scenario,strategy,runner,model,status,elapsed_ms,http_status)
                    VALUES (?,?,?,?,?,?,?)""",
                    (scenario, "gemini" if ai else "rule", result.get("runner"),
                     result.get("model"), status, elapsed, code))
                db.execute("DELETE FROM runs WHERE id <= (SELECT max(id)-100 FROM runs)")
        except sqlite3.Error:
            logging.warning("Unable to save local run history")
