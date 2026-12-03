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

**Status: Implemented.** Client-side state, per the recommendation below: `demo.html` tracks
`lastPrior` and resends it as `body.prior` on every turn except a fresh example-chip click;
`demo_app.py`'s `Ask.prior` / `PriorIn` accept it; `agent.answer_question` builds `next_prior` from
the resolved `ParsedQuestion` (or the matched application, if one was found) for the client to
resend next. `question.py` has `Prior`, `PRONOUN_CUE_RE`/`CONTINUATION_PREFIX_RE`,
`_apply_prior()` implementing the "this question's own reading always wins; prior only fills
gaps" rule, and `carried_ref`/`carried_filters` tracking. Covered by
`tests/integration/test_agent.py` (pronoun carry-over, unrelated-new-question reset, continuation
carry-over) and the Part B date-range follow-up test.

Two real bugs found and fixed while live-verifying this on 2026-12-03 (same pattern as Part B --
not caught by existing unit/integration tests, only visible driving real multi-turn sequences):
1. `_next_prior()` carried `q.decision` forward unconditionally. For a single-application turn,
   `q.decision` can be a transient item-selection artifact rather than a real filter -- "what
   about its conditions?" about a REFUSED application sets `q.decision="CONDITIONAL"` purely to
   pick which item kind to display (it has none, since it was refused), not because the user
   filtered by decision. That polluted `next_prior.decision`, so a later unrelated follow-up
   ("and what about 2025?") silently narrowed to "granted with conditions" results instead of
   answering the actual question asked. Fixed: `_next_prior()` drops `decision` entirely for a
   single-application turn.
2. `merge_llm_filters()`'s topic-word filter (added for Part B's bug) didn't also reject the
   question's own place name. "How many were refused in Clifden?" has `place="Clifden"` from the
   rules, but the LLM answered `topic: ["clifden"]` for the same "subject keywords" prompt field --
   accepted, that routed a plain place-filtered count into the reasons-text search branch,
   returning a false "0 matches" instead of the real count (44). Fixed by also excluding any word
   matching `q.place`/the LLM's own accepted place from the topic-word filter.

Both are regression-tested: `test_followup_about_a_refused_apps_conditions_does_not_pollute_later_scope`
(`tests/integration/test_agent.py`), `test_llm_merge_rejects_the_questions_own_place_as_topic`
(`tests/unit/agent/test_question.py`).

Live-verified beyond the automated tests: the plan's own named review-focus case -- "why was
2660494 refused?" followed by "how many were refused in Clifden?" is a new question, not a
follow-up -- holds correctly (`is_followup: False`, no stale ref carried).

**Problem (confirmed 2026-12-01):** `demo_app.py:ask()` takes only `body.question`; `demo.html`'s `fetch("/api/ask", ...)` sends only the current question text. Asking "Why was 2660494 refused?" then "what about its conditions?" re-parses the second question from scratch with no memory that "its" means 2660494.

**Design choice to make first:** server-side session state (a thread id, in-memory or a new small table) vs. client-side (browser resends the last N turns' extracted filters, not raw history, so the server stays stateless). Client-side is simpler for a single-process demo and avoids a new table; server-side scales better if this ever leaves "demo." Recommend client-side for now given the demo's scope — flag this as an open question for the owner before implementing.

- [x] Decide client-side vs. server-side state (owner sign-off) -- client-side, as recommended
- [x] Extend `Ask` request model (`demo_app.py`) to accept prior turn's resolved filters (`PriorIn`, built from the previous answer's `next_prior`)
- [x] Add pronoun/ellipsis resolution to `question.py`: `PRONOUN_CUE_RE`/`CONTINUATION_PREFIX_RE` + `_apply_prior()` recognize "it", "that one", continuation prefixes, keeping the prior turn's scope only when this question doesn't restate its own
- [x] Wire `demo.html` to track and resend the needed prior-turn state in each `fetch` call (`lastPrior`)
- [x] Tests: `tests/unit/agent/test_question.py` pronoun/continuation rules; `tests/integration/test_agent.py` two/three-turn exchanges end to end
- [ ] Update `docs/agent-demo.md`'s demo flow/testing sections with a follow-up example (next step)

**Review focus:** a follow-up must never silently carry over a *topic* filter the user didn't restate when they clearly moved to a new subject (e.g. "why was 2660494 refused?" → "how many were refused in Clifden?" is a new question, not a follow-up) — needs a clear rule for when prior-turn state applies vs. resets.

## Part B — Relative and range dates

**Status: Implemented.** `question.py` has `DateRangeRequest`/`resolve_date_range` covering
`last_n` (day/week/month/year), `since <month>`/`since <year>` (open-ended), and
`between <month> and <month>` (with optional years) — fully wired through `agent.py` (anchored
to `data.latest_decision_date()`, falling back to wall-clock) and `data.py`'s `_filters()`. The
resolved range is always stated back in the answer (`_format_range`), and an unresolvable phrase
returns a `not_found`-style clarify response rather than silently dropping the filter. Covered by
`tests/unit/agent/test_question.py` (all three kinds, carry-over, edge cases) and
`tests/integration/test_agent.py`.

