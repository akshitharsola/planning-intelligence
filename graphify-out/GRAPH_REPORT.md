# Graph Report - planning-intelligence  (2026-12-06)

## Corpus Check
- 233 files · ~160,386 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 15 file(s) not represented in the graph (top: (none) 9, .example 1, .ini 1)

## Summary
- 1660 nodes · 3808 edges · 137 communities (72 shown, 65 thin omitted)
- Extraction: 93% EXTRACTED · 7% INFERRED · 0% AMBIGUOUS · INFERRED: 267 edges (avg confidence: 0.92)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `5282e36c`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- test_matching_ladder.py
- chat_service.py
- sqlalchemy
- test_decision_reparse.py
- Ask Planning Intelligence Chat Feature
- File Structure
- DHLGH National Planning Dataset Design Spec
- BaseSource
- Base
- BaseModel
- test_chat_service.py
- build_enrichment_plan
- normalize_dhlgh_row
- pathlib
- test_decision_data_exchange.py
- DocLink
- DecisionDocument
- test_web_routes.py
- CountyDocFetcher
- DHLGH National Planning Dataset — New Independent Source Design
- Foundation Design — Planning-Intelligence Platform
- County Stack Hardening Implementation Plan
- test_cleanup_stale_raw_files.py
- parse_notice
- test_ingest_decision_documents.py
- parse_question
- LLM hallucinated application_type value applied as hard filter (bug)
- Knowledge Graph (graphify-out)
- Discovery: Galway County publishes data via public ArcGIS Feature Service
- Decision reasons & conditions: design (DRAFT for approval)
- Value Proposition
- Risks and Mitigation Register
- test_fetch_pdf_rejects_html
- derive_market_entities
- data.py
- pipelines/decision_documents.py
- Web Dashboard v1 — Design
- Structured Location Data: What We Actually Have, and How to Pitch It
- test_rate_limiter_spaces_requests
- Market Need and Sizing (TAM/SAM/SOM)
- pre-commit
- Ingestion CLI Design — Galway City & County
- Task 7: Live ArcGIS Incremental-Run Acceptance Gate
- test_agent.py
- CityDocFetcher
- ApplicationEvent SQLAlchemy model
- ingest_galway_city.py
- galway_city.py
- Weekly Scheduled Ingestion + City PDF Staging & Retention Plan
- metro.py
- No-Merge/No-Write-to-applications Constraint
- Rationale: separate DHLGHApplicationCreate schema, not reuse of ApplicationCreate
- planning-intelligence
- Rationale: mark file ingested only if every row succeeded (self-healing retry)
- Migration 0003: add search indexes
- scripts/ingest_galway_city.py (run_city_ingestion)
- BaseSource ABC
- FastAPI app (src.web.main)
- GET /applications/{planning_authority}/{application_ref} route
- GET / dashboard route
- _replace_param Jinja2 filter
- load_region_config
- Decision reasons: handoff (2026-11-04)
- agent.py
- question.py
- demo_app.py
- ingest_galway_county.py
- ingestion_state.py
- ingest_dhlgh.py
- Pointing your local setup at the shared (Neon) database
- session.py
- normalize_row
- GalwayCityScraper
- Galway Planning Assistant: demo guide
- DHLGHScraper
- test_clare_county_pdf_lines.py
- Shared database hosting (teammate access / going live)
- argparse
- Rationale: table rendered via partial so it can be swapped to HTMX/fetch later
- Rationale: charts are global, not filter-aware (v1 simplicity)
- Rationale: :path converter verified safe for slash-bearing application_ref
- Rationale: filter inputs are plain text, not dropdowns, in v1
- Rationale: only delete stale files confirmed ingested, never data loss
- normalize_county_row
- datetime
- ingest_decision_documents.py
- test_agent_applications_view_contract.py
- alembic
- backfill_galway_city_chunked.py
- DocFetcher
- ParsedQuestion
- .fetch_list
- Implementation plan: rules-only parser upgrade (deprecate Ollama as default)
- test_agent_export.py
- schemas/application_event.py
- pytest
- Decision brief: should the planning assistant keep using an LLM at all?
- ApplicationCreate
- galway/decision_documents.py
- Connecting to the shared Neon database

