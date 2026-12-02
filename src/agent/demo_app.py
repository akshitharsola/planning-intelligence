"""Standalone demo web app for the planning Q&A agent (separate from src/web).

Run:  python scripts/run_agent_demo.py   then open http://localhost:8020
"""

import os
from pathlib import Path
from typing import Optional

from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from pydantic import BaseModel

from src.agent import data
from src.agent.agent import EXAMPLES, answer_question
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
