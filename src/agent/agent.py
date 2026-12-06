"""Planning Q&A agent: question -> structured, cited answer. Facts come only from the DB."""

import json
from datetime import date, datetime, timezone
from pathlib import Path
from typing import Callable, Optional

from sqlalchemy.engine import Connection

from src.agent import data
from src.agent.question import ParsedQuestion, Prior, parse_question, resolve_date_range

MISSES_LOG = Path(__file__).resolve().parents[2] / "logs" / "agent_misses.jsonl"

MONTH_NAMES = [None, "January", "February", "March", "April", "May", "June", "July", "August",
               "September", "October", "November", "December"]

NOT_IN_RECORDS = "The reasons for this decision are not in our records."

EXAMPLES = [
    "Why was application 2660494 refused?",
    "What conditions apply to 2661255?",
    "Status of application 2560749",
    "Refusals about wastewater in 2026",
    "Conditions about flooding in Oughterard",
    "How many applications were refused in 2025?",
    "Refused applications in Clifden in 2026",
    "Reasons for applications refused in March in Galway County",
]


def _log_miss(text: str) -> None:
    """Append-only record of a genuine parsing miss (the fallthrough `help` response, not the
    greeting/explicit-help one), so real misses can be reviewed later to decide whether more
    rules are needed. Demo-appropriate: a JSONL file, no new infra. Never let a logging failure
    (permissions, disk full, missing directory) break the actual answer."""
    try:
        MISSES_LOG.parent.mkdir(parents=True, exist_ok=True)
        line = json.dumps({"ts": datetime.now(timezone.utc).isoformat(), "question": text})
        with open(MISSES_LOG, "a", encoding="utf-8") as f:
            f.write(line + "\n")
    except OSError:
        pass  # logging is a side-channel, never the user-facing answer


def _fmt_date(v: Optional[str]) -> Optional[str]:
    if not v:
        return None
    d = date.fromisoformat(v[:10])
    return f"{d.day} {d.strftime('%b %Y')}"


def _decision_phrase(app: dict) -> str:
    dec, when = app.get("decision"), _fmt_date(app.get("decision_date"))
    if dec == "REFUSED":
        return f"Refused on {when}." if when else "Refused."
    if dec == "CONDITIONAL":
        # "CONDITIONAL" is also the filter value for a plain "granted" (see question.py's
        # GRANTED_RE handling) -- for a council whose source never records appeal/condition
        # detail (e.g. Clare's weekly PDF lists only say "Granted", not whether conditions were
        # attached), we genuinely don't know if conditions exist, so don't assert they do.
        if not app.get("has_decision_reasons") and not app.get("has_appeal_tracking"):
            return f"Granted on {when} (whether conditions apply is not recorded by this council's source)." if when \
                else "Granted (whether conditions apply is not recorded by this council's source)."
        return f"Granted with conditions on {when}." if when else "Granted with conditions."
    if dec == "UNCONDITIONAL":
        return f"Granted without conditions on {when}." if when else "Granted without conditions."
    status = (app.get("planning_status_current") or "").strip()
    return f"No decision recorded yet (status: {status.lower() or 'unknown'})."


def _why_missing(conn: Connection, app: dict) -> str:
    if not app.get("has_decision_reasons") and not app.get("has_appeal_tracking"):
        # This council's source (e.g. Clare's weekly PDF lists) does not publish a decision
        # notice at all -- there is no notice to look for, so the usual "not found on the
        # council's document page" framing would wrongly imply one should exist.
        return "This council's source does not publish the reasons or conditions for decisions."
    year = int(app["decision_date"][:4]) if app.get("decision_date") else None
    if year and year < 2026:
        return f"Reasons and conditions are only available for decisions made in 2026 (this one was decided in {year})."
    statuses = set(data.document_statuses(conn, app["planning_authority"], app["application_ref"]))
    if "needs_ocr" in statuses:
        return "The council's notice is a scanned image that we have not yet read."
    if "count_mismatch" in statuses:
        return "We could not confirm the full list against the count the council states, so we don't show it."
    if not statuses:
        return "No decision notice was found on the council's document page."
    return "We could not extract a checked list from the council's notice."


