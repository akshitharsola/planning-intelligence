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

## Suggested next steps (not started)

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
