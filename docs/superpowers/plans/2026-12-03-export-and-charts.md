# Agent demo: spreadsheet export + stats charts

**Goal:** Two usability features requested after live-testing the demo (2026-12-03):
1. Let the user download a list-type answer (e.g. "46 applications refused last month") as a
   CSV/Excel file instead of only scrolling a capped on-screen list.
2. Let the user ask for "statistics of last month" (or similar) and get a chart of
   refused/granted/conditional counts, not just numbers in a sentence.

**Status:** Not started. Written after fixing two follow-up bugs (`question.py` STOPWORDS gap,
`llm.py` authority-override bug) found while testing the City fetcher added 2026-12-02/03 — see
`docs/superpowers/plans/2026-12-01-agent-demo-followups.md` for that prior work, now complete.

**Architecture today:** `demo.html` → `POST /api/ask {question, prior?}` → `answer_question()` in
`agent.py`, which returns one of a fixed set of response `type`s (`application`, `count`, `search`,
`reasons_list`, `list`, `clarify`, `not_found`, `help`) — see `src/agent/agent.py`'s `_answer()`.
Every list-shaped type (`search`, `reasons_list`, `list`) is capped at `limit=8` or `10` in
`data.py` (`search_items`, `items_for_scope`, `list_applications`) for chat display; there is no
path today that returns the *full* matching set.

## Global constraints

- Keep the "facts from the DB only, no LLM-written data" rule intact — an export or chart is a
  different rendering of the same query results, never a new data source.
- No new runtime dependency unless unavoidable: CSV needs none (stdlib `csv`); Excel needs
  `openpyxl` (not currently a dependency — check before adding); charting should default to
  something that needs no new Python dependency (render as SVG/canvas client-side in `demo.html`
  from the JSON the server already returns, rather than a server-side image-generation library).
- The server stays stateless per the existing design (`demo_app.py`'s `Ask`/`prior` contract) —
  an export endpoint should take the same filters as the original question, not a session/result id.

## Part A — Export a list answer to CSV/Excel

**Problem:** `list`/`reasons_list`/`search` responses show at most 8-10 rows; a question like
"applications refused last month" (46 matches) only shows the 10 most recent, with no way to see
or save the rest. A user who wants the full set (e.g. to cross-check offline, or hand to a
colleague) currently can't get it.

**Design choice to make first:** CSV only vs. CSV + a real `.xlsx`. CSV needs nothing new and
opens in Excel/Sheets/Numbers fine; `.xlsx` needs `openpyxl` and buys formatting (column widths,
a header style) that a plain CSV doesn't have. Recommend starting with CSV — it's the 90% case —
and treating `.xlsx` as a fast-follow if the plain CSV turns out not to be enough (flag as an open
question below).

- [ ] Decide CSV-only vs. CSV + Excel for v1 (owner sign-off)
- [ ] Add an uncapped query path: `data.py` needs a way to fetch *all* matching rows for a given
      scope (authority, decision, place, year/month, date_from/date_to, topic), not just the
      capped preview — likely a `limit=None` branch on `list_applications`/`items_for_scope`, or a
      dedicated `export_rows()` that reuses the same `_filters()` WHERE-clause builder
- [ ] New endpoint in `demo_app.py`, e.g. `GET /api/export?question=...&format=csv` (or accept the
      same resolved-filter shape the UI already tracks via `prior`, to avoid re-parsing free text
      and risking a different interpretation than the one the user saw on screen) — reuses
      `parse_question`/`_answer`'s scope resolution, then calls the new uncapped query
- [ ] Decide what an export contains for each response type: `list`/`reasons_list` → one row per
      application (ref, authority, decision, decision_date, address, development_description,
      reason/condition text joined or one-row-per-item); `search` → matching applications with
      their snippet; a `count`-only answer has no rows to export (button should not appear)
- [ ] `demo.html`: a "Download CSV" button/link on any answer that has a `results` list, hitting
      the new endpoint with that answer's resolved scope
- [ ] Tests: `tests/unit/agent` or a new `tests/unit/agent/test_export.py` for the uncapped query
      and CSV formatting (headers, escaping commas/quotes in free-text fields like
      `development_description` and reason text); an integration test that an export for a known
      scope returns all matching rows, not just the capped preview count
- [ ] Update `docs/agent-demo.md` with the new capability and its limits (e.g. "export reflects
      the same scope as the answer — ask a narrower question for a smaller file")

**Review focus:** reason/condition text and addresses are free text from council PDFs and can
contain commas, quotes, or newlines — CSV generation must escape correctly (use stdlib `csv`
module's writer, never hand-rolled string joining) or a file opened in Excel will silently
misalign columns.

## Part B — Chart for stats questions

**Problem:** "statistics of last month" / "how many were refused, granted, conditional last
month" currently returns a `count` response with a `counts` dict (e.g.
`{"REFUSED": 46, "CONDITIONAL": 286, "UNCONDITIONAL": 5}`) rendered as plain text/numbers in
`demo.html`. The data for a chart is already there in every `count` response — nothing new needs
parsing or querying, only a different rendering.

- [ ] Confirm trigger wording: does "statistics", "breakdown", "stats", "summary" already map to
      `q.wants_count` today, or does `question.py` need new trigger words for this phrasing?
      (Quick check before implementation: these words aren't in the current `wants_count` cue list.)
- [ ] `demo.html`: when rendering a `count` response whose `counts` dict has more than one key,
      draw a simple bar or pie chart from it client-side (no new dependency — plain inline SVG, or
      a small embedded charting snippet, consistent with the no-new-backend-dependency constraint)
      alongside the existing text summary, not replacing it
- [ ] Decide whether this applies only to the decision-type breakdown (REFUSED/CONDITIONAL/
      UNCONDITIONAL) already in every `count` response, or also to a topic-count's single number
      (a single bar is not very useful — likely scope this to the multi-category case only)
- [ ] Tests: a lightweight check that the `count` response shape the chart renders from is
      unchanged (contract test, not a visual one — chart rendering itself is client-side JS, hard
      to unit test meaningfully without a browser harness)
- [ ] Update `docs/agent-demo.md`'s demo flow with a chart example

**Review focus:** this is purely a display change if scoped to the existing `counts` dict — the
risk is scope creep into "ask for a chart of refusal reasons by topic over time," which is a much
bigger feature (new aggregation queries, a time axis) that should get its own plan if wanted later.

## Open questions for the owner

- CSV-only for v1, or CSV + Excel together?
- Does export need auth/rate-limiting if this demo is ever exposed beyond localhost? (Out of
  scope for a local demo, but worth a one-line flag before this goes anywhere public.)
- Chart library choice: hand-rolled inline SVG (zero dependencies, more code to write) vs. a
  small pinned JS charting library loaded from a CDN (less code, but the demo currently has zero
  external script dependencies — confirm that's an acceptable tradeoff before adding one).
- Should the chart also appear for a `list`/`reasons_list` answer broken down by month (a
  time-series view), or is a single-snapshot breakdown (this month's refused/granted/conditional)
  enough for now? Recommend starting with the snapshot case only.