def _application_answer(conn: Connection, q: ParsedQuestion, app: dict) -> dict:
    ref, auth = app["application_ref"], app["planning_authority"]
    source, items = (None, [])
    if app.get("decision") in ("REFUSED", "CONDITIONAL"):
        source, items = data.decision_items(conn, auth, ref)

    lines = [f"Application {ref} ({auth}). {_decision_phrase(app)}"]
    note = None
    if app.get("decision") == "REFUSED":
        if items:
            lines.append(f"The council gave {len(items)} reason{'s' if len(items) != 1 else ''} for refusal, quoted below from its {source['doc_type']}.")
        else:
            lines.append(NOT_IN_RECORDS); note = _why_missing(conn, app)
    elif app.get("decision") == "CONDITIONAL":
        if q.wants_reasons and not q.wants_conditions and not (items and items[0]["kind"] == "refusal_reason"):
            lines.append("It was not refused, so there are no refusal reasons." + (" Its conditions are below." if items else ""))
        if items:
            if items[0]["kind"] == "refusal_reason":
                lines.append(f"Note: the national register records this as granted, but the council's {source['doc_type']} "
                             f"is a refusal{' of the extension' if 'EXTENSION' in (app.get('application_type') or '') else ''}. "
                             "The council's reason is quoted below.")
            else:
                lines.append(f"The permission carries {len(items)} condition{'s' if len(items) != 1 else ''}, quoted below from the council's {source['doc_type']}.")
        elif not app.get("has_decision_reasons") and not app.get("has_appeal_tracking"):
            pass  # _decision_phrase already said conditions aren't recorded; don't repeat it
        else:
            lines.append("The conditions for this decision are not in our records."); note = _why_missing(conn, app)
    elif app.get("decision") == "UNCONDITIONAL":
        lines.append("There are no conditions to show.")
    return {
        "type": "application",
        "message": " ".join(lines),
        "note": note,
        "application": app,
        "items": items,
        "source": source,
    }


def answer_question(conn: Connection, text: str,
                    interpret: Optional[Callable[[str, ParsedQuestion], ParsedQuestion]] = None,
                    prior: Optional[Prior] = None) -> dict:
    q = parse_question(text, prior=prior)
    if interpret and not q.refs and not q.is_help:
        try:
            q = interpret(text, q)
        except Exception:
            pass  # the rules-based reading stands
    result = _answer(conn, q)
    result["parsed"] = q.as_dict()
    result["question"] = text
    result["is_followup"] = q.carried_ref or bool(q.carried_filters)
    # What the client should resend as `prior` on the NEXT turn, so a chain of follow-ups
    # ("why was it refused?" -> "what about its conditions?" -> "and in 2025?") keeps working:
    # a single matched application carries its ref forward; any other answer carries its
    # resolved filters forward (never raw text, so nothing but validated fields round-trips).
    result["next_prior"] = _next_prior(q, result)
    return result


def _next_prior(q: ParsedQuestion, result: dict) -> dict:
    app = result.get("application")
    # For a single-application answer, q.decision may just reflect which kind of item the
    # user asked to see on THIS application ("its conditions?" sets q.decision="CONDITIONAL"
    # purely to pick refusal_reason vs. condition items), not a real decision filter. Carrying
    # that forward as a scope filter wrongly turned "and what about 2025?" after a refused
    # application's conditions follow-up into "applications granted with conditions in 2025"
    # (confirmed live 2026-12-03). Drop it entirely rather than resurrect it from the
    # application's own decision (which can be "UNCONDITIONAL"/"NO DECISION YET" -- not a
    # value q.decision or Prior.decision are meant to hold, since those only ever mean
    # REFUSED/CONDITIONAL for item-kind and list/count filtering elsewhere in this module).
    decision = None if app else q.decision
    decisions = [] if app else q.decisions
    next_prior = {
        "ref": app["application_ref"] if app else q.refs[0] if q.refs else None,
        "authority": app["planning_authority"] if app else q.authority,
        "decision": decision, "decisions": decisions, "year": q.year, "month": q.month,
        "date_from": q.date_from, "date_to": q.date_to,
        "place": q.place, "topic_terms": q.topic_terms, "topic_groups": q.topic_groups,
    }
    return next_prior


