# Galway Planning Assistant: demo guide

A standalone prototype (`src/agent/`) that answers questions about Galway planning applications.
It does not use or change the main web app or its chat.

## How it answers
- **Application facts** (status, dates, type, address, appeal) come from the national DHLGH planning register: 22,816 Galway County and City applications.
- **Reasons for refusal and grant conditions** are quoted word for word from Galway County and City Council decision notices (decisions from 2026). Only notices whose item count matches the count the council states are used. Every answer names the document and links to the council's PDF.
- **Topic search** ("refusals about wastewater") uses Postgres full-text search over those checked reasons and conditions.
- **Time phrases**: an exact year ("2026") or month ("March"), or a relative/open/span phrase -- "last 4 months", "since September", "since 2026", "between March and June 2026". These are resolved to a concrete date range anchored to the most recent decision date actually in the data (not wall-clock "now"), and the answer always states the resolved range back to you (e.g. "Showing March 2026 to July 2026") so you know exactly what window was searched. A phrase that can't be resolved (e.g. an end month before the start month) gets an honest "I couldn't work out a date range" reply instead of silently searching everything.
- **Follow-ups**: a short reply like "what about its conditions?" or "and since 2025?" re-uses what you asked last time -- the specific application if you used a pronoun ("it", "that one"), or the decision/place/topic/date range if you continue with "and"/"what about" and don't restate your own. A genuinely new question (no continuation cue, or one that names its own scope) never inherits anything from the previous turn. The server itself is stateless; the browser resends the last answer's resolved filters with each new question, so this only works within one open page -- reloading the page starts fresh.
- When there is no checked text, it says so ("not in our records") and explains why: an older year, a scanned notice, an unconfirmed count, or no notice found at all.
- **Rules-only is the default and recommended mode.** The agent answers questions with deterministic rules and does not call an LLM unless you explicitly opt in. Ollama is an experimental opt-in (`AGENT_USE_OLLAMA=1`, `true`, or `yes`). When enabled, it only helps turn a free-form question into filters; it never writes reasons or conditions. It has known failure modes: it has hallucinated topic words that were not in the question, which is why it is off by default. See `docs/superpowers/plans/2026-12-03-llm-vs-rules-decision-brief.md` and `docs/superpowers/plans/2026-12-03-rules-only-parser-upgrade.md` for the full rationale.
- **Export**: any list/search/reasons-list answer has a "Download CSV" button under it that downloads *every* matching row (not just the on-screen preview of 8-10), using the exact scope shown on screen -- it never re-parses your question text, so the file always matches what you're looking at. A count-only answer (just a number) has no rows to export, so it has no button.
- **Statistics/breakdown**: a question using "statistics", "stats", "breakdown", or "summary" (as well as "how many"/"count"/"total") gets the usual count answer, plus a small bar chart under it when the breakdown has 2 or more non-zero categories (e.g. Refused/Granted with conditions/Granted). A single-number answer (e.g. a topic match count) has no chart, since one bar isn't useful.

## Start it (Windows PC used for the crawl)
1. Start Postgres if the PC was restarted:
   ```bash
   /e/AI_agentic/pg16/pgsql/bin/pg_ctl.exe -D /e/AI_agentic/pg16/data -l /e/AI_agentic/pg16/server.log -o "-p 5432 -c listen_addresses=localhost" start
   ```
2. Start the demo:
   ```bash
   .venv/Scripts/python scripts/run_agent_demo.py
   ```
3. Open http://localhost:8020

On another machine: load the data first (`scripts/ingest_dhlgh.py`, then `scripts/import_decision_data.py <export>`), then step 2.

## Suggested demo flow
| Ask | What it shows |
|---|---|
| Why was application 2660494 refused? | Facts card, both refusal reasons quoted in full, link to the council PDF |
| What conditions apply to 2661255? | 16 grant conditions, each with its "Reason" line |
| Refusals about wastewater in 2026 | Search across all checked refusal reasons, matches highlighted |
| Conditions about flooding in Oughterard | Topic + place filter |
| How many applications were refused in 2025? | Counts across the register |
| Refused applications in Clifden in 2026 | List; click a reference to open it |
| Why was 2361078 refused? | Honest limit: decided in 2024, so "not in our records" with the reason |
| application 2021 | Same reference in County and City: it asks which one |
| Refusals about wastewater in the last 4 months | Resolved to a concrete window anchored to the latest decision in the data; the answer states the exact range used |
| *(after asking about one application)* "what about its conditions?" | Follow-up badge; same application, now showing its conditions |
| Statistics for 2026 | Count answer plus a small bar chart (Refused/Granted with conditions/Granted) |
| *(after any list/search answer)* "Download CSV" button | Downloads every matching row, not just the shown preview |

