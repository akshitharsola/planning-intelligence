# Agent demo follow-ups: conversation memory + relative dates

**Goal:** Fix two gaps found while reviewing the standalone Q&A agent demo (`src/agent/`, PR #6): it cannot use anything asked in an earlier turn, and it silently drops relative/range time phrases ("last 4 months", "since March", "between March and June") instead of filtering by them.

**Status:** Not started. Data layer (County + City ingestion, decision-reasons extraction) was independently verified correct on 2026-12-01 and is not blocked by this work — see "Verified separately" below.

**Architecture today:** `demo.html` → `POST /api/ask {question}` → `answer_question(conn, question, interpret=ollama?)` in `agent.py`. `question.py` parses the raw string into a `ParsedQuestion` (regex-only); `llm.py` optionally fills gaps the regex left empty, validated against whitelists; `data.py` runs parameterized SQL. Every call is stateless — no id, no history, nothing persisted between requests.

**Tech stack:** Same as the rest of the demo — FastAPI, SQLAlchemy `text()` binds, pytest. No new dependencies expected for either feature.

## Global constraints

- Keep the existing "rules win, LLM only fills gaps, every LLM value re-validated" design (`llm.py: merge_llm_filters`). Do not let either feature route free text into SQL unparameterized.
- Keep answers verbatim from `decision_items`/`dhlgh_applications` rows — no feature here should let an LLM paraphrase or summarize stored reason/condition text.
- This is the standalone demo only (`src/agent/`). Do not touch the parked main-app chat (`src/web`, `src/services/chat_service.py`).
- `.githooks/pre-commit` runs `graphify update .` — commit `graphify-out/` changes alongside code changes as usual.

## Part A — Multi-turn follow-ups

**Problem (confirmed 2026-12-01):** `demo_app.py:ask()` takes only `body.question`; `demo.html`'s `fetch("/api/ask", ...)` sends only the current question text. Asking "Why was 2660494 refused?" then "what about its conditions?" re-parses the second question from scratch with no memory that "its" means 2660494.

**Design choice to make first:** server-side session state (a thread id, in-memory or a new small table) vs. client-side (browser resends the last N turns' extracted filters, not raw history, so the server stays stateless). Client-side is simpler for a single-process demo and avoids a new table; server-side scales better if this ever leaves "demo." Recommend client-side for now given the demo's scope — flag this as an open question for the owner before implementing.

- [ ] Decide client-side vs. server-side state (owner sign-off)
- [ ] Extend `Ask` request model (`demo_app.py`) to accept prior turn's resolved filters (e.g. last `ParsedQuestion.as_dict()` or last matched `application_ref`)
- [ ] Add pronoun/ellipsis resolution to `question.py` (or a new `followup.py`): recognize "it", "that one", "the conditions" referring back to the prior turn's single matched application, and bare continuations like "what about 2026?" that should keep the prior turn's topic/decision but swap the year
- [ ] Wire `demo.html` to track and resend the needed prior-turn state in each `fetch` call
- [ ] Tests: `tests/unit/agent/test_question.py` (or new file) for pronoun resolution rules; `tests/integration/test_agent.py` for a two-turn exchange end to end
- [ ] Update `docs/agent-demo.md`'s demo flow/testing sections with a follow-up example

**Review focus:** a follow-up must never silently carry over a *topic* filter the user didn't restate when they clearly moved to a new subject (e.g. "why was 2660494 refused?" → "how many were refused in Clifden?" is a new question, not a follow-up) — needs a clear rule for when prior-turn state applies vs. resets.

## Part B — Relative and range dates

**Problem (confirmed 2026-12-01):** `question.py`'s `STOPWORDS` set explicitly includes `last`, `month`, `months`, `since`, `during`, `between`, `year`, `years` — these are stripped as noise, not parsed. Only a single absolute 4-digit year (`YEAR_RE`) and a single absolute month name (`MONTH_RE`) are ever extracted. `ParsedQuestion.year`/`.month` are each one optional int; there is no date-range field anywhere in `question.py`, `agent.py`, or `data.py`.

**Confirmed failure mode:** "tell me about refusals for last 4 months" parses to `decision=REFUSED, year=None, month=None` — then `agent.py`'s reasons-list branch and `data._filters` apply *no date bound at all*, so the answer silently covers every refusal ever recorded (County + City) instead of a 4-month window. This is a correctness risk, not just a missing nice-to-have: the user can reasonably believe they're seeing a recent slice when they're seeing everything.

- [ ] Add range extraction to `question.py`: a new `ParsedQuestion.date_from` / `date_to` (or a single `(start, end)` tuple), populated by:
  - "last N months/weeks/days" (relative to "now" — define what "now" means given the data's real currency, e.g. latest `decision_date` in the DB, not wall-clock, since DHLGH data has its own lag)
  - "since <month>" / "since <year>" (open-ended range)
  - "between <month/year> and <month/year>"
  - Keep existing single-year/single-month behavior as a special case of the new range (a bare year becomes `date_from=Jan 1, date_to=Jan 1 next year`), so one code path serves both
- [ ] Update `data.py`'s `_filters()` to take a range instead of (or in addition to) `year`/`month`, and update every caller (`search_items`, `list_applications`, `count_by_decision`, `items_for_scope`, `latest_year_for_month`)
- [ ] Update `agent.py`'s `_scope()` message-building so the rendered answer states the actual resolved date range back to the user (important: this is the fix for the silent-no-filter failure — even if parsing a phrase imperfectly, the answer must say what window it actually used)
- [ ] If a time phrase is present but cannot be resolved to a concrete range, return a `not_found`/clarify-style response naming the problem, instead of silently dropping the filter (apply this defensively even during rollout of the above, as a stopgap for phrasings not yet covered)
- [ ] Tests: extend `tests/unit/agent/test_question.py` with range cases; extend `tests/integration/test_agent.py` to confirm a range question only returns matches inside the range (not the whole table)
- [ ] Update `docs/agent-demo.md` examples/limits section

**Review focus:** "last 4 months" anchored to wall-clock time will drift from what the data actually covers (DHLGH feed has its own lag, decision-reasons coverage is 2025-2026 only) — decide and document what "now" means for this feature before implementing, so an owner reviewing output isn't surprised by an empty or stale-looking range.

## Deferred — not part of this plan

- **Refresh County decision data to current.** Two steps: (1) DHLGH national register incremental pull (watermarked ArcGIS query, minutes) and (2) County decision-notice re-fetch with `--skip-known` for applications decided since the last run (2026-11-17). Estimated ~65 new applications / ~179 new documents / ~5 minutes of rate-limited fetch time as of 2026-12-01 (14-day gap). Explicitly postponed by the owner on 2026-12-01 — do later, independent of Parts A/B above.
- **2023+2024 County decision notices.** Explicitly skipped by the owner during Phase 3 (see `docs/superpowers/handoff/2026-11-04-decision-reasons-handoff.md`). Not scheduled.

## Verified separately (2026-12-01, not blocking this plan)

- Galway County: `decision_documents`/`decision_items` internally consistent across all 9,358 exported rows (0 `parsed_count` mismatches, 0 duplicate/gapped `item_no`, 0 validated docs with item count != target). One live document (ref `22/60522`, doc `2433143`) hash- and text-verified word for word against the council's current live PDF.
- Galway City: all 356 local Granted/Refused PDFs' extracted row counts match each PDF's own stated `Total: N` exactly; all 81 zero-row extractions confirmed genuinely zero (`Total: 0` printed in the source PDF, not a parser miss). One row (ref `25/60398`) manually verified field-by-field against the source PDF.

## Open questions for the owner

- Client-side vs. server-side conversation state for Part A.
- What "now" means for relative dates in Part B (wall-clock vs. latest ingested `decision_date`).
- Whether an unparseable time phrase should block the answer (clarify) or degrade to "no date filter" with an explicit warning in the response — current recommendation is to block/warn, never silently drop.
