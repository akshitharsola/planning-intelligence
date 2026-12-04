# Plan: onboard a second council and generalize the agent for multi-county routing

**Status:** Not started. This is a plan to review before building.

**Purpose of this document:** scope out what "multi-county" actually requires,
split across two architecturally different halves of the codebase, and give
a concrete, ordered path from "Galway only" to a real second council with a
Q&A layer that can speak about it — as the first real step toward the
longer-term PlanningGPT vision (multi-county, inheritance-style routing
across many councils).

## Why this matters now

Every feature built so far — decision reasons, the agent demo, the
rules-only parser upgrade — was built and tested against exactly one data
source: Galway (City + County). That's been the right call while proving
out the architecture, but it means "multi-county" has never actually been
exercised. Two different claims are easy to conflate here and shouldn't be:

1. "The ingestion architecture is multi-council-ready" — **true**, by
   design (see below).
2. "The platform supports multiple councils today" — **false**. The agent
   layer hardcodes Galway's two authorities as the only two that exist,
   and the market-derivation registry hardcodes Galway-specific functions.

This plan's job is to close that gap in the right order: get a second
council's data flowing first (exercises the already-built ingestion
scaffolding for real), then generalize the two Galway-only choke points,
so the actual "router pattern" design decision for PlanningGPT-style
routing is made against two real data sources instead of designed blind
against one.

## Current state (read before starting)