def _answer(conn: Connection, q: ParsedQuestion) -> dict:
    if q.is_help or not q.text:
        return {"type": "help", "message": "Ask about a planning application by its reference number, or search the councils' reasons and conditions by topic, place and year.", "suggestions": EXAMPLES}

    if q.place and not data.place_exists(conn, q.place):
        return {"type": "not_found", "message": f"I couldn't find any applications with \"{q.place}\" in the address.", "suggestions": EXAMPLES[:4]}

    if q.refs:
        ref = q.refs[0]
        apps = data.find_applications(conn, ref, q.authority)
        if not apps:
            where = f" in {q.authority}" if q.authority else ""
            return {"type": "not_found", "message": f"There is no application {ref}{where} in our records.", "suggestions": EXAMPLES[:3]}
        if len(apps) > 1:
            auths = list(dict.fromkeys(a["planning_authority"] for a in apps))
            if len(auths) == 2:
                which = f"both {auths[0]} and {auths[1]}"
            else:
                which = f"multiple councils ({', '.join(auths)})"
            return {
                "type": "clarify",
                "message": f"Reference {ref} exists in {which}. Which one do you mean?",
                "suggestions": [f"{auth} application {ref}" for auth in auths],
                "applications": apps,
            }
        return _application_answer(conn, q, apps[0])

    period_note = None
    if q.date_range_request:
        anchor = data.latest_decision_date(conn) or date.today()
        date_from, date_to, error = resolve_date_range(q.date_range_request, anchor)
        if error:
            return {
                "type": "not_found",
                "message": f"I couldn't work out a date range from \"{q.date_range_request.phrase}\" -- {error} "
                           "Try a specific year, a month name, or \"since 2026\".",
                "suggestions": EXAMPLES[:4],
            }
        q.date_from, q.date_to = date_from, date_to
        period_note = f"Showing {_format_range(date_from, date_to)}."
    elif q.month and not q.year:
        q.year = data.latest_year_for_month(conn, q.month, q.authority, q.decision, q.place)
        if q.year:
            period_note = f"No year was given, so this shows {MONTH_NAMES[q.month]} {q.year}, the most recent {MONTH_NAMES[q.month]} in the data."

    kind = None
    if q.decision == "REFUSED":
        kind = "refusal_reason"
    elif q.decision == "CONDITIONAL" or q.wants_conditions:
        kind = "condition"

    if q.wants_count:
        if q.topic_terms:
            total, _ = data.search_items(conn, q.topic_groups, q.authority, q.year, q.decision, q.place, kind, limit=1,
                                         month=q.month, date_from=q.date_from, date_to=q.date_to)
            what = {"refusal_reason": "refused applications", "condition": "granted applications"}.get(kind, "applications")
            return {"type": "count", "message": f"{total} {what} have a {'reason' if kind == 'refusal_reason' else 'reason or condition'} mentioning \"{' '.join(q.topic_terms)}\"{_scope(q)}.",
                    "note": "Counted from checked reasons and conditions (2026).", "counts": {"matching applications": total}}
        counts = data.count_by_decision(conn, q.authority, q.year, q.place, month=q.month, date_from=q.date_from, date_to=q.date_to)
        where = "" if q.authority else " across all councils"
        if q.decisions:
            n = sum(counts.get(d, 0) for d in q.decisions)
            return {"type": "count", "message": f"{n:,} applications were refused or granted{_scope(q)}{where}.", "counts": counts, "note": period_note}
        if q.decision:
            n = counts.get(q.decision, 0)
            label = {"REFUSED": "refused", "CONDITIONAL": "granted with conditions"}[q.decision]
            return {"type": "count", "message": f"{n:,} applications were {label}{_scope(q)}{where}.", "counts": counts, "note": period_note}
        return {"type": "count", "message": f"{sum(counts.values()):,} applications{_scope(q)}{where}.", "counts": counts, "note": period_note}

    if q.topic_terms:
        total, results = data.search_items(conn, q.topic_groups, q.authority, q.year, q.decision, q.place, kind,
                                            month=q.month, date_from=q.date_from, date_to=q.date_to)
        if not total:
            return {"type": "search", "message": f"No checked reasons or conditions mention \"{' '.join(q.topic_terms)}\"{_scope(q)}.",
                    "note": period_note or "Reasons and conditions cover checked council decisions from 2026.", "results": [], "total": 0}
        shown = min(total, len(results))
        return {"type": "search", "message": f"{total} application{'s' if total != 1 else ''} with a matching {'refusal reason' if kind == 'refusal_reason' else 'condition' if kind == 'condition' else 'reason or condition'}{_scope(q)}. Showing the {shown} best matches.",
                "results": results, "total": total, "note": period_note}

    if q.asks_item_text and (q.decision or q.year or q.month or q.place or q.date_from or q.date_to):
        total, with_text, rows = data.items_for_scope(conn, q.authority, q.year, q.decision, q.place, q.month,
                                                       date_from=q.date_from, date_to=q.date_to)
        what = {"REFUSED": "reasons for refusal", "CONDITIONAL": "conditions"}.get(q.decision, "reasons and conditions")
        if not total:
            return {"type": "not_found", "message": f"No applications were decided{_scope(q)}.", "note": period_note, "suggestions": EXAMPLES[:4]}
        msg = f"{total:,} application{'s' if total != 1 else ''}{_scope(q)}{'' if q.authority else ' (all councils)'}. "
        if with_text:
            msg += (f"The council's {what} are available for {with_text:,} of them; "
                    f"the {len(rows)} most recent are shown below, quoted from the council's notices.")
        else:
            msg += f"None of them has checked {what} in our records."
        note = " ".join(n for n in [period_note, "Reasons and conditions cover checked council decisions from 2026." if with_text < total else None] if n)
        return {"type": "reasons_list", "message": msg, "note": note or None, "results": rows, "total": total}

    if q.decision or q.decisions or q.year or q.month or q.place or q.authority or q.date_from or q.date_to:
        total, rows = data.list_applications(conn, q.authority, q.year, q.decisions or q.decision, q.place, month=q.month,
                                             date_from=q.date_from, date_to=q.date_to)
        return {"type": "list", "message": f"{total:,} application{'s' if total != 1 else ''}{_scope(q)}{'' if q.authority else ' (all councils)'}. The most recent are listed below.", "note": period_note, "results": rows, "total": total}

    _log_miss(q.text)
    return {"type": "help", "message": "I couldn't tell what you're looking for. Try an application number, or a topic with a place or year.", "suggestions": EXAMPLES}


