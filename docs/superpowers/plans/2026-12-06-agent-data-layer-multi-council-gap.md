# Finding: the agent/Q&A layer can't see Clare's data, and the gap is deeper than one table

**Status:** Not started. Write-up of a gap discovered while running Clare
County's first real ingestion, for scoping next session.

## What happened

With Phases 1-3 of `2026-12-04-multi-county-onboarding-and-agent-generalization.md`
complete (Clare onboarded, market registry generalized, agent question-parsing
generalized — all independently verified), a real bounded ingestion was run
against Clare County's live weekly-list source: `scripts/ingest_clare_county.py
--max-files 3`. It worked correctly — 62 real rows (37 Received, 22 Granted,
3 Withdrawn) landed in Neon's `applications` table with correct
`planning_authority`, `site_county="Clare"`, and `source_system` values,
verified directly against the database.

Testing the live demo app immediately after with "How many applications were
granted in Clare in 2026?" returned **0 results**, even though the question
was parsed correctly (`authority="Clare County Council"` — Phase 3's work is
fine). The agent simply can't see the data that was just ingested.

## Root cause: three separate pipelines, not one

**1. Application records — two different tables, two different shapes.**

- Galway's data flows through the DHLGH national feed
  (`config/dhlgh/galway.yaml`, currently filtered to Galway City + County
  only) into `dhlgh_applications` (31 columns: rich on appeal tracking —
  `appeal_ref_number`, `appeal_status`, `appeal_decision`,
  `appeal_decision_date`, `fi_request_date`, `fi_received_date`,
  `withdrawn_date`, `grant_date`, `expiry_date`).
- Clare's data flows through its own weekly-list scraper
  (`scripts/ingest_clare_county.py`) into `applications` (30 columns: rich
  on applicant/location — `applicant_name`, `site_locality`, `site_county`,
  `market_entity`, `eircode` — but lacks most of the appeal-lifecycle
  columns above).
- `src/agent/data.py` — every query function the agent uses
  (`find_applications`, `list_applications`, `count_by_decision`,
  `items_for_scope`, `coverage`, `latest_decision_date`, etc.) — reads
  **only** from `dhlgh_applications`. `applications` is never queried by
  the agent today.

**2. Decision documents / reasons & conditions — a third, Galway-only pipeline.**

The agent's best feature (quoted refusal reasons and conditions, sourced
from the council's own decision notice PDF) comes from `decision_documents`
and `decision_items`, populated by `scripts/ingest_decision_documents.py` —
which is hardcoded to Galway's eplanning portal via
`src/sources/galway/city/decision_documents.py`'s `CityDocFetcher` and
`src/sources/galway/decision_documents.py`'s `CountyDocFetcher`. There is no
equivalent fetcher for Clare, and no source has been investigated for one.

Clare's weekly-list PDFs may or may not already contain enough detail to
answer "why was this refused" — this hasn't been checked. It's possible
Clare needs its own decision-documents source (another eplanning-style
portal), or it's possible the weekly-list data itself is sufficient and the
"reasons and conditions" feature needs a different shape for Clare than for
Galway. This is a real open question, not an oversight.

## Why this was deliberately not fixed on the spot

Mid-investigation, it became clear "make data.py query both tables" is
actually three separable decisions:

(a) How to unify `dhlgh_applications` and `applications` for basic lookups
    (counts, lists, status, dates) — the two schemas don't line up
    column-for-column, so this needs a deliberate mapping (e.g. a SQL view
    with explicit NULLs for columns a table lacks), not a quick `UNION ALL`.
(b) Whether Clare needs its own decision-documents pipeline, and if so what
    source that would be.
(c) Whether the "reasons and conditions" feature set even makes sense for
    Clare given its data shape, or whether a council without that pipeline
    should get a different (still honest, not broken) kind of answer.

Rushing (a) alone would leave Clare permanently answering as if it has no
reasons/conditions, which might be the right interim state — but that's a
product decision, not something to decide implicitly while heads-down in
`data.py`.

## What's safe right now

Nothing is at risk by leaving this unresolved. Clare's 62 ingested rows sit
harmlessly in `applications`, correctly isolated from Galway's
`dhlgh_applications` data (verified: `dhlgh_applications` count is still
exactly 22,971, unchanged). The agent simply doesn't know they exist yet —
it doesn't return wrong answers about Clare, it returns zero results, which
is honest (if unhelpful) rather than incorrect.

## Suggested next steps (superseded by the Phase 4 design below)

1. Decide (b)/(c) first — investigate whether Clare's planning-lists site
   (or ePlanning: `http://www.eplanning.ie/ClareCC/SearchListing/...`,
   already noted in `docs/source-inventory.md`'s Clare entry) has anything
   resembling Galway's decision-notice PDFs. This determines whether (a)'s
   view needs to carry a "has_reasons" concept for Clare at all.
