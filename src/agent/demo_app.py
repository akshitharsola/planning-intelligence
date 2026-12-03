"""Standalone demo web app for the planning Q&A agent (separate from src/web).

Run:  python scripts/run_agent_demo.py   then open http://localhost:8020
"""

import csv
import io
import os
from pathlib import Path
from typing import Optional

from fastapi import FastAPI
from fastapi.responses import HTMLResponse, StreamingResponse
from pydantic import BaseModel

from src.agent import data
from src.agent.agent import EXAMPLES, answer_question, export_rows
from src.agent.llm import make_ollama_interpreter, ollama_available
from src.agent.question import Prior
from src.core.db.session import engine

PAGE = Path(__file__).with_name("demo.html")

app = FastAPI(title="Galway Planning Assistant (demo)")

_use_llm = os.getenv("AGENT_USE_OLLAMA", "auto").lower()
_interpreter = None
if _use_llm in ("auto", "1", "true", "yes") and ollama_available():
    _interpreter = make_ollama_interpreter()


class PriorIn(BaseModel):
    """The previous turn's `next_prior`, resent as-is by the client. The server stays
    stateless -- no session id, no server-side store -- so a follow-up only works across
    the exact turns the browser actually resends; nothing is remembered otherwise."""
    ref: Optional[str] = None
    authority: Optional[str] = None
    decision: Optional[str] = None
    decisions: list[str] = []
    year: Optional[int] = None
    month: Optional[int] = None
    date_from: Optional[str] = None
    date_to: Optional[str] = None
    place: Optional[str] = None
    topic_terms: list[str] = []
    topic_groups: list[list[str]] = []


class Ask(BaseModel):
    question: str
    prior: Optional[PriorIn] = None


class Export(BaseModel):
    """Exports the SAME scope the client already has as that answer's `next_prior`, plus the
    answer's own `type` -- never re-parses the original question text, so the download always
    matches what was shown on screen (see docs/superpowers/plans/2026-12-03-export-and-charts.md
    Part A)."""
    scope: PriorIn
    response_type: str


@app.get("/", response_class=HTMLResponse)
def index() -> str:
    return PAGE.read_text(encoding="utf-8")


@app.get("/api/info")
def info() -> dict:
    with engine.connect() as conn:
        cov = data.coverage(conn)
    return {**cov, "examples": EXAMPLES, "llm": bool(_interpreter)}


@app.post("/api/ask")
def ask(body: Ask) -> dict:
    question = body.question.strip()[:300]
    prior = Prior(**body.prior.model_dump()) if body.prior else None
    with engine.connect() as conn:
        return answer_question(conn, question, interpret=_interpreter, prior=prior)


# One row shape per export kind (see agent.export_rows). Column order here is the CSV's
# column order -- fixed, rather than whatever keys happen to come back from the DB row dict,
# so the file is stable across queries and doesn't silently reorder if a query's SELECT changes.
_APPLICATION_COLUMNS = ["planning_authority", "application_ref", "decision", "decision_date",
                        "application_type", "site_address", "development_description", "has_reasons"]
_ITEM_COLUMNS = ["planning_authority", "application_ref", "decision", "decision_date", "site_address",
                 "development_description", "doc_type", "source_url", "item_no", "kind", "text", "reason_text"]


@app.post("/api/export")
def export(body: Export) -> StreamingResponse:
    scope = Prior(**body.scope.model_dump())
    with engine.connect() as conn:
        row_kind, rows = export_rows(conn, scope, body.response_type)
    columns = _ITEM_COLUMNS if row_kind == "items" else _APPLICATION_COLUMNS
    buf = io.StringIO()
    # csv.writer (stdlib), never hand-rolled string joining -- reason/condition text and
    # addresses are free text from council PDFs and can contain commas, quotes, or newlines;
    # anything else silently misaligns columns when the file is opened in Excel.
    writer = csv.writer(buf)
    writer.writerow(columns)
    for row in rows:
        writer.writerow([row.get(c, "") for c in columns])
    buf.seek(0)
    return StreamingResponse(
        iter([buf.getvalue()]), media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=planning-applications.csv"},
    )