## God Nodes (most connected - your core abstractions)
1. `parse_question()` - 118 edges
2. `DecisionDocument` - 55 edges
3. `parse_notice()` - 40 edges
4. `normalize_row()` - 39 edges
5. `Application` - 37 edges
6. `DHLGHApplication` - 33 edges
7. `_answer()` - 32 edges
8. `load_region_config()` - 31 edges
9. `answer_question()` - 29 edges
10. `DecisionItem` - 29 edges

## Surprising Connections (you probably didn't know these)
- `Phase 6 — Instrument real misses (groundwork for any future Option B)` --references--> `_answer()`  [INFERRED]
  docs/superpowers/plans/2026-12-03-rules-only-parser-upgrade.md → src/agent/agent.py
- `Global Constraints` --references--> `decision_items()`  [INFERRED]
  docs/superpowers/plans/2026-11-04-decision-reasons.md → src/agent/data.py
- `Task 10: Red-team (Antigravity)` --references--> `decision_items()`  [INFERRED]
  docs/superpowers/plans/2026-11-04-decision-reasons.md → src/agent/data.py
- `Global constraints` --references--> `decision_items()`  [INFERRED]
  docs/superpowers/plans/2026-12-01-agent-demo-followups.md → src/agent/data.py
- `Verified separately (2026-12-01, not blocking this plan)` --references--> `decision_items()`  [INFERRED]
  docs/superpowers/plans/2026-12-01-agent-demo-followups.md → src/agent/data.py

## Import Cycles
- None detected.

## Hyperedges (group relationships)
- **DHLGH cross-source identity matching ladder components** — matching_ladder_design, normalize_application_ref_design, normalize_address_design, ladder_matchcandidate, dhlgh_validation_pass_results [EXTRACTED 0.85]
- **DHLGH enrichment backfill implementation chain** — enrichment_backfill_design_spec, enrichment_backfill_plan, enrich_from_dhlgh_build_plan, enrich_from_dhlgh_apply_plan, drop_conflicting_targets, enrichment_backfill_live_run_results [EXTRACTED 0.90]
- **Council onboarding pipeline (source-onboarding -> classification -> scaffolding -> parser-dev)** — claude_skills_onboard_council_skill, claude_agents_source_onboarding_agent, claude_agents_parser_dev_agent, onboard_council_parser_family_classification [EXTRACTED 0.90]

## Communities (137 total, 65 thin omitted)

### Community 0 - "test_matching_ladder.py"
Cohesion: 0.14
Nodes (34): NamedTuple, MatchCandidate, MatchResult, Session, Last-resort fuzzy rung (spec section 9): matches here are surfaced for manual…, run_ladder(), rung1_ref_match(), rung2_address_match() (+26 more)

### Community 1 - "chat_service.py"
Cohesion: 0.06
Nodes (69): Task 6: Add `eircode` as a search filter, Task 7: Teach the chat assistant to recognize Eircode questions, fastapi, fastapi_responses, fastapi_staticfiles, fastapi_templating, Request, get_by_natural_key() (+61 more)