Two real bugs found and fixed while live-verifying this on 2026-12-03 (not caught by the existing
unit tests, since both only show up once the Ollama interpreter is in the loop):
1. `merge_llm_filters()` let the LLM's "topic" output through unfiltered. The small local model
   (`qwen2.5:3b`), asked for "subject keywords," answered `["refused","recent","applications"]` for
   a plain count question with no real subject — those words then routed the question into the
   reasons-text search branch instead of a plain decision count, returning a false "0 matches."
   Fixed by rejecting any LLM-proposed topic word already in `question.py`'s `STOPWORDS`.
2. `STOPWORDS` was missing `week`/`weeks`/`day`/`days`/`past` — "how many granted in the last 2
   weeks?" picked up `topic_terms=["weeks"]` for the same reason. Added to `STOPWORDS`.

Both are regression-tested in `test_question.py`
(`test_llm_merge_rejects_decision_vocabulary_as_topic`, `test_time_unit_words_are_not_topics`).

**Problem (confirmed 2026-12-01):** `question.py`'s `STOPWORDS` set explicitly includes `last`, `month`, `months`, `since`, `during`, `between`, `year`, `years` — these are stripped as noise, not parsed. Only a single absolute 4-digit year (`YEAR_RE`) and a single absolute month name (`MONTH_RE`) are ever extracted. `ParsedQuestion.year`/`.month` are each one optional int; there is no date-range field anywhere in `question.py`, `agent.py`, or `data.py`.

**Confirmed failure mode:** "tell me about refusals for last 4 months" parses to `decision=REFUSED, year=None, month=None` — then `agent.py`'s reasons-list branch and `data._filters` apply *no date bound at all*, so the answer silently covers every refusal ever recorded (County + City) instead of a 4-month window. This is a correctness risk, not just a missing nice-to-have: the user can reasonably believe they're seeing a recent slice when they're seeing everything.

- [x] Add range extraction to `question.py`: `ParsedQuestion.date_from` / `date_to`, populated by:
  - "last N months/weeks/days" (relative to "now" — anchored to the latest `decision_date` in the DB, not wall-clock, since DHLGH data has its own lag)
  - "since <month>" / "since <year>" (open-ended range)
  - "between <month/year> and <month/year>"
  - Bare single-year/single-month behavior kept as-is, orthogonal to the new range fields
- [x] Update `data.py`'s `_filters()` to take `date_from`/`date_to` alongside `year`/`month`, and update every caller (`search_items`, `list_applications`, `count_by_decision`, `items_for_scope`)
- [x] Update `agent.py` so the rendered answer states the actual resolved date range back to the user (`_format_range`, `period_note`)
- [x] Unresolvable time phrase returns a `not_found`/clarify-style response naming the problem, instead of silently dropping the filter
- [x] Tests: `tests/unit/agent/test_question.py` range cases (all three kinds + carry-over + edge cases); `tests/integration/test_agent.py`
- [ ] Update `docs/agent-demo.md` examples/limits section (next step)

**Review focus:** "last 4 months" anchored to wall-clock time will drift from what the data actually covers (DHLGH feed has its own lag, decision-reasons coverage is 2025-2026 only) — decide and document what "now" means for this feature before implementing, so an owner reviewing output isn't surprised by an empty or stale-looking range.

## Deferred — not part of this plan

- **Refresh County decision data to current.** Two steps: (1) DHLGH national register incremental pull (watermarked ArcGIS query, minutes) and (2) County decision-notice re-fetch with `--skip-known` for applications decided since the last run (2026-11-17). Estimated ~65 new applications / ~179 new documents / ~5 minutes of rate-limited fetch time as of 2026-12-01 (14-day gap). Explicitly postponed by the owner on 2026-12-01 — do later, independent of Parts A/B above.
- **2023+2024 County decision notices.** Explicitly skipped by the owner during Phase 3 (see `docs/superpowers/handoff/2026-11-04-decision-reasons-handoff.md`). Not scheduled.

## Verified separately (2026-12-01, not blocking this plan)

- Galway County: `decision_documents`/`decision_items` internally consistent across all 9,358 exported rows (0 `parsed_count` mismatches, 0 duplicate/gapped `item_no`, 0 validated docs with item count != target). One live document (ref `22/60522`, doc `2433143`) hash- and text-verified word for word against the council's current live PDF.
- Galway City: all 356 local Granted/Refused PDFs' extracted row counts match each PDF's own stated `Total: N` exactly; all 81 zero-row extractions confirmed genuinely zero (`Total: 0` printed in the source PDF, not a parser miss). One row (ref `25/60398`) manually verified field-by-field against the source PDF.

## Open questions for the owner

- ~~Client-side vs. server-side conversation state for Part A~~ — resolved: client-side, implemented.
- ~~What "now" means for relative dates in Part B~~ — resolved: anchored to latest ingested `decision_date`, wall-clock fallback.
- ~~Whether an unparseable time phrase should block or degrade silently~~ — resolved: blocks with a clarify-style message, never silently drops.
