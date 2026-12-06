# Graph Report - planning-intelligence  (2026-12-06)

## Corpus Check
- 233 files · ~160,832 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 15 file(s) not represented in the graph (top: (none) 9, .example 1, .ini 1)

## Summary
- 1662 nodes · 3812 edges · 149 communities (83 shown, 66 thin omitted)
- Extraction: 93% EXTRACTED · 7% INFERRED · 0% AMBIGUOUS · INFERRED: 267 edges (avg confidence: 0.92)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `540f1428`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- test_matching_ladder.py
- search
- Application
- Prior
- Ask Planning Intelligence Chat Feature
- File Structure
- DHLGH National Planning Dataset Design Spec
- BaseSource
- Base
- BaseModel
- test_chat_service.py
- build_enrichment_plan
- normalize_dhlgh_row
- logging
- DecisionDocument
- DocLink
- llm_client.py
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
- datetime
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
- ClareCountyScraper
- Decision reasons: handoff (2026-11-04)
- agent.py
- question.py
- demo_app.py
- run_county_ingestion
- chat_service.py
- ingest_dhlgh.py
- Pointing your local setup at the shared (Neon) database
- session.py
- normalize_row
- GalwayCityScraper
- Galway Planning Assistant: demo guide
- DHLGHScraper
- test_clare_county_pdf_lines.py
- decision_items
- main.py
- Rationale: table rendered via partial so it can be swapped to HTMX/fetch later
- Rationale: charts are global, not filter-aware (v1 simplicity)
- Rationale: :path converter verified safe for slash-bearing application_ref
- Rationale: filter inputs are plain text, not dropdowns, in v1
- Rationale: only delete stale files confirmed ingested, never data loss
- normalize_county_row
- sqlalchemy
- ingest_decision_documents.py
- test_agent_applications_view_contract.py
- alembic
- backfill_galway_city_chunked.py
- DocFetcher
- pathlib
- merge_llm_filters
- test_dashboard_service.py
- test_multi_county_agent.py
- Implementation plan: rules-only parser upgrade (deprecate Ollama as default)
- test_agent_export.py
- schemas/application_event.py
- normalize_address
- pytest
- Decision brief: should the planning assistant keep using an LLM at all?
- ApplicationCreate
- test_decision_documents.py
- normalize_application_ref
- parametrize
- Decision reasons Phase 3: how to test
- ListFetchError
- Connecting to the shared Neon database
- extract_json
- push_snapshot.py
- metrics.py
- .acquire
- _ingest_one
- test_tier2_takes_precedence_and_sets_has_geometry_true_when_geometry_present

## God Nodes (most connected - your core abstractions)
1. `parse_question()` - 118 edges
2. `DecisionDocument` - 55 edges
3. `parse_notice()` - 40 edges
4. `normalize_row()` - 39 edges
5. `Application` - 37 edges
6. `DHLGHApplication` - 33 edges
7. `_answer()` - 32 edges
8. `load_region_config()` - 31 edges
9. `answer_question()` - 30 edges
10. `DecisionItem` - 29 edges

## Surprising Connections (you probably didn't know these)
- `Phase 6 — Instrument real misses (groundwork for any future Option B)` --references--> `_answer()`  [INFERRED]
  docs/superpowers/plans/2026-12-03-rules-only-parser-upgrade.md → src/agent/agent.py
- ``decision_items` (one row per condition or refusal reason)` --references--> `decision_items()`  [INFERRED]
  docs/superpowers/specs/2026-11-04-decision-reasons-design.md → src/agent/data.py
- `What we are explicitly not doing, and why` --references--> `place_exists()`  [INFERRED]
  docs/superpowers/plans/2026-12-03-rules-only-parser-upgrade.md → src/agent/data.py
- `Global constraints` --references--> `Ask`  [INFERRED]
  docs/superpowers/plans/2026-12-03-export-and-charts.md → src/agent/demo_app.py
- `2. Why an LLM is in the pipeline at all today` --references--> `merge_llm_filters()`  [INFERRED]
  docs/superpowers/plans/2026-12-03-llm-vs-rules-decision-brief.md → src/agent/llm.py

## Import Cycles
- None detected.