def export_rows(conn: Connection, scope: Prior, response_type: str) -> tuple[str, list[dict]]:
    """Every matching row for the given scope, for a CSV download -- never capped like the
    chat preview. `scope` is the SAME resolved-filter shape the client already tracks as
    `prior`/`next_prior` (never re-parsed free text), and `response_type` is the `type` field
    of the original chat answer ("list"/"search"/"reasons_list"), so export reuses exactly the
    scope the user saw on screen rather than risking a different interpretation.

    Returns (kind_of_rows, rows) where kind_of_rows is "applications" (one row per
    application: ref, authority, decision, date, address, description) or "items" (one row
    per reason/condition item, for search/reasons_list scopes where the point is the quoted
    text). A count-only answer has no rows to export -- the caller should not offer this
    endpoint for a "count"/"help"/"not_found"/"clarify"/"application" response type."""
    authority, place = scope.authority, scope.place
    decision = scope.decisions or scope.decision
    year, month = scope.year, scope.month
    date_from, date_to = scope.date_from, scope.date_to
    kind = None
    if decision == "REFUSED":
        kind = "refusal_reason"
    elif decision == "CONDITIONAL":
        kind = "condition"

    if response_type == "search" and scope.topic_groups:
        _, rows = data.search_items(conn, scope.topic_groups, authority, year, decision, place, kind,
                                     limit=None, month=month, date_from=date_from, date_to=date_to)
        return "items", rows

    if response_type == "reasons_list":
        _, _, apps = data.items_for_scope(conn, authority, year, decision, place, month,
                                           limit=None, date_from=date_from, date_to=date_to)
        rows = []
        for app in apps:
            if app["items"]:
                for item in app["items"]:
                    rows.append({**{k: v for k, v in app.items() if k != "items"}, **item})
            else:
                rows.append({**{k: v for k, v in app.items() if k != "items"}, "item_no": None, "kind": None, "text": None, "reason_text": None})
        return "items", rows

    _, rows = data.list_applications(conn, authority, year, decision, place, limit=None,
                                      month=month, date_from=date_from, date_to=date_to)
    return "applications", rows


def _format_range(date_from: Optional[str], date_to: Optional[str]) -> str:
    """Render a resolved (date_from, date_to) back to the user, so a relative or span phrase
    never silently narrows (or fails to narrow) the data without saying what window was used."""
    def fmt(d: str) -> str:
        y, m, day = d.split("-")
        return f"{MONTH_NAMES[int(m)]} {int(day)}, {y}" if day != "01" else f"{MONTH_NAMES[int(m)]} {y}"
    if date_from and date_to:
        return f"{fmt(date_from)} to {fmt(date_to)}"
    if date_from:
        return f"from {fmt(date_from)} onward"
    return f"up to {fmt(date_to)}"


def _scope(q: ParsedQuestion) -> str:
    parts = []
    if q.decisions and not q.wants_count and not q.topic_terms:
        parts.append("refused or granted")
    elif q.decision and not q.wants_count and not q.topic_terms:
        parts.append({"REFUSED": "refused", "CONDITIONAL": "granted with conditions"}[q.decision])
    if q.place:
        parts.append(f"in {q.place}")
    if q.date_from or q.date_to:
        parts.append(_format_range(q.date_from, q.date_to))
    elif q.month and q.year:
        parts.append(f"in {MONTH_NAMES[q.month]} {q.year}")
    elif q.month:
        parts.append(f"in {MONTH_NAMES[q.month]}")
    elif q.year:
        parts.append(f"in {q.year}")
    if q.authority:
        parts.append(f"({q.authority})")
    return (" " + " ".join(parts)) if parts else ""