### Community 2 - "sqlalchemy"
Cohesion: 0.16
Nodes (26): geoalchemy2_functions, main(), One-off backfill: populate applications.eircode for existing rows by re-running…, run_backfill(), apply_enrichment_plan(), Session, DHLGH enrichment backfill (spec docs/superpowers/specs/2026-07-28-dhlgh-…, build_validation_report() (+18 more)

### Community 3 - "test_decision_reparse.py"
Cohesion: 0.16
Nodes (20): main(), parse_args(), Re-parse stored decision documents with the current parser. Makes no network…, DocumentChange, _item_kind(), _new_items(), Session, Re-parse stored decision documents from their saved raw_text. No network… (+12 more)

### Community 4 - "Ask Planning Intelligence Chat Feature"
Cohesion: 0.05
Nodes (45): Task 1: Reject Blank/Missing file_number, Task 2: Unrecognized source_type Fallback (STATUS_UNRECOGNIZED), DHLGH Cross-Source Identity Matching Ladder Plan, Friend-Hosted Ollama (LAN), OLLAMA_BASE_URL Config Switch, Jetson AGX Orin Ollama Hosting, OLLAMA_HOST=0.0.0.0 Binding, "AI Chat Is a Small Thing" - DB/Backend Priority Concern (+37 more)

### Community 5 - "File Structure"
Cohesion: 0.17
Nodes (17): File Structure, Task 1: Fix and verify the Eircode extraction regex, Task 2: Add `eircode` to the schema and ORM model, Task 3: Database migration to add the `eircode` column, Task 4: Wire eircode extraction into the normalization pipeline, Task 5: Backfill eircode for existing rows, _extract_address(), _extract_area() (+9 more)

### Community 6 - "DHLGH National Planning Dataset Design Spec"
Cohesion: 0.07
Nodes (38): parser-dev Subagent, ApplicationCreate validation step, extract_planning_table interface signature, source-onboarding Subagent, docs/source-inventory.md entry, onboard-council Skill, DHLGH Galway source config, Galway City Council source config (+30 more)

### Community 10 - "test_chat_service.py"
Cohesion: 0.08
Nodes (45): 1. Set up, 2. Run the tests, 3. Load the shared data and check it, 4. Check the parser v2 fix, 5. Export round-trip (optional), 6. Small live run (optional, uses the network), Decision reasons Phase 3: how to test, What to decide while reviewing (+37 more)

### Community 11 - "build_enrichment_plan"
Cohesion: 0.32
Nodes (11): build_enrichment_plan(), _drop_conflicting_targets(), Distinct DHLGH rows can each independently resolve to the same applications…, FakeApplication, FakeDHLGH, _make_session_with_rows(), test_ambiguous_match_produces_no_planned_update(), test_match_with_non_null_site_address_produces_no_planned_update_for_that_field() (+3 more)

### Community 12 - "normalize_dhlgh_row"
Cohesion: 0.15
Nodes (22): _arcgis_date(), _clean_float(), _clean_str(), normalize_dhlgh_row(), DHLGH normalization maps the national ArcGIS Feature Service's `attributes`…, Converts an Esri JSON polygon (`{"rings": [[[x, y], ...], ...]}`) into EWKT…, DHLGH ArcGIS dates arrive as epoch milliseconds (unlike County's DD/MM/YYYY…, _rings_to_wkt() (+14 more)

### Community 13 - "pathlib"
Cohesion: 0.13
Nodes (17): ABC, bs4, logging, pathlib, requests, requests_adapters, BaseSource, Path (+9 more)

### Community 14 - "test_decision_data_exchange.py"
Cohesion: 0.11
Nodes (37): gzip, main(), parse_args(), Export decision_documents + decision_items to a gzipped JSONL file. Usage:…, main(), parse_args(), Import a decision-data export (gzipped JSONL) into the local database. Usage:…, _apply_fields() (+29 more)

### Community 15 - "DocLink"
Cohesion: 0.24
Nodes (15): Task 4: Ingest CLI, ingest_application(), Session, Fetch and ingest all decision notices for an application. Idempotent: skips…, DocLink, FakeCountyDocFetcher, read_spike_pdf(), test_changed_hash_updates_row_and_replaces_items() (+7 more)

### Community 16 - "DecisionDocument"
Cohesion: 0.28
Nodes (16): Task 2: Models and migration 0006, sqlalchemy_exc, DecisionDocument, DecisionItem, _add_items(), _cleanup(), cleanup_after_test(), fixture (+8 more)

### Community 17 - "test_web_routes.py"
Cohesion: 0.12
Nodes (6): Task 8: Surface eircode and address in the UI, fastapi_testclient, _cleanup_detail(), _seed_detail(), test_chat_post_returns_answer(), test_detail_page_shows_all_expected_fields()

### Community 18 - "CountyDocFetcher"
Cohesion: 0.14
Nodes (8): CountyDocFetcher, Any, Fetch the HTML document list page for an application ref. Raises ListFetchError…, Fetch PDF bytes for a DocLink. Returns None if body does not start with %PDF., Fetch condition count stated on ePlanning summary page., Polite fetcher for Galway County Council decision notices and ePlanning details., test_fetch_pdf_accepts_valid_pdf(), open()

### Community 19 - "DHLGH National Planning Dataset — New Independent Source Design"
Cohesion: 0.22
Nodes (9): Deterministic cross-source matching ladder (4 rungs), DHLGH National Planning Dataset — New Independent Source Design, normalize_address() canonical recipe, normalize_application_ref() helper, Rationale: DHLGH is additive, existing pipeline untouched, cheap to drop, Rationale: application_ref format varies unpredictably, no single transform rule, Risk: OBJECTID monotonicity is an unverified operational assumption, Application SQLAlchemy model (+1 more)

### Community 20 - "Foundation Design — Planning-Intelligence Platform"
Cohesion: 0.22
Nodes (9): Rationale: county-level grouping instead of flat authorities/ list, Rationale: PostgreSQL+PostGIS chosen over SQLite for real GIS queries, Rationale: raw downloads are a disposable buffer, not system of record, Foundation Design — Planning-Intelligence Platform, Planning-Intelligence Foundation Implementation Plan, /onboard-council skill, parser-dev subagent, source-onboarding subagent (+1 more)

### Community 21 - "County Stack Hardening Implementation Plan"
Cohesion: 0.33
Nodes (6): normalize_county_row coerces blank ApplicationNumber to empty string (bug), _derive_status silently defaults unrecognized decision to Received (bug), Missing indexes on filtered/sorted/ILIKE columns, County Stack Hardening Implementation Plan, Rationale: reject blank ApplicationNumber, natural key integrity, Rationale: fall into Unknown/Needs Review instead of silent Received

### Community 22 - "test_cleanup_stale_raw_files.py"
Cohesion: 0.31
Nodes (12): cleanup_stale_raw_files(), main(), _prune_empty_dirs(), Path, _make_file(), Path, test_deletes_ingested_file_older_than_30_days(), test_does_not_delete_file_younger_than_30_days() (+4 more)

### Community 23 - "parse_notice"
Cohesion: 0.06
Nodes (63): collections, csv, Decision Reasons & Conditions Implementation Plan, Global Constraints, Parallel tracks (Antigravity, separate prompts; none block Phases 0–4), Parked by the user (2026-11-04), Phase 0 — Extractor, Phase 1 — Storage (+55 more)

### Community 24 - "test_ingest_decision_documents.py"
Cohesion: 0.15
Nodes (27): ingest_authority(), date, Run decision document ingestion across eligible applications in an authority.…, ListFetchError, Exception, The document list page could not be fetched (timeouts, server errors).…, _cleanup(), cleanup_after_test() (+19 more)

### Community 25 - "parse_question"
Cohesion: 0.05
Nodes (85): parse_question(), Prior, date, What the client resends from the previous turn's answer, so the server stays…, Resolve a DateRangeRequest to (date_from, date_to, error). date_to is…, resolve_date_range(), parametrize, test_bare_conditions_word_still_triggers_wants_conditions() (+77 more)

### Community 26 - "LLM hallucinated application_type value applied as hard filter (bug)"
Cohesion: 0.50
Nodes (4): LLM hallucinated application_type value applied as hard filter (bug), Chat Search Filter Bugs Implementation Plan, q filter does not match application_ref (bug), Rationale: validate application_type in code, not prompt wording alone

### Community 27 - "Knowledge Graph (graphify-out)"
Cohesion: 0.67
Nodes (4): graphify Repo Rules, Knowledge Graph (graphify-out), Pre-commit Hook (.githooks/pre-commit), Two-Person Team Git Workflow

### Community 28 - "Discovery: Galway County publishes data via public ArcGIS Feature Service"
Cohesion: 0.50
Nodes (4): Discovery: Galway County publishes data via public ArcGIS Feature Service, Real end-to-end smoke test (City + County, live data), Next Steps handoff notes (2026-06-28), Rationale: ArcGIS feed is strictly better than the original PDF plan

### Community 29 - "Decision reasons & conditions: design (DRAFT for approval)"
Cohesion: 0.13
Nodes (14): Anti-goals, Calls I made (change any), `decision_documents` (one row per downloaded notice), `decision_items` (one row per condition or refusal reason), Decision reasons & conditions: design (DRAFT for approval), Evidence it works (spike, offline), Extraction job (scope for the plan), Goals (+6 more)

### Community 30 - "Value Proposition"
Cohesion: 0.67
Nodes (3): Competitive Landscape (EirePlan, Precedent.ai), User Personas (Regulatory Planner, Developer/Architect), Value Proposition

### Community 31 - "Risks and Mitigation Register"
Cohesion: 0.67
Nodes (3): Legal and Regulatory Considerations (GDPR), Metrics and KPIs, Risks and Mitigation Register

### Community 32 - "test_fetch_pdf_rejects_html"
Cohesion: 0.13
Nodes (7): Phase 2 — Fetch and ingest (dry run), Task 3: County document fetcher, Task 5: Live dry run on 100 applications, test_condition_count_regex(), open(), test_fetch_pdf_rejects_html(), open()

### Community 33 - "derive_market_entities"
Cohesion: 0.11
Nodes (22): Current state (read before starting), Phase 2 — Generalize `src/markets/registry.py`, Phase 4 — Revisit the routing/inheritance design question, Plan: onboard a second council and generalize the agent for multi-county routing, Rough effort estimate, What we are explicitly not doing, and why, Why this matters now, is_galway_city() (+14 more)

### Community 34 - "data.py"
Cohesion: 0.11
Nodes (39): Part B — Relative and range dates, Agent demo: spreadsheet export + stats charts, Open questions for the owner, Part A — Export a list answer to CSV/Excel, Phase 1 — Onboard one real second council, Root cause: three separate pipelines, not one, The frozen data contract, export_rows() (+31 more)

### Community 35 - "pipelines/decision_documents.py"
Cohesion: 0.15
Nodes (13): hashlib, random, get_stated_count(), Extract explicit condition/reason count stated on page 1 of County notices., extract_pdf_layout_text(), _ingest_one(), IngestResult, _log_progress() (+5 more)

### Community 36 - "Web Dashboard v1 — Design"
Cohesion: 0.67
Nodes (3): Rationale: prioritize credibility/provenance/speed over visual polish, Web Dashboard v1 — Design, Web Dashboard v1 Implementation Plan

### Community 37 - "Structured Location Data: What We Actually Have, and How to Pitch It"
Cohesion: 0.22
Nodes (8): 1. The Finding, in Plain Terms, 2. Current Coverage (Live Data, Verified), 3. Your Question: If We Have the Address, Why Can't We Convert It?, 4. What We Checked, and What It Costs, 5. Recommendation, 6. Vocabulary to Use From Now On, 7. The Pitch-Ready Paragraph, Structured Location Data: What We Actually Have, and How to Pitch It

### Community 43 - "test_agent.py"
Cohesion: 0.20
Nodes (25): Part B — Chart for stats questions, answer_question(), _app(), A refused Clare application (Tier 1, no decision-documents pipeline) must…, test_clare_refused_application_returns_honest_not_in_records_and_capability_flags(), _cleanup(), _doc(), _prior_from() (+17 more)

### Community 44 - "CityDocFetcher"
Cohesion: 0.06
Nodes (30): base64, http_cookiejar, CityDocFetcher, DocLink, _extract_viewstate_fields(), list_decision_docs(), ListFetchError, Any (+22 more)

### Community 46 - "ingest_galway_city.py"
Cohesion: 0.18
Nodes (14): main(), _match_source_type(), Galway City ingestion CLI: discover -> acquire -> parse -> normalize -> resolve…, Re-derive which pdf_patterns key matched this filename.…, run_city_ingestion(), extract_planning_table(), Path, Open a PDF and extract all table rows as a list of dicts keyed by column_map's… (+6 more)

### Community 47 - "galway_city.py"
Cohesion: 0.08
Nodes (40): pdfplumber, re, _find_matched_candidate(), Re-applies the same equality predicate the winning rung used, to recover which…, normalize_address(), normalize_address() — cross-source identity matching ladder rung 2 helper (spec…, normalize_application_ref(), normalize_application_ref() — cross-source identity matching ladder rung 1… (+32 more)

### Community 94 - "load_region_config"
Cohesion: 0.11
Nodes (18): functools, Market-entity derivation registry. Loads per-council market memberships from…, load_region_config(), Path, Load a `config/<county>/<region>.yaml` region config file., ClareCountyScraper, date, Path (+10 more)

### Community 95 - "Decision reasons: handoff (2026-11-04)"
Cohesion: 0.13
Nodes (14): Decision reasons: handoff (2026-11-04), How to test, Not in scope here (separate tracks), Open questions for the owner, Original Phase 3 brief (kept for reference; see Status and "Phase 3 results" for what was done), Parser v2 fix (2026-11-17, after the audit), Phase 2 live-run result (100 County apps, seed 42, local DB), Phase 3 results (County, local DB, numbers from SQL) (+6 more)

### Community 96 - "agent.py"
Cohesion: 0.09
Nodes (32): sqlalchemy_engine, _answer(), _application_answer(), _decision_phrase(), _fmt_date(), _format_range(), _log_miss(), Connection (+24 more)

### Community 97 - "question.py"
Cohesion: 0.15
Nodes (14): Pattern, _add_months(), DateRangeRequest, _extract_authority(), _extract_date_range_request(), _load_authority_patterns(), _mask(), Path (+6 more)

### Community 98 - "demo_app.py"
Cohesion: 0.10
Nodes (20): Global constraints, io, json, Ask, Export, index(), info(), PriorIn (+12 more)

### Community 99 - "ingest_galway_county.py"
Cohesion: 0.28
Nodes (11): main(), Galway County ingestion CLI: discover -> normalize -> resolve -> publish…, run_county_ingestion(), _cleanup(), _fake_records(), A mid-batch failure (OBJECTID 3002) must not block 3003 (a later, successful…, test_dry_run_does_not_write_to_db_or_set_watermark(), test_first_run_ingests_all_and_sets_watermark() (+3 more)

### Community 100 - "ingestion_state.py"
Cohesion: 0.29
Nodes (12): Deletes staged Galway City PDFs from data/galway/city/raw/ once they are older…, get_watermark(), is_file_ingested(), mark_file_ingested(), Session, Persisted incremental-ingestion state: County's OBJECTID watermark and City's…, set_watermark(), test_get_watermark_returns_none_when_unset() (+4 more)

### Community 101 - "ingest_dhlgh.py"
Cohesion: 0.31
Nodes (10): main(), DHLGH ingestion CLI: discover -> normalize_dhlgh_row ->…, run_dhlgh_ingestion(), _cleanup(), _fake_records(), test_dry_run_does_not_write_to_db_or_set_watermark(), test_first_run_ingests_all_and_sets_watermark(), test_forced_failure_does_not_block_later_successes_from_advancing_watermark() (+2 more)

### Community 102 - "Pointing your local setup at the shared (Neon) database"
Cohesion: 0.29
Nodes (6): 1. Get the connection string, 2. Set up the repo (same as the normal setup, with one difference), 3. Run things directly — skip `start_stack.sh`, 4. What "stale until the next push" means, Pointing your local setup at the shared (Neon) database, What you can't do

### Community 103 - "session.py"
Cohesion: 0.13
Nodes (9): get_database_url(), dotenv, os, get_cloud_url(), main(), push(), Push a full-replace snapshot of the local database to the hosted read replica.…, row_counts() (+1 more)

### Community 104 - "normalize_row"
Cohesion: 0.14
Nodes (23): _derive_county(), _expand_app_type(), _flag_yes(), normalize_row(), Maps a raw parser row (dict, source-specific keys) into the canonical…, Return the county name from region_config['county'], falling back to stripping…, parametrize, test_normalize_row_clare_additional_source_types() (+15 more)

### Community 105 - "GalwayCityScraper"
Cohesion: 0.09
Nodes (22): Finding: the agent/Q&A layer can't see Clare's data, and the gap is deeper than one table, Mandatory verification gate before this is considered done, Phase 4 design: a frozen data contract, not another one-off patch, Still explicitly open (unchanged from the original finding), Suggested next steps (superseded by the Phase 4 design below), What happened, What's safe right now, Where Part 1 physically lives (mechanics, now bounded by the contract) (+14 more)

### Community 106 - "Galway Planning Assistant: demo guide"
Cohesion: 0.29
Nodes (6): Galway Planning Assistant: demo guide, How it answers, How to test (reviewers), Limits to state plainly, Start it (Windows PC used for the crawl), Suggested demo flow

### Community 107 - "DHLGHScraper"
Cohesion: 0.27
Nodes (9): DHLGHScraper, Session, _response(), test_acquire_is_passthrough(), test_discover_geometry_is_attached_when_present(), test_discover_includes_planning_authority_filter_in_where_clause(), fake_get(), test_discover_paginates_until_short_page() (+1 more)

### Community 108 - "test_clare_county_pdf_lines.py"
Cohesion: 0.12
Nodes (29): _clean_cells(), extract_planning_table(), _extract_rows(), _is_boilerplate(), _is_continuation_row(), _is_duplicate_header(), _is_summary_row(), _looks_like_header() (+21 more)

### Community 109 - "Shared database hosting (teammate access / going live)"
Cohesion: 0.22
Nodes (8): Current state (confirmed 2026-12-03), Explicitly out of scope for this plan, Hosting options for the shared/live database (checked 2026-12-03), How the "push a snapshot" refresh actually works, Open questions for the owner, Shared database hosting (teammate access / going live), The owner's explicit design choice (2026-12-03), What changes for the apps themselves

### Community 110 - "argparse"
Cohesion: 0.40
Nodes (3): argparse, Start the planning Q&A agent demo on http://localhost:8020 (standalone; not the…, uvicorn

### Community 116 - "normalize_county_row"
Cohesion: 0.19
Nodes (18): _arcgis_date(), _clean_str(), _derive_status(), normalize_county_row(), County normalization maps Galway County Council's ArcGIS Feature Service…, ArcGIS dates here are DD/MM/YYYY strings; reject null-sentinel values., _parse_date(), test_normalize_county_row_appeal_granted() (+10 more)

### Community 117 - "datetime"
Cohesion: 0.19
Nodes (15): datetime, DeclarativeBase, geoalchemy2, sqlalchemy_dialects_postgresql, sqlalchemy_orm, Base, ApplicationEvent, DHLGHApplicationCreate (+7 more)

### Community 118 - "ingest_decision_documents.py"
Cohesion: 0.39
Nodes (7): main(), parse_args(), CLI script for ingesting decision documents and items for Galway County…, test_parse_args_custom(), test_parse_args_defaults(), test_parse_args_skip_known_default_on_and_refresh_turns_it_off(), test_parse_args_until_year()

### Community 120 - "test_agent_applications_view_contract.py"
Cohesion: 0.25
Nodes (5): importlib_util, _load_migration_module(), Offline unit tests for the agent_applications view contract and capability…, test_agent_surfaces_both_tiers_and_degrades_honestly_for_clare_refusal(), test_migration_0007_revises_0006_and_exposes_exact_frozen_columns()

### Community 121 - "alembic"
Cohesion: 0.08
Nodes (5): alembic, sqlalchemy_dialects, # NOTE: a GIST spatial index on applications.site_geometry is created, # NOTE: a GIST spatial index on dhlgh_applications.site_geometry is, create agent_applications view unifying Tier 2 (dhlgh_applications) and Tier 1…

### Community 122 - "backfill_galway_city_chunked.py"
Cohesion: 0.17
Nodes (18): main(), _match_source_type(), Chunked backfill runner for Galway City: processes the discovered PDF backlog…, run_batch(), main(), Clare County ingestion CLI: discover -> acquire -> parse -> normalize ->…, run_county_ingestion(), get_metrics_snapshot() (+10 more)

### Community 123 - "DocFetcher"
Cohesion: 0.29
Nodes (3): DocFetcher, Protocol, Interface shared by CountyDocFetcher and CityDocFetcher.

### Community 125 - "ParsedQuestion"
Cohesion: 0.11
Nodes (20): Agent demo follow-ups: conversation memory + relative dates, Deferred — not part of this plan, Global constraints, Open questions for the owner, Part A — Multi-turn follow-ups, Verified separately (2026-12-01, not blocking this plan), Phase 2 — Span-masking refactor of `parse_question()`, Phase 3 — Generalize the agent layer (+12 more)

### Community 128 - "Implementation plan: rules-only parser upgrade (deprecate Ollama as default)"
Cohesion: 0.17
Nodes (11): Implementation plan: rules-only parser upgrade (deprecate Ollama as default), Phase 1 — Turn Ollama off by default, Phase 3 — Strict, synonym-only topic extraction, Phase 4 — Regression test suite, Phase 5 — Deprecate, don't delete, the LLM path, Phase 6 — Instrument real misses (groundwork for any future Option B), Rough effort estimate, Scope (+3 more)

### Community 129 - "test_agent_export.py"
Cohesion: 0.27
Nodes (10): _app(), _cleanup(), _doc(), fixture, CSV export: the uncapped data.py query paths, agent.export_rows, and the…, test_export_route_escapes_commas_and_quotes_and_newlines_in_free_text(), test_export_rows_list_type_returns_application_rows(), test_export_rows_reasons_list_type_returns_one_row_per_item() (+2 more)

### Community 130 - "schemas/application_event.py"
Cohesion: 0.60
Nodes (3): ApplicationEventCreate, BaseModel, test_application_event_create()

### Community 132 - "pytest"
Cohesion: 0.40
Nodes (3): pytest, fixture, _reset_metrics_counters()

### Community 133 - "Decision brief: should the planning assistant keep using an LLM at all?"
Cohesion: 0.18
Nodes (10): 1. Project scope (what this assistant has to do), 2. Why an LLM is in the pipeline at all today, 3. Why we are now reconsidering it, 4. What "removing it" would actually require, 5. Recommendation, 6. Concrete next steps to "get the questionnaire work done" without the LLM, Decision brief: should the planning assistant keep using an LLM at all?, Option A — Delete the LLM layer, extend the rules (+2 more)

### Community 134 - "ApplicationCreate"
Cohesion: 0.33
Nodes (9): pydantic, ApplicationCreate, OtherRegulatoryFlags, BaseModel, test_application_create_accepts_eircode(), test_application_create_eircode_defaults_to_none(), test_application_create_rejects_missing_application_ref(), test_application_create_requires_natural_key() (+1 more)

### Community 135 - "galway/decision_documents.py"
Cohesion: 0.20
Nodes (11): dataclasses, fetch_eplanning_condition_count(), list_decision_docs(), County document fetcher for Galway County Council decision notices and…, Convenience helper to fetch ePlanning condition count., Parse document viewer HTML table and extract decision document links. Filters…, read_fixture(), test_fetch_list_raises_when_page_cannot_be_fetched() (+3 more)

### Community 140 - "Connecting to the shared Neon database"
Cohesion: 0.40
Nodes (4): Connecting to the shared Neon database, Getting the connection string, Notes, Setting it up locally

## Knowledge Gaps
- **171 isolated node(s):** `planning-intelligence`, `run_weekly_ingestion.sh script`, `start_stack.sh script`, `How it answers`, `Start it (Windows PC used for the crawl)` (+166 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 539 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **65 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `decision_items()` connect `data.py` to `agent.py`, `Shared database hosting (teammate access / going live)`, `ParsedQuestion`, `parse_notice`, `Decision reasons & conditions: design (DRAFT for approval)`?**
  _High betweenness centrality (0.060) - this node is a cross-community bridge._
- **Why does `Logging configuration` connect `DHLGH National Planning Dataset Design Spec` to `datetime`?**
  _High betweenness centrality (0.035) - this node is a cross-community bridge._
- **Are the 5 inferred relationships involving `parse_question()` (e.g. with `Phase 2 — Span-masking refactor of `parse_question()`` and `Rough effort estimate`) actually correct?**
  _`parse_question()` has 5 INFERRED edges - model-reasoned connections that need verification._
- **Are the 27 inferred relationships involving `DecisionDocument` (e.g. with `Task 2: Models and migration 0006` and `_add_items()`) actually correct?**
  _`DecisionDocument` has 27 INFERRED edges - model-reasoned connections that need verification._
- **Are the 3 inferred relationships involving `parse_notice()` (e.g. with `Self-review notes` and `Task 1: Notice extractor (pure text → items)`) actually correct?**
  _`parse_notice()` has 3 INFERRED edges - model-reasoned connections that need verification._
- **What connects `planning-intelligence`, `run_weekly_ingestion.sh script`, `start_stack.sh script` to the rest of the system?**
  _171 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `test_matching_ladder.py` be split into smaller, more focused modules?**
  _Cohesion score 0.14453781512605043 - nodes in this community are weakly interconnected._