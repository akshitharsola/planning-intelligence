"""Optional Ollama step: turn a free-form question into search filters.

The model never writes answers. It only returns JSON filters, which are validated and
merged into the rules-based reading (rules win where they found something). If Ollama
is not running, the agent works the same without it.
"""

import json
import os
import re
from dataclasses import replace
from typing import Optional

import requests

from src.agent.question import COUNTY, CITY, STOPWORDS, TOPIC_SYNONYMS, ParsedQuestion

PROMPT = """You turn questions about Galway planning applications into JSON search filters.
Return ONLY a JSON object with these keys (use null when not mentioned):
  "decision": "REFUSED" or "CONDITIONAL" or null
  "year": a 4-digit year or null
  "place": a town or townland name or null
  "council": "county" or "city" or null
  "topic": up to 3 short keywords about the subject (e.g. ["wastewater"], ["road", "safety"]) or []
  "count": true if the user asks how many, else false
Question: {question}
JSON:"""


def ollama_available(base_url: Optional[str] = None, timeout: float = 1.5) -> bool:
    url = (base_url or os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")).rstrip("/")
    try:
        return requests.get(f"{url}/api/tags", timeout=timeout).ok
    except requests.RequestException:
        return False


def make_ollama_interpreter(base_url: Optional[str] = None, model: Optional[str] = None, timeout: float = 30.0,
                            post=requests.post):
    url = (base_url or os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")).rstrip("/")
    model = model or os.getenv("OLLAMA_MODEL", "llama3.1:8b")

    def interpret(question: str, q: ParsedQuestion) -> ParsedQuestion:
        resp = post(f"{url}/api/generate", json={
            "model": model, "prompt": PROMPT.format(question=question), "format": "json", "stream": False,
            "options": {"temperature": 0},
        }, timeout=timeout)
        resp.raise_for_status()
        out = json.loads(resp.json().get("response", "{}"))
        return merge_llm_filters(q, out)

    return interpret


def merge_llm_filters(q: ParsedQuestion, out: dict) -> ParsedQuestion:
    """Fill only what the rules left empty, and only with values that pass validation.

    A question that is itself a follow-up (carried_ref or carried_filters from a prior
    turn) never gets a council/place/decision/year/topic from the LLM: the rules already
    decided this question's scope is "whatever the prior turn had" -- an authority left
    None there means "both councils", not "unset, guess one" -- so the LLM filling it in
    from vague wording would silently narrow scope the rules+prior merge deliberately left
    open (e.g. "describe more in detail" after a both-councils count wrongly narrowing to
    one council the LLM hallucinated from context).
    """
    is_followup = q.carried_ref or bool(q.carried_filters)
    upd = {}
    dec = out.get("decision")
    if not q.decision and not is_followup and dec in ("REFUSED", "CONDITIONAL"):
        upd["decision"] = dec
    year = out.get("year")
    if not q.year and not is_followup and isinstance(year, int) and 2000 <= year <= 2035:
        upd["year"] = year
    place = out.get("place")
    if not q.place and not is_followup and isinstance(place, str) and re.fullmatch(r"[A-Za-zÁÉÍÓÚáéíóú'’ \-]{2,40}", place.strip()):
        upd["place"] = place.strip()
    council = out.get("council")
    if not q.authority and not is_followup and council in ("county", "city"):
        upd["authority"] = COUNTY if council == "county" else CITY
    topic = out.get("topic")
    if not q.topic_terms and isinstance(topic, list):
        # Reject words already covered by decision/count/noise vocabulary (STOPWORDS
        # includes "refused", "applications", "recent", etc.) -- a small local model asked
        # for "subject keywords" on a plain count/decision question with no real topic will
        # otherwise echo those words back as a fake topic, routing a plain count into the
        # reasons-text search branch instead (confirmed live: "how many refused in the last
        # 4 months?" -> topic ["refused","recent","applications"] -> wrong 0-result answer).
        # Also reject the question's own place name (confirmed live: "how many were refused
        # in Clifden?" -> topic ["clifden"] -> wrongly searched reason text for "clifden"
        # instead of a plain place-filtered count), since the rules already captured it as
        # q.place/upd["place"] -- it is not a second, independent subject to search text for.
        place_words = {w.lower() for w in (q.place or "").split()} | {w.lower() for w in (upd.get("place") or "").split()}
        # Also require the word to actually appear in the question's own text. The prompt's
        # own instructions give example topic words ("road", "safety", "wastewater") -- a small
        # local model asked for "subject keywords" on a question with no real topic at all can
        # echo one of ITS OWN PROMPT'S examples back as a fake topic rather than admit there is
        # none (confirmed live 2026-12-03: "Tell me all about refused and accepted application
        # for last 2 months!" -> topic ["wastewater","road","safety"], none of which the user
        # ever typed, wrongly routing a plain list request into a reasons-text search). A
        # genuine topic question is always quoting words the user actually wrote.
        text_words = set(re.findall(r"[a-z\-]+", q.text.lower()))
        words = [w.lower() for w in topic if isinstance(w, str) and re.fullmatch(r"[A-Za-z\-]{3,30}", w)
                 and w.lower() not in STOPWORDS and w.lower() not in place_words
                 and w.lower() in text_words][:3]
        if words:
            upd["topic_terms"] = words
            upd["topic_groups"] = [TOPIC_SYNONYMS.get(w, [w]) for w in words]
    if out.get("count") is True:
        upd["wants_count"] = True
    return replace(q, **upd) if upd else q