## Hyperedges (group relationships)
- **DHLGH cross-source identity matching ladder components** — matching_ladder_design, normalize_application_ref_design, normalize_address_design, ladder_matchcandidate, dhlgh_validation_pass_results [EXTRACTED 0.85]
- **DHLGH enrichment backfill implementation chain** — enrichment_backfill_design_spec, enrichment_backfill_plan, enrich_from_dhlgh_build_plan, enrich_from_dhlgh_apply_plan, drop_conflicting_targets, enrichment_backfill_live_run_results [EXTRACTED 0.90]
- **Council onboarding pipeline (source-onboarding -> classification -> scaffolding -> parser-dev)** — claude_skills_onboard_council_skill, claude_agents_source_onboarding_agent, claude_agents_parser_dev_agent, onboard_council_parser_family_classification [EXTRACTED 0.90]

## Communities (149 total, 66 thin omitted)

### Community 0 - "test_matching_ladder.py"
Cohesion: 0.14
Nodes (36): geoalchemy2_functions, NamedTuple, MatchCandidate, MatchResult, Session, Cross-source identity matching ladder (spec section 9,…, Last-resort fuzzy rung (spec section 9): matches here are surfaced for manual…, run_ladder() (+28 more)

### Community 1 - "search"
Cohesion: 0.30
Nodes (18): Task 6: Add `eircode` as a search filter, get_by_natural_key(), Session, search(), _cleanup(), _insert(), _seed(), test_get_by_natural_key_found() (+10 more)

### Community 2 - "Application"
Cohesion: 0.27
Nodes (17): apply_enrichment_plan(), DHLGH enrichment backfill (spec docs/superpowers/specs/2026-07-28-dhlgh-…, build_validation_report(), Session, DHLGH cross-source identity matching validation pass (spec section 9,…, Application, DHLGHApplication, _base_application_kwargs() (+9 more)

### Community 3 - "Prior"
Cohesion: 0.11
Nodes (22): Part A — Multi-turn follow-ups, Phase 2 — Span-masking refactor of `parse_question()`, Phase 3 — Generalize the agent layer, Ask, Export, PriorIn, BaseModel, post (+14 more)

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
Cohesion: 0.22
Nodes (25): answer_question(), Returns {"answer": str, "filters": dict, "applications": list, "total": int}., _cleanup(), FakeLLMClient, RaisingLLMClient, Scripted client: returns queued replies in order, one per .chat() call., _seed(), _seed_with_eircode() (+17 more)

### Community 11 - "build_enrichment_plan"
Cohesion: 0.24
Nodes (14): build_enrichment_plan(), _drop_conflicting_targets(), _find_matched_candidate(), Session, Distinct DHLGH rows can each independently resolve to the same applications…, Re-applies the same equality predicate the winning rung used, to recover which…, FakeApplication, FakeDHLGH (+6 more)

### Community 12 - "normalize_dhlgh_row"
Cohesion: 0.15
Nodes (22): _arcgis_date(), _clean_float(), _clean_str(), normalize_dhlgh_row(), DHLGH normalization maps the national ArcGIS Feature Service's `attributes`…, Converts an Esri JSON polygon (`{"rings": [[[x, y], ...], ...]}`) into EWKT…, DHLGH ArcGIS dates arrive as epoch milliseconds (unlike County's DD/MM/YYYY…, _rings_to_wkt() (+14 more)

### Community 13 - "logging"
Cohesion: 0.18
Nodes (15): ABC, bs4, logging, re, requests, requests_adapters, BaseSource, Return a list of dicts describing available remote items (e.g. PDF links), not… (+7 more)

### Community 14 - "DecisionDocument"
Cohesion: 0.08
Nodes (55): Task 2: Models and migration 0006, gzip, main(), parse_args(), Export decision_documents + decision_items to a gzipped JSONL file. Usage:…, main(), parse_args(), Import a decision-data export (gzipped JSONL) into the local database. Usage:… (+47 more)

### Community 15 - "DocLink"
Cohesion: 0.25
Nodes (14): Task 4: Ingest CLI, ingest_application(), Session, Fetch and ingest all decision notices for an application. Idempotent: skips…, DocLink, FakeCountyDocFetcher, read_spike_pdf(), test_changed_hash_updates_row_and_replaces_items() (+6 more)

### Community 16 - "llm_client.py"
Cohesion: 0.12
Nodes (12): Eircode and Address Section Implementation Plan, Global Constraints, Post-plan note: the Eircode Finder website, Review Focus, get_llm_client(), HostedApiClient, LLMClient, OllamaClient (+4 more)

### Community 17 - "test_web_routes.py"
Cohesion: 0.12
Nodes (6): Task 8: Surface eircode and address in the UI, fastapi_testclient, _cleanup_detail(), _seed_detail(), test_chat_post_returns_answer(), test_detail_page_shows_all_expected_fields()

### Community 18 - "CountyDocFetcher"
Cohesion: 0.21
Nodes (6): CountyDocFetcher, Any, Fetch the HTML document list page for an application ref. Raises ListFetchError…, Fetch PDF bytes for a DocLink. Returns None if body does not start with %PDF., Fetch condition count stated on ePlanning summary page., Polite fetcher for Galway County Council decision notices and ePlanning details.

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
Cohesion: 0.28
Nodes (13): cleanup_stale_raw_files(), main(), _prune_empty_dirs(), Path, Deletes staged Galway City PDFs from data/galway/city/raw/ once they are older…, _make_file(), Path, test_deletes_ingested_file_older_than_30_days() (+5 more)

### Community 23 - "parse_notice"
Cohesion: 0.06
Nodes (70): csv, Self-review notes, Task 1: Notice extractor (pure text → items), glob, main(), parse_args(), Re-parse stored decision documents with the current parser. Makes no network…, skipif (+62 more)

### Community 24 - "test_ingest_decision_documents.py"
Cohesion: 0.15
Nodes (24): ingest_authority(), IngestResult, _log_progress(), _print_summary(), date, Run decision document ingestion across eligible applications in an authority.…, _cleanup(), cleanup_after_test() (+16 more)

### Community 25 - "parse_question"
Cohesion: 0.06
Nodes (65): parse_question(), date, Resolve a DateRangeRequest to (date_from, date_to, error). date_to is…, resolve_date_range(), test_bare_conditions_word_still_triggers_wants_conditions(), test_bare_year_and_month_unaffected_by_range_detection(), test_between_span_with_year(), test_between_span_without_year() (+57 more)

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
Cohesion: 0.13
Nodes (33): Part B — Relative and range dates, Agent demo: spreadsheet export + stats charts, Global constraints, Open questions for the owner, Part A — Export a list answer to CSV/Excel, Phase 1 — Onboard one real second council, Root cause: three separate pipelines, not one, The frozen data contract (+25 more)

### Community 35 - "datetime"
Cohesion: 0.16
Nodes (15): collections, dataclasses, datetime, hashlib, http_cookiejar, random, extract_pdf_layout_text(), Ingestion pipeline for decision notices into decision_documents and… (+7 more)

### Community 36 - "Web Dashboard v1 — Design"
Cohesion: 0.67
Nodes (3): Rationale: prioritize credibility/provenance/speed over visual polish, Web Dashboard v1 — Design, Web Dashboard v1 Implementation Plan

### Community 37 - "Structured Location Data: What We Actually Have, and How to Pitch It"
Cohesion: 0.22
Nodes (8): 1. The Finding, in Plain Terms, 2. Current Coverage (Live Data, Verified), 3. Your Question: If We Have the Address, Why Can't We Convert It?, 4. What We Checked, and What It Costs, 5. Recommendation, 6. Vocabulary to Use From Now On, 7. The Pitch-Ready Paragraph, Structured Location Data: What We Actually Have, and How to Pitch It

### Community 43 - "test_agent.py"
Cohesion: 0.17
Nodes (27): Part B — Chart for stats questions, answer_question(), _app(), A refused Clare application (Tier 1, no decision-documents pipeline) must…, A granted Clare application (Tier 1, no decision-documents pipeline) must not…, test_clare_granted_application_does_not_assert_unknown_conditions(), test_clare_refused_application_returns_honest_not_in_records_and_capability_flags(), _cleanup() (+19 more)

### Community 44 - "CityDocFetcher"
Cohesion: 0.07
Nodes (26): base64, CityDocFetcher, DocLink, _extract_viewstate_fields(), list_decision_docs(), ListFetchError, Any, Exception (+18 more)

### Community 46 - "ingest_galway_city.py"
Cohesion: 0.18
Nodes (16): main(), _match_source_type(), Galway City ingestion CLI: discover -> acquire -> parse -> normalize -> resolve…, Re-derive which pdf_patterns key matched this filename.…, run_city_ingestion(), is_file_ingested(), extract_planning_table(), Path (+8 more)

### Community 47 - "galway_city.py"
Cohesion: 0.20
Nodes (17): pdfplumber, _clean_cells(), _extract_rows(), _is_boilerplate(), _is_duplicate_header(), _looks_like_header(), _map_column(), _norm() (+9 more)

### Community 94 - "ClareCountyScraper"
Cohesion: 0.17
Nodes (11): ClareCountyScraper, date, Path, Session, Discover available weekly planning-list PDFs within lookback_months., Download the discovered PDFs into self.temp_dir, returning saved paths., Extract matched PDF link metadata from the Clare planning-lists HTML., test_build_local_path_uses_year_and_zero_padded_week() (+3 more)

### Community 95 - "Decision reasons: handoff (2026-11-04)"
Cohesion: 0.13
Nodes (14): Decision reasons: handoff (2026-11-04), How to test, Not in scope here (separate tracks), Open questions for the owner, Original Phase 3 brief (kept for reference; see Status and "Phase 3 results" for what was done), Parser v2 fix (2026-11-17, after the audit), Phase 2 live-run result (100 County apps, seed 42, local DB), Phase 3 results (County, local DB, numbers from SQL) (+6 more)

### Community 96 - "agent.py"
Cohesion: 0.15
Nodes (22): json, sqlalchemy_engine, _answer(), _application_answer(), _decision_phrase(), _fmt_date(), _format_range(), _log_miss() (+14 more)

### Community 97 - "question.py"
Cohesion: 0.14
Nodes (15): functools, Pattern, _add_months(), DateRangeRequest, _extract_authority(), _extract_date_range_request(), _load_authority_patterns(), _mask() (+7 more)

### Community 98 - "demo_app.py"
Cohesion: 0.14
Nodes (12): Rough effort estimate, io, os, index(), info(), get, Standalone demo web app for the planning Q&A agent (separate from src/web).…, make_ollama_interpreter() (+4 more)

### Community 99 - "run_county_ingestion"
Cohesion: 0.36
Nodes (9): run_county_ingestion(), _cleanup(), _fake_records(), A mid-batch failure (OBJECTID 3002) must not block 3003 (a later, successful…, test_dry_run_does_not_write_to_db_or_set_watermark(), test_first_run_ingests_all_and_sets_watermark(), test_forced_failure_does_not_block_later_successes_from_advancing_watermark(), test_second_run_with_stored_watermark_ingests_only_new() (+1 more)

### Community 100 - "chat_service.py"
Cohesion: 0.20
Nodes (17): Task 7: Teach the chat assistant to recognize Eircode questions, _contains_application_ref(), _extract_filters(), _extraction_prompt(), _first_day_last_month(), _is_valid_eircode(), _is_valid_iso_date(), _last_day_last_month() (+9 more)

### Community 101 - "ingest_dhlgh.py"
Cohesion: 0.18
Nodes (20): argparse, main(), DHLGH ingestion CLI: discover -> normalize_dhlgh_row ->…, run_dhlgh_ingestion(), get_watermark(), mark_file_ingested(), Session, Persisted incremental-ingestion state: County's OBJECTID watermark and City's… (+12 more)

### Community 102 - "Pointing your local setup at the shared (Neon) database"
Cohesion: 0.29
Nodes (6): 1. Get the connection string, 2. Set up the repo (same as the normal setup, with one difference), 3. Run things directly — skip `start_stack.sh`, 4. What "stale until the next push" means, Pointing your local setup at the shared (Neon) database, What you can't do

### Community 103 - "session.py"
Cohesion: 0.13
Nodes (6): get_database_url(), dotenv, main(), One-off backfill: populate applications.eircode for existing rows by re-running…, run_backfill(), Integration & mandatory regression tests for the agent_applications view.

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

### Community 109 - "decision_items"
Cohesion: 0.07
Nodes (30): Decision Reasons & Conditions Implementation Plan, Global Constraints, Parallel tracks (Antigravity, separate prompts; none block Phases 0–4), Parked by the user (2026-11-04), Phase 0 — Extractor, Phase 1 — Storage, Phase 3 — Full County run and independent audit, Phase 4 — Chat integration and guardrails (+22 more)

### Community 110 - "main.py"
Cohesion: 0.15
Nodes (13): fastapi, fastapi_responses, fastapi_staticfiles, fastapi_templating, Request, application_detail(), chat_ask(), chat_page() (+5 more)

### Community 116 - "normalize_county_row"
Cohesion: 0.19
Nodes (18): _arcgis_date(), _clean_str(), _derive_status(), normalize_county_row(), County normalization maps Galway County Council's ArcGIS Feature Service…, ArcGIS dates here are DD/MM/YYYY strings; reject null-sentinel values., _parse_date(), test_normalize_county_row_appeal_granted() (+10 more)

### Community 117 - "sqlalchemy"
Cohesion: 0.20
Nodes (16): DeclarativeBase, geoalchemy2, sqlalchemy, sqlalchemy_dialects_postgresql, sqlalchemy_orm, Base, ApplicationEvent, DHLGHApplicationCreate (+8 more)

### Community 118 - "ingest_decision_documents.py"
Cohesion: 0.39
Nodes (7): main(), parse_args(), CLI script for ingesting decision documents and items for Galway County…, test_parse_args_custom(), test_parse_args_defaults(), test_parse_args_skip_known_default_on_and_refresh_turns_it_off(), test_parse_args_until_year()

### Community 120 - "test_agent_applications_view_contract.py"
Cohesion: 0.20
Nodes (6): importlib_util, Planning Q&A agent prototype (standalone; does not touch src/web or the chat…, _load_migration_module(), Offline unit tests for the agent_applications view contract and capability…, test_agent_surfaces_both_tiers_and_degrades_honestly_for_clare_refusal(), test_migration_0007_revises_0006_and_exposes_exact_frozen_columns()

### Community 121 - "alembic"
Cohesion: 0.08
Nodes (5): alembic, sqlalchemy_dialects, # NOTE: a GIST spatial index on applications.site_geometry is created, # NOTE: a GIST spatial index on dhlgh_applications.site_geometry is, create agent_applications view unifying Tier 2 (dhlgh_applications) and Tier 1…

### Community 122 - "backfill_galway_city_chunked.py"
Cohesion: 0.19
Nodes (16): main(), _match_source_type(), Chunked backfill runner for Galway City: processes the discovered PDF backlog…, run_batch(), main(), Clare County ingestion CLI: discover -> acquire -> parse -> normalize ->…, run_county_ingestion(), main() (+8 more)

### Community 123 - "DocFetcher"
Cohesion: 0.29
Nodes (3): DocFetcher, Protocol, Interface shared by CountyDocFetcher and CityDocFetcher.

### Community 124 - "pathlib"
Cohesion: 0.17
Nodes (7): pathlib, Market-entity derivation registry. Loads per-council market memberships from…, load_region_config(), Path, Load a `config/<county>/<region>.yaml` region config file., test_load_galway_city_config(), yaml

### Community 125 - "merge_llm_filters"
Cohesion: 0.25
Nodes (8): interpret(), merge_llm_filters(), Fill only what the rules left empty, and only with values that pass validation.…, test_llm_merge_adds_topic_when_the_word_is_in_the_question_text(), test_llm_merge_never_fills_a_followups_unset_authority(), test_llm_merge_only_fills_gaps_and_validates(), test_llm_merge_rejects_a_topic_word_the_user_never_typed(), test_llm_merge_rejects_decision_vocabulary_as_topic()

### Community 126 - "test_dashboard_service.py"
Cohesion: 0.33
Nodes (14): get_distinct_authorities(), get_monthly_counts(), get_status_breakdown(), get_summary(), get_type_breakdown(), Session, dashboard(), _cleanup() (+6 more)

### Community 127 - "test_multi_county_agent.py"
Cohesion: 0.15
Nodes (12): parametrize, Multi-county question parsing, span-masking, scoping, and neutral-copy tests., test_clare_council_names_resolve_to_clare_county_council(), test_clare_prefix_inside_town_name_does_not_false_match_council(), test_clare_scoped_query_only_returns_clare_rows_and_does_not_exclude_galway(), test_clarify_handles_three_or_more_councils(), test_clarify_names_actual_matched_councils_dynamically(), test_council_name_alongside_real_place_preserves_both() (+4 more)

### Community 128 - "Implementation plan: rules-only parser upgrade (deprecate Ollama as default)"
Cohesion: 0.18
Nodes (10): Implementation plan: rules-only parser upgrade (deprecate Ollama as default), Phase 1 — Turn Ollama off by default, Phase 3 — Strict, synonym-only topic extraction, Phase 4 — Regression test suite, Phase 5 — Deprecate, don't delete, the LLM path, Phase 6 — Instrument real misses (groundwork for any future Option B), Scope, What both outside reviews added beyond the original brief (+2 more)

### Community 129 - "test_agent_export.py"
Cohesion: 0.25
Nodes (12): export_rows(), Every matching row for the given scope, for a CSV download -- never capped like…, _app(), _cleanup(), _doc(), fixture, CSV export: the uncapped data.py query paths, agent.export_rows, and the…, test_export_route_escapes_commas_and_quotes_and_newlines_in_free_text() (+4 more)

### Community 130 - "schemas/application_event.py"
Cohesion: 0.60
Nodes (3): ApplicationEventCreate, BaseModel, test_application_event_create()

### Community 131 - "normalize_address"
Cohesion: 0.30
Nodes (10): normalize_address(), normalize_address() — cross-source identity matching ladder rung 2 helper (spec…, test_co_galway_variants_all_equivalent(), test_collapses_whitespace(), test_hyphenated_place_name_hyphen_preserved(), test_lowercases_and_strips_punctuation(), test_rd_and_st_abbreviations_expand(), test_standalone_galway_not_dropped_to_empty_string() (+2 more)

### Community 132 - "pytest"
Cohesion: 0.40
Nodes (3): pytest, fixture, _reset_metrics_counters()

### Community 133 - "Decision brief: should the planning assistant keep using an LLM at all?"
Cohesion: 0.18
Nodes (10): 1. Project scope (what this assistant has to do), 2. Why an LLM is in the pipeline at all today, 3. Why we are now reconsidering it, 4. What "removing it" would actually require, 5. Recommendation, 6. Concrete next steps to "get the questionnaire work done" without the LLM, Decision brief: should the planning assistant keep using an LLM at all?, Option A — Delete the LLM layer, extend the rules (+2 more)

### Community 134 - "ApplicationCreate"
Cohesion: 0.33
Nodes (9): pydantic, ApplicationCreate, OtherRegulatoryFlags, BaseModel, test_application_create_accepts_eircode(), test_application_create_eircode_defaults_to_none(), test_application_create_rejects_missing_application_ref(), test_application_create_requires_natural_key() (+1 more)

### Community 135 - "test_decision_documents.py"
Cohesion: 0.16
Nodes (10): fetch_eplanning_condition_count(), list_decision_docs(), Convenience helper to fetch ePlanning condition count., Parse document viewer HTML table and extract decision document links. Filters…, read_fixture(), test_fetch_list_raises_when_page_cannot_be_fetched(), test_fetch_pdf_accepts_valid_pdf(), open() (+2 more)

### Community 136 - "normalize_application_ref"
Cohesion: 0.27
Nodes (10): normalize_application_ref(), normalize_application_ref() — cross-source identity matching ladder rung 1…, Returns the normalized ref string, or None (NORMALIZE_FAILED) if no known rule…, Fixture table from spec section 9.1 (docs/superpowers/specs/2026-07-10-dhlgh-…, test_already_normalized_city_ref_is_idempotent(), test_blank_input_cannot_normalize(), test_city_2660243_normalizes_to_slashed_form(), test_county_163_cannot_normalize() (+2 more)

### Community 137 - "parametrize"
Cohesion: 0.17
Nodes (12): parametrize, test_last_n_forms(), test_month_forms(), test_no_topic_hallucinated_on_pure_filter_questions(), test_rephrasing_conditions_about_flooding_in_oughterard(), test_rephrasing_how_many_applications_refused_2025(), test_rephrasing_reasons_refused_in_march_in_galway_county(), test_rephrasing_refusals_about_wastewater_2026() (+4 more)

### Community 138 - "Decision reasons Phase 3: how to test"
Cohesion: 0.22
Nodes (8): 1. Set up, 2. Run the tests, 3. Load the shared data and check it, 4. Check the parser v2 fix, 5. Export round-trip (optional), 6. Small live run (optional, uses the network), Decision reasons Phase 3: how to test, What to decide while reviewing

### Community 139 - "ListFetchError"
Cohesion: 0.31
Nodes (9): ListFetchError, Exception, The document list page could not be fetched (timeouts, server errors).…, test_list_page_failure_is_counted_as_failure(), fetch_list(), test_run_stops_after_consecutive_application_failures(), fetch_list(), test_success_resets_consecutive_failure_count() (+1 more)

### Community 140 - "Connecting to the shared Neon database"
Cohesion: 0.40
Nodes (4): Connecting to the shared Neon database, Getting the connection string, Notes, Setting it up locally

### Community 141 - "extract_json"
Cohesion: 0.43
Nodes (7): extract_json(), Best-effort JSON extraction from a model reply that may include surrounding…, test_extract_json_invalid_returns_none(), test_extract_json_malformed_braces_returns_none(), test_extract_json_plain(), test_extract_json_with_code_fence(), test_extract_json_with_surrounding_prose()

### Community 142 - "push_snapshot.py"
Cohesion: 0.53
Nodes (5): get_cloud_url(), main(), push(), Push a full-replace snapshot of the local database to the hosted read replica.…, row_counts()

### Community 143 - "metrics.py"
Cohesion: 0.60
Nodes (4): get_metrics_snapshot(), Minimal ingestion KPIs: rows ingested per run, per-region parser error…, record_ingestion_run(), test_record_ingestion_run_increments_counters()

## Knowledge Gaps
- **171 isolated node(s):** `planning-intelligence`, `run_weekly_ingestion.sh script`, `start_stack.sh script`, `How it answers`, `Start it (Windows PC used for the crawl)` (+166 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 540 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **66 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `decision_items()` connect `decision_items` to `agent.py`, `data.py`, `Decision reasons & conditions: design (DRAFT for approval)`?**
  _High betweenness centrality (0.052) - this node is a cross-community bridge._
- **Why does `parse_question()` connect `parse_question` to `Implementation plan: rules-only parser upgrade (deprecate Ollama as default)`, `derive_market_entities`, `demo_app.py`, `Prior`, `agent.py`, `question.py`, `parametrize`, `test_agent.py`, `test_agent_applications_view_contract.py`, `merge_llm_filters`, `test_multi_county_agent.py`?**
  _High betweenness centrality (0.033) - this node is a cross-community bridge._
- **Why does `Logging configuration` connect `DHLGH National Planning Dataset Design Spec` to `sqlalchemy`?**
  _High betweenness centrality (0.028) - this node is a cross-community bridge._
- **Are the 5 inferred relationships involving `parse_question()` (e.g. with `Phase 2 — Span-masking refactor of `parse_question()`` and `Rough effort estimate`) actually correct?**
  _`parse_question()` has 5 INFERRED edges - model-reasoned connections that need verification._
- **Are the 27 inferred relationships involving `DecisionDocument` (e.g. with `Task 2: Models and migration 0006` and `_add_items()`) actually correct?**
  _`DecisionDocument` has 27 INFERRED edges - model-reasoned connections that need verification._
- **Are the 3 inferred relationships involving `parse_notice()` (e.g. with `Self-review notes` and `Task 1: Notice extractor (pure text → items)`) actually correct?**
  _`parse_notice()` has 3 INFERRED edges - model-reasoned connections that need verification._
- **What connects `planning-intelligence`, `run_weekly_ingestion.sh script`, `start_stack.sh script` to the rest of the system?**
  _171 weakly-connected nodes found - possible documentation gaps or missing edges._