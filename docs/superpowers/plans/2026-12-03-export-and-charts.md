# Agent demo: spreadsheet export + stats charts

**Goal:** Two usability features requested after live-testing the demo (2026-12-03):
1. Let the user download a list-type answer (e.g. "46 applications refused last month") as a
   CSV/Excel file instead of only scrolling a capped on-screen list.
2. Let the user ask for "statistics of last month" (or similar) and get a chart of
   refused/granted/conditional counts, not just numbers in a sentence.

**Status:** Implemented 2026-12-03 (both parts). Owner confirmed all three open questions up
front: CSV-only for v1 (no `.xlsx`), hand-rolled inline SVG for the chart (no CDN dependency),
single-snapshot breakdown only (no time series) — see "Open questions" below, now answered.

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

- [x] Decide CSV-only vs. CSV + Excel for v1 (owner sign-off) — CSV only
- [x] Add an uncapped query path: `data.py`'s `list_applications`/`items_for_scope`/`search_items`
      all take `limit=None` now (returns every matching row instead of the capped preview),
      reusing the same `_filters()` WHERE-clause builder as before
- [x] New endpoint: `POST /api/export` in `demo_app.py` (POST, not GET-with-question, per the
      owner's decision — the resolved scope has a nested `topic_groups: list[list[str]]`, awkward
      as flat query params, and a GET with a re-parsed question risked disagreeing with what the
      user saw). Takes `{scope: <same shape as next_prior/prior>, response_type: <the answer's own
      "type">}` — never re-parses free text. `agent.export_rows()` dispatches to the matching
      uncapped query based on `response_type`.
- [x] Export contents: `list` → one row per application (ref, authority, decision, decision_date,
      address, development_description, has_reasons); `search`/`reasons_list` → one row per item
      (same application columns + doc_type/source_url/item_no/kind/text/reason_text); `count`-only
      answers get no button (`exportButton()` checks `r.total`, which is absent/0 on a count answer)
- [x] `demo.html`: a "Download CSV (N rows)" button on `list`/`search`/`reasons_list` answers,
      posting `{scope: r.next_prior, response_type: r.type}` to `/api/export` and triggering a
      blob download
- [x] Tests: `tests/integration/test_agent_export.py` — uncapped query parity with the capped
      preview, `export_rows()` for all three response types, CSV escaping (commas/quotes/newlines
      in address and development_description, verified via the real `/api/export` route with
      `fastapi.testclient.TestClient`), empty-scope returns header-only
- [x] Docs: `docs/agent-demo.md` updated ("How it answers", demo flow table, reviewer test
      coverage list)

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

- [x] Confirmed the gap and fixed it: "statistics", "stats", "breakdown", "summary" were not in
      `q.wants_count`'s trigger regex, and additionally leaked into `topic_terms` via `STOPWORDS`
      (same leak class as the week/day bug found in the followups plan) — both fixed in
      `question.py`
- [x] `demo.html`: `countChart()` draws a hand-rolled inline SVG bar chart from the `count`
      response's `counts` dict, rendered alongside the existing text summary (not replacing it),
      using the page's own `--refused`/`--granted` CSS variables so it matches both the light and
      dark themes already in the page
- [x] Scoped to the multi-category case only: `countChart()` returns nothing when fewer than 2
      non-zero categories are present (confirmed live: a topic-count's single number renders no
      chart)
- [x] Tests: `test_count_response_has_the_shape_the_chart_renders_from` in
      `tests/integration/test_agent.py` — contract test on the `counts` dict shape, not the SVG
      rendering itself
- [x] `docs/agent-demo.md` updated with a chart example in the demo flow table

**Review focus:** this is purely a display change if scoped to the existing `counts` dict — the
risk is scope creep into "ask for a chart of refusal reasons by topic over time," which is a much
bigger feature (new aggregation queries, a time axis) that should get its own plan if wanted later.

## Open questions for the owner

- ~~CSV-only for v1, or CSV + Excel together?~~ — resolved: CSV only.
- Does export need auth/rate-limiting if this demo is ever exposed beyond localhost? (Still out of
  scope for a local demo; worth a one-line flag before this goes anywhere public.)
- ~~Chart library choice~~ — resolved: hand-rolled inline SVG, zero new dependencies.
- ~~Should the chart also appear broken down by month (time-series)?~~ — resolved: single-snapshot
  breakdown only for now. A time-series view would need new aggregation queries and should get its
  own plan if wanted later (flagged as scope creep risk in this plan's own review-focus note).