**Ingestion side — already generic, already has a skill for it.**
- `config/<county_slug>/<region_slug>.yaml` — per-council config (source
  entity, planning authority, parser family, source URL(s)/query params).
  See `config/galway/city.yaml` and `config/galway/county.yaml` for the
  two existing shapes (Galway County now uses a live ArcGIS Feature
  Service, not PDF scraping — see that file's own comments).
- `src/sources/<county_slug>/<region_slug>/` — a thin module implementing
  `src.sources.base.source.BaseSource` (`discover()`, `acquire()`).
- `src/parsers/<family>/<county_slug>_<region_slug>.py` — one of four
  parser families (`pdf_table_lines`, `pdf_table_text_fallback`,
  `docx_state_machine`, `pdf_ocr_pipeline`), each a reusable pattern.
- The `/onboard-council <county_slug> <region_slug>` skill
  (`.claude/skills/onboard-council/SKILL.md`) already automates steps
  2-5 of adding a new council: research the source, classify its parser
  family, scaffold config + source module, and dispatch `parser-dev` to
  build/test a parser against real sample files. Galway City and County
  were built directly during the platform's foundation pass, not through
  this skill — every council after them should go through it.

**Market-derivation registry — hardcoded, needs a manual step per council.**
`src/markets/registry.py` imports `is_galway_city`/`is_galway_county` from
`src/markets/galway/city.py`/`county.py` and calls them directly:
```python
def derive_market_entities(application) -> list[str]:
    entities: list[str] = []
    if is_galway_city(application.planning_authority):
        entities.append("GALWAY_CITY")
    if is_galway_county(application.planning_authority):
        entities.append("GALWAY_COUNTY")
    return entities
```
Every new council currently needs a hand-written function here and a new
`if` branch — the `/onboard-council` skill does not touch this file. (The
file's own docstring also notes metro/commuter-shed derivation is a
deliberate stub pending an earlier open design question — out of scope
for this plan, just flagging it's there.)

**Agent/Q&A layer — entirely Galway-specific, no county concept at all.**
- `src/agent/question.py:8-9`:
  ```python
  COUNTY = "Galway County Council"
  CITY = "Galway City Council"
  ```
  These are the *only* two authority values `parse_question()` can ever
  produce. There is no extractor that recognizes a county/council name
  from question text the way place, decision, date-range, etc. are
  already extracted (see the rules-only parser upgrade's span-masking
  work in `2026-12-03-rules-only-parser-upgrade.md` — the same extraction
  pattern applies directly here).
- `src/agent/agent.py` has Galway-specific copy hardcoded into nearly
  every response message: "Ask about a Galway planning application...",
  "in our Galway records", "exists in both Galway County Council and
  Galway City Council", "across Galway County and City councils",
  "(Galway County and City)", "Reasons and conditions cover Galway County
  and City decisions from 2026." — at minimum 8 distinct hardcoded
  strings across `_answer()` alone.
- `src/agent/llm.py:18`'s prompt (currently off by default per the
  rules-only upgrade, but still present as a documented opt-in) also
  says "You turn questions about Galway planning applications...".
- `src/agent/demo_app.py:24`: `FastAPI(title="Galway Planning Assistant
  (demo)")`.

None of this is a design flaw in what's been built — it's exactly what
you'd expect from a single-county prototype. The gap is real but narrow:
a second county is a lookup-table problem, not an architecture problem.

## What we are explicitly not doing, and why

**Designing the final "inheritance-style routing" architecture now.**
PlanningGPT's long-term vision (per project memory) is multi-county
routing with some inherited/shared behavior across councils. Designing
that architecture against a sample size of one (Galway) risks building
the wrong abstraction — every "is this Galway-specific or universal?"
question is unanswerable with one data point. This plan deliberately
defers that design decision to *after* Phase 1 lands a second real
council, so Phase 3's generalization is informed by two real authority
strings, two real data shapes, and two real sets of edge cases, not
speculation about what a third-to-Nth council might need.

**Picking the second council for you.** Which council is a project
decision (coverage priority, data quality, personal/business reasons),
not an engineering one. This plan is written to work for whichever
county/region you choose when you pick up Phase 1.

**Rewriting the DB schema or ingestion pipeline's core.** The DHLGH
national-source integration and the existing `applications`/decision-item
tables are already council-agnostic (they key off `planning_authority`
as a plain string, not a Galway-specific enum) — no schema change is
anticipated by this plan. If Phase 1's chosen council's parser work
surfaces a genuine schema gap, that becomes its own small plan, not
scope creep into this one.

## Phase 1 — Onboard one real second council

- Pick a county/region (your call when you start this).
- Run `/onboard-council <county_slug> <region_slug>`.
- Review the `source-onboarding` subagent's findings in
  `docs/source-inventory.md` — spot-check its cadence/format
  determination against the live site before trusting it.
- Review `parser-dev`'s scaffolded parser and its test against real
  sample files (row count, column mapping correctness).
- Add the new council's entry to `src/markets/registry.py` by hand (this
  skill doesn't automate that file — see "Current state" above). If the
  new council doesn't map to an existing market entity, that's a design
  question for `src/markets/registry.py`'s own docstring to flag, not
  something to force into GALWAY_CITY/GALWAY_COUNTY.
- Run the new parser's unit test and a real (small, bounded) ingestion
  run against the live source; confirm rows land in the DB with the
  correct `planning_authority` value.
- Acceptance bar: a second council's applications are queryable in the
  DB via the same `data.py` functions the agent demo already uses
  (`find_applications`, `list_applications`, etc.) — i.e., don't write
  new query functions for the new council; if the existing ones don't
  work for it, that's a bug in this plan's assumption, surface it before
  continuing to Phase 2.

## Phase 2 — Generalize `src/markets/registry.py`

- Replace the hardcoded `is_galway_city`/`is_galway_county` dispatch with
  a lookup driven by the per-council config files already scaffolded in
  Phase 1 (and the two existing Galway configs) — e.g. each
  `config/<county>/<region>.yaml` gains a `market_entity:` key, and
  `derive_market_entities()` becomes a generic lookup by
  `planning_authority` against a registry built from all config files,
  rather than a chain of named function calls.
- Keep `src/markets/galway/city.py`/`county.py`'s existing logic working
  unchanged for the two Galway entries (don't risk regressing current
  behavior to generalize) — this is a refactor of the dispatch mechanism,
  not of Galway's own market-membership rules.
- Add a unit test asserting the new council from Phase 1 resolves to its
  correct market entity, and that both existing Galway entries still do.

## Phase 3 — Generalize the agent layer

This is the real "multi-county" work, and it's the biggest phase.

1. **County/authority extraction in `question.py`.** Add an extractor
   (following the same span-masking pattern the rules-only parser
   upgrade just built — track its matched span, consume it before topic
   extraction runs) that recognizes a council/county name in question
   text and maps it to the correct `planning_authority` string, using a
   lookup built from the same per-council config data Phase 2's registry
   reads — not a second hardcoded `COUNTY`/`CITY` pair. "Galway
   County"/"Galway City" keep working exactly as today; the new
   council's name(s) become recognized the same way.
2. **Replace the two module-level constants.** `COUNTY`/`CITY` in
   `question.py:8-9` become either derived from config at import time, or
   replaced by a small lookup function — whichever keeps `parse_question`
   callers (there's more than one in `agent.py`) working without a
   signature change. Check `_apply_prior`'s and `agent.py`'s uses of
   `COUNTY` directly (not just via `q.authority`) before deciding the
   replacement shape.
3. **De-Galway-ify `agent.py`'s response strings.** Each hardcoded
   "Galway"/"Galway County and City" string identified in "Current
   state" above needs either (a) a neutral phrasing that works regardless
   of how many councils are configured ("in our records" instead of "in
   our Galway records"; "across all configured councils" instead of
   "across Galway County and City councils"), or (b) a dynamically built
   phrase listing whichever councils are actually configured. Prefer (a)
   where the distinction doesn't matter to the answer's correctness —
   simpler, and doesn't need to stay in sync with the config as councils
   are added.
4. **`EXAMPLES` and the demo's title/prompt text.** Decide whether
   `EXAMPLES` (`agent.py:16-24`) should grow a second-council example
   once Phase 1 lands real data for one, and whether
   `demo_app.py:24`'s title and `llm.py:18`'s prompt need the same
   neutral-phrasing treatment (`llm.py`'s prompt matters less since
   Ollama is off by default post-rules-only-upgrade, but keep it
   consistent if touching it is cheap).
5. **Regression tests.** Follow the same pattern the rules-only parser
   upgrade just established (`tests/unit/agent/test_question.py`'s golden
   tests, rephrasing tests, and `tests/unit/agent/test_miss_logging.py`'s
   isolation pattern): add tests asserting the new council's name is
   correctly recognized and resolves to the right `planning_authority`,
   and that a query scoped to the new council doesn't leak into or exclude
   Galway results incorrectly.

Acceptance bar for Phase 3: a question naming the new council by name
(e.g. "Refused applications in <new council> in 2026") returns results
scoped to that council, with no remaining hardcoded Galway-only string
blocking a correct answer about any configured council; all of
`tests/unit/agent/`'s existing 114 tests (as of the rules-only parser
upgrade, see `2026-12-03-rules-only-parser-upgrade.md`) continue to pass
unchanged for Galway-scoped questions.

## Phase 4 — Revisit the routing/inheritance design question

Only after Phase 1-3 land with two real, working councils: come back to
the PlanningGPT long-term vision question (multi-county, inheritance-style
routing) with real data in hand. At that point you'll actually know
things that are unknowable with one county alone — which parts of
`agent.py`'s logic are genuinely council-agnostic already (probably
most of it, since the DB layer never was Galway-specific) versus which
parts need real per-council variation (answer phrasing? available
decision-item kinds? date-range conventions?) — and the earlier
recommendation (a router pattern dispatching to per-council-aware
handling, rather than a trained model) can be reassessed as "still right"
or revised, against evidence instead of a sample of one.

This phase is deliberately left unscoped in detail — writing it now would
be designing against the same one-county blind spot this whole plan exists
to avoid.

## Rough effort estimate

Phase 1 is mostly automated (the `/onboard-council` skill does the
research/scaffolding/parser-draft legwork) but needs real human review of
the parser's correctness against live source data — budget for that
review, not just the automation's runtime. Phase 2 is a small, contained
refactor (one file, one new test). Phase 3 is the largest phase — it
touches two files (`question.py`, `agent.py`) across many small call
sites, more breadth than depth, similar in shape to the rules-only parser
upgrade's Phase 2/4 combined. Phase 4 is explicitly a future planning
session, not implementation work, once Phase 1-3's real data exists to
plan against.