2. Once (b)/(c) are answered, design the column mapping for (a) as an
   explicit SQL view (e.g. `all_applications`), and repoint `data.py`'s
   query functions at it instead of `dhlgh_applications` directly.
3. Re-run `scripts/ingest_clare_county.py` without `--max-files` once (a)-(c)
   are resolved, to bring in all of Clare's available history, not just the
   3-file bounded test.

---

## Phase 4 design: a frozen data contract, not another one-off patch

**Status: decided (2026-12-06), not yet implemented.** This replaces the
numbered steps above with a concrete, bounded design, written down so the
next county's onboarding is a checklist against a fixed contract instead of
a fresh architecture discussion.

### Why a "quick view" or "frontend county switch" were both rejected

- A per-county-aware frontend selector does not touch the actual bug. The
  bug is that `src/agent/data.py`'s query functions are hardcoded to read
  only `dhlgh_applications`. A frontend switch sitting on top of that
  backend still returns zero results for any county whose data isn't in
  that one table — it only *hides* the gap behind a UI choice.
- An ad-hoc `UNION ALL` view, kept "as needed" per new county/source, just
  relocates the hardcoding problem from `data.py` into the view definition,
  and has to be hand-updated every time a schema changes anywhere. With one
  county (Clare) this looked cheap; verified against the real schemas
  below, it is not a stable foundation for more counties.
- What actually causes the instability is the *absence of a frozen
  contract* for what the agent is guaranteed to be able to answer, for any
  county, regardless of source. Fix that once, and the schema-level
  question (view vs. unified table) becomes a mechanical implementation
  detail instead of something re-litigated per county.

### Why Galway uses `dhlgh_applications` while Clare uses `applications`

Verified via memory (DHLGH design decision, 2026-07-12) rather than
assumed: Galway was **not** always on DHLGH. It originally had its own
council-website scrapers (`GalwayCityScraper`, `GalwayCountyScraper`) —
the same pattern Clare uses today — writing into `applications`. DHLGH was
added later as a deliberate, additive **upgrade** for Galway only, because
it supplies things the old scraper couldn't: real site geometry (polygon +
ITM coordinates), native appeal-lifecycle fields, structured addresses, and
longer history (City back to 2012 vs ~2022). `data.py` was then pointed at
`dhlgh_applications` for Galway.

This means the real shape of the system is **two tiers, not two arbitrary
tables that will keep multiplying per county**:

- **Tier 1 (baseline, every county gets this):** own-site/own-PDF scraper
  → `applications`. Clare is here today; every new county starts here,
  regardless of how different its source format is — the per-county
  scraper/parser work (already generalized in Phases 1-3) absorbs that
  difference before it reaches the database.
- **Tier 2 (optional upgrade, per county, verified before adopting):**
  DHLGH national feed → `dhlgh_applications`, for any county where DHLGH's
  coverage turns out to be real and good enough (not assumed — checked).
  Galway is here today; other counties could be promoted here later, but
  only as a deliberate, verified decision, not automatically.

### The frozen data contract

Every county's data — whichever tier it's on — must expose exactly this
shape to the agent. This is the floor; a county that can't meet Part 1 is
not considered onboarded yet, not shipped in a partial state.

**Part 1 — Core fields (mandatory for every county, no exceptions).**
Verified against both tables' real schemas (`describe_table_schema`,
2026-12-06) — all 12 already exist, under matching or trivially mappable
names, in both `dhlgh_applications` and `applications` today:

| Field | Purpose |
|---|---|
| `planning_authority` | which council |
| `application_ref` | natural key half 1 |
| `site_address` | used by `place_exists`, search, display |
| `site_county` | county filter/display |
| `development_description` | search, display |
| `application_type` | "extension" phrasing, filtering |
| `planning_status_current` | "no decision yet" phrasing |
| `date_received` | received-date filtering |
| `decision` | REFUSED/CONDITIONAL/UNCONDITIONAL logic — core to almost every answer path in `agent.py` |
| `decision_date` | decision-date phrasing, year/month filters, `latest_decision_date`, `latest_year_for_month` |
| `decision_due_date` | due-date display where present |
| `official_detail_url` | link-out |
| `source_system` | provenance/display |