## Limits to state plainly
- Reasons and conditions: Galway County and City, decisions in 2026 only. Not earlier years, not scanned notices.
- Applicant names are not in the data.
- The council has not yet been asked about reusing its notice text; confirm before offering this to customers.
- Follow-ups are client-side and in-memory only: they work across turns on one open page, but reloading the page, or asking from a fresh request with no `prior`, starts over with no memory of what was asked before.
- "Quarter" (Q1/Q2, etc.) and phrases combining two relative parts (e.g. "the last 2 months of 2025") are not yet understood as a range; they fall back to the plain word-level parsing and may not narrow the query the way you'd expect.

## How to test (reviewers)
1. **Data:** follow steps 1–3 of `docs/superpowers/handoff/2026-11-18-phase3-testing-guide.md`: setup, `scripts/ingest_dhlgh.py`, then import the v2 export file.
2. **Tests:** these need the database but no real notice text; they seed made-up applications.
   ```bash
   pytest -q tests/unit/agent tests/integration/test_agent.py
   ```
   They cover:
   - question parsing (references, years, months, places, topics, "may" as a verb);
   - relative/open/span date phrases ("last N days/weeks/months/years", "since <month/year>", "between X and Y") and their resolution to concrete dates, anchored to the latest decision_date in the data rather than wall-clock time;
   - a time phrase that can't be resolved (reversed months, etc.) returns an honest error instead of silently dropping the filter;
   - follow-up carry-over (a pronoun cue reuses the previous application; a continuation prefix reuses previous filters only when the new question doesn't state its own) and that an unrelated new question carries nothing over;
   - the optional Ollama step (filters validated; rules win);
   - verbatim reasons with their source;
   - only the latest validated document is used;
   - unvalidated text is never shown;
   - a reference in both councils asks which one;
   - topic search;
   - reasons listed by month;
   - CSV export (uncapped query paths for list/search/reasons-list scopes, comma/quote/newline escaping, empty-scope returns header only);
   - the count response shape the chart renders from (contract test; chart rendering itself is client-side JS in demo.html, not unit-testable).
3. **Run it:**
   ```bash
   python scripts/run_agent_demo.py
   ```
   Then open http://localhost:8020.
4. **Expected answers** (with the v2 export loaded and DHLGH data current to 10 Nov 2026):

   | Ask | Expected |
   |---|---|
   | Why was application 2660494 refused? | Refused 3 Nov 2026; 2 reasons quoted; source "Notification of Decision (document 2759004)" with a PDF link |
   | What conditions apply to 2661255? | Granted 10 Nov 2026; 16 conditions, each with its Reason line |
   | Refusals about wastewater in 2026 | 87 applications; best 8 shown with highlighted matches |
   | Conditions about flooding in Oughterard | 7 applications |
   | How many applications were refused in 2025? | 227, across County and City |
   | Reasons for applications refused in March in Galway County | March 2026 (says so); 22 refused, reasons for 21; collapsed rows that expand |
   | Why was 2361078 refused? | "Not in our records" because it was decided in 2024 |
   | application 2021 | Asks: County or City? |
   | City application 22179 | Facts shown; reasons shown if a 2026 decision notice was found and validated |

   Counts can drift slightly if your DHLGH load is newer than 10 Nov 2026.
5. **Optional Ollama (experimental, off by default):** the demo runs rules-only unless you opt in. To opt in, set `AGENT_USE_OLLAMA=1` (or `true` / `yes`), start Ollama with `llama3.1:8b` pulled, then restart the demo. The page footer shows "Question understanding: Ollama + rules" when Ollama is active, and "Question understanding: rules" when it is not (the default). Leave `AGENT_USE_OLLAMA` unset or set it to `0` to stay rules-only. See the decision brief and rules-only plan linked under "How it answers" for known failure modes.

**Not covered here:** the main web app and the parked chat are unchanged. This prototype runs on its own port.