**Part 2 — Capability flags (mandatory, explicit booleans, never
inferred from which table a row happens to be in).**

- `has_appeal_tracking` — true only when the source genuinely reports
  appeal lifecycle (today: Galway/DHLGH rows only).
- `has_geometry` — true only when real site coordinates/polygon exist.
- `has_decision_reasons` — true only once a county has a working
  decision-documents pipeline feeding `decision_documents`/
  `decision_items` (today: Galway only; Clare is `false`, honestly,
  not a regression).

`data.py`/`agent.py` must check these flags before claiming a capability,
and must degrade honestly (e.g. `_why_missing`'s existing
"not in our records" style) rather than silently returning nothing or
guessing when a flag is false.

**Part 3 — Join-key stability guarantee (the piece that protects
refusal-reasons/conditions specifically).**

Verified directly in `src/agent/data.py`: `decision_items`/
`decision_documents` are joined purely on
`(planning_authority, application_ref)` — they do not care which
applications table a row originated from. **This key must remain stable,
unchanged, for every county, through any schema unification.** This is a
hard invariant, not an implementation detail, because it's what silently
carries the agent's best feature (quoted refusal reasons and conditions)
across any future migration without anyone having to remember to re-wire
it.

### Where Part 1 physically lives (mechanics, now bounded by the contract)

Either of these is acceptable, because both are now frozen to the same 12
fields + 3 flags + 1 stable join key, instead of growing organically:

- **Option A — one view** (`all_applications`) over the two existing
  tables, explicitly limited to Part 1 + Part 2, never allowed to grow a
  13th column without a conscious contract change. Lower risk short-term:
  does not touch the live 22,971 Galway rows at all.
- **Option B — one unified table** that every ingestion pipeline writes
  into going forward, with a one-time, carefully verified backfill of
  Galway's existing DHLGH rows. Cleaner long-term (one place, not two kept
  in sync), but the backfill is the single highest-risk step in this whole
  design — it touches live, demoed production data — and must not be
  rushed:
  1. Build the new table additively; old tables untouched.
  2. Backfill as a copy, verified by row-count match and spot-check.
  3. Run `data.py`'s query functions against **both** the old and new
     paths on the same real questions and diff the answers until they
     match exactly for Galway.
  4. Only then cut `data.py` over to the new table.
  5. Keep the old tables, read-only, as a rollback fallback for a real
     burn-in period — not deleted immediately.

Given this is Phase 4 of a project still onboarding its second county,
Option A (the view) is the pragmatic choice now; Option B becomes worth
its migration cost once county count or schema churn makes keeping a view
in sync more expensive than doing the one-time unification. Either way,
the contract above — not the mechanics — is what has to stay fixed.

### Mandatory verification gate before this is considered done

Before `data.py` is repointed at whichever Option is built:

1. **Refusal-reasons regression test (the thing this write-up exists to
   protect):** pick a known Galway application that was refused and has
   checked reasons today (e.g. one used in `agent.py`'s own
   `EXAMPLES`, such as application `2660494`). Query it through the old
   path and the new path; the returned reasons/conditions text must be
   byte-identical. This is the test that proves Part 3's join-key
   guarantee actually held through the change.
2. **Clare basic-answer test:** "How many applications were granted in
   Clare in 2026?" (the exact question that returned 0 before this fix)
   must return the real count, matching a direct SQL count against
   `applications` for Clare.
3. **Capability-flag honesty test:** a refusal-reasons question for a
   Clare application must return the honest "not in our records" /
   equivalent message (per `has_decision_reasons=false`), never a crash,
   never silence, never a wrong answer borrowed from the wrong table.
4. Full existing test suite still green, independently re-run (not just
   trusted from a report), per this project's standing verification
   discipline.

### Still explicitly open (unchanged from the original finding)

Whether Clare needs its own decision-documents pipeline (its own version
of `CityDocFetcher`/`CountyDocFetcher`), and what source that would be, is
still unresearched. The contract above makes this an explicit,
well-defined gap (`has_decision_reasons=false` for Clare, honestly
surfaced) rather than a silent one — but it is still a separate piece of
work, not solved by the data-contract fix.
