# Graph Report - planning-intelligence  (2026-12-03)

## Corpus Check
- 212 files · ~137,374 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 15 file(s) not represented in the graph (top: (none) 9, .example 1, .ini 1)

## Summary
- 1390 nodes · 3160 edges · 128 communities (61 shown, 67 thin omitted)
- Extraction: 93% EXTRACTED · 7% INFERRED · 0% AMBIGUOUS · INFERRED: 220 edges (avg confidence: 0.91)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `1ec9c8e0`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- test_matching_ladder.py
- normalize_county_row
- Application
- session.py
- Ask Planning Intelligence Chat Feature
- test_chat_service.py
- DHLGH National Planning Dataset Design Spec
- BaseSource
- Base
- BaseModel
- chat_service.py
- demo_app.py
- normalize_dhlgh_row
- GalwayCityScraper
- test_decision_data_exchange.py
- galway/decision_documents.py
- galway_city.py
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
- Decision Reasons & Conditions Implementation Plan
- Value Proposition
- Risks and Mitigation Register
- test_decision_documents.py
- registry.py
- data.py
- open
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
- run_city_ingestion
- normalize_row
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
- backfill_galway_city_chunked.py
- Decision reasons: handoff (2026-11-04)
- agent.py
- test_city_decision_documents.py
- ingestion_state.py
- ingest_galway_county.py
- pytest
- ingest_dhlgh.py
- File Structure
- backfill_eircode.py
- ApplicationCreate
- ingest_decision_documents.py
- Galway Planning Assistant: demo guide
- test_rate_limiter_spaces_requests
- DecisionDocument
- schemas/application_event.py
- Rationale: table rendered via partial so it can be swapped to HTMX/fetch later
- Rationale: charts are global, not filter-aware (v1 simplicity)
- Rationale: :path converter verified safe for slash-bearing application_ref
- Rationale: filter inputs are plain text, not dropdowns, in v1
- Rationale: only delete stale files confirmed ingested, never data loss
- test_fetch_pdf_accepts_valid_pdf
- sqlalchemy
- test_ollama_interpreter_uses_json_response
- search
- alembic
- resolve.py
- normalize_address
- core/test_enrich_from_dhlgh.py
- push_snapshot.py
- DateRangeRequest
- _cleanup

## God Nodes (most connected - your core abstractions)
1. `DecisionDocument` - 53 edges
2. `parse_question()` - 45 edges
3. `parse_notice()` - 40 edges
4. `Application` - 37 edges
5. `DHLGHApplication` - 31 edges
6. `DecisionItem` - 27 edges
7. `normalize_row()` - 26 edges
8. `answer_question()` - 26 edges
9. `MatchCandidate` - 25 edges
10. `normalize_county_row()` - 25 edges

## Surprising Connections (you probably didn't know these)
- `Task 5: Backfill eircode for existing rows` --references--> `extract_eircode()`  [INFERRED]
  docs/superpowers/plans/2026-09-24-eircode-and-address-section.md → src/core/normalization/location.py
- `Task 2: Add `eircode` to the schema and ORM model` --references--> `ApplicationCreate`  [INFERRED]
  docs/superpowers/plans/2026-09-24-eircode-and-address-section.md → src/core/schemas/application.py
- `Global Constraints` --references--> `FakeLLMClient`  [INFERRED]
  docs/superpowers/plans/2026-09-24-eircode-and-address-section.md → tests/integration/test_chat_service.py
- `Part A — Multi-turn follow-ups` --references--> `answer_question()`  [INFERRED]
  docs/superpowers/plans/2026-12-01-agent-demo-followups.md → src/agent/agent.py
- `Part B — Relative and range dates` --references--> `_format_range()`  [INFERRED]
  docs/superpowers/plans/2026-12-01-agent-demo-followups.md → src/agent/agent.py

## Import Cycles
- None detected.

## Hyperedges (group relationships)
- **DHLGH cross-source identity matching ladder components** — matching_ladder_design, normalize_application_ref_design, normalize_address_design, ladder_matchcandidate, dhlgh_validation_pass_results [EXTRACTED 0.85]
- **DHLGH enrichment backfill implementation chain** — enrichment_backfill_design_spec, enrichment_backfill_plan, enrich_from_dhlgh_build_plan, enrich_from_dhlgh_apply_plan, drop_conflicting_targets, enrichment_backfill_live_run_results [EXTRACTED 0.90]
- **Council onboarding pipeline (source-onboarding -> classification -> scaffolding -> parser-dev)** — claude_skills_onboard_council_skill, claude_agents_source_onboarding_agent, claude_agents_parser_dev_agent, onboard_council_parser_family_classification [EXTRACTED 0.90]

## Communities (128 total, 67 thin omitted)

### Community 0 - "test_matching_ladder.py"
Cohesion: 0.08
Nodes (44): NamedTuple, MatchCandidate, MatchResult, Session, Last-resort fuzzy rung (spec section 9): matches here are surfaced for manual…, run_ladder(), rung1_ref_match(), rung2_address_match() (+36 more)

### Community 1 - "normalize_county_row"
Cohesion: 0.20
Nodes (17): _arcgis_date(), _clean_str(), _derive_status(), normalize_county_row(), County normalization maps Galway County Council's ArcGIS Feature Service…, ArcGIS dates here are DD/MM/YYYY strings; reject null-sentinel values., test_normalize_county_row_appeal_granted(), test_normalize_county_row_appeal_refused() (+9 more)

### Community 2 - "Application"
Cohesion: 0.21
Nodes (23): apply_enrichment_plan(), build_enrichment_plan(), _drop_conflicting_targets(), _find_matched_candidate(), Session, DHLGH enrichment backfill (spec docs/superpowers/specs/2026-07-28-dhlgh-…, Distinct DHLGH rows can each independently resolve to the same applications…, Re-applies the same equality predicate the winning rung used, to recover which… (+15 more)

### Community 3 - "session.py"
Cohesion: 0.11
Nodes (13): argparse, get_database_url(), dotenv, os, pathlib, Export decision_documents + decision_items to a gzipped JSONL file. Usage:…, Import a decision-data export (gzipped JSONL) into the local database. Usage:…, main() (+5 more)

### Community 4 - "Ask Planning Intelligence Chat Feature"
Cohesion: 0.05
Nodes (45): Task 1: Reject Blank/Missing file_number, Task 2: Unrecognized source_type Fallback (STATUS_UNRECOGNIZED), DHLGH Cross-Source Identity Matching Ladder Plan, Friend-Hosted Ollama (LAN), OLLAMA_BASE_URL Config Switch, Jetson AGX Orin Ollama Hosting, OLLAMA_HOST=0.0.0.0 Binding, "AI Chat Is a Small Thing" - DB/Backend Priority Concern (+37 more)

### Community 5 - "test_chat_service.py"
Cohesion: 0.14
Nodes (33): 1. Set up, 2. Run the tests, 3. Load the shared data and check it, 4. Check the parser v2 fix, 5. Export round-trip (optional), 6. Small live run (optional, uses the network), Decision reasons Phase 3: how to test, What to decide while reviewing (+25 more)

### Community 6 - "DHLGH National Planning Dataset Design Spec"
Cohesion: 0.07
Nodes (38): parser-dev Subagent, ApplicationCreate validation step, extract_planning_table interface signature, source-onboarding Subagent, docs/source-inventory.md entry, onboard-council Skill, DHLGH Galway source config, Galway City Council source config (+30 more)

### Community 10 - "chat_service.py"
Cohesion: 0.06
Nodes (57): Task 7: Teach the chat assistant to recognize Eircode questions, fastapi_staticfiles, fastapi_templating, Request, _contains_application_ref(), _extract_filters(), _extraction_prompt(), _first_day_last_month() (+49 more)

### Community 11 - "demo_app.py"
Cohesion: 0.09
Nodes (31): Part A — Multi-turn follow-ups, Global constraints, fastapi, fastapi_responses, json, _next_prior(), Ask, index() (+23 more)

### Community 12 - "normalize_dhlgh_row"
Cohesion: 0.18
Nodes (18): _arcgis_date(), _clean_float(), _clean_str(), normalize_dhlgh_row(), DHLGH normalization maps the national ArcGIS Feature Service's `attributes`…, Converts an Esri JSON polygon (`{"rings": [[[x, y], ...], ...]}`) into EWKT…, DHLGH ArcGIS dates arrive as epoch milliseconds (unlike County's DD/MM/YYYY…, _rings_to_wkt() (+10 more)

### Community 13 - "GalwayCityScraper"
Cohesion: 0.06
Nodes (31): ABC, requests, requests_adapters, BaseSource, Path, Return a list of dicts describing available remote items (e.g. PDF links), not…, Download the given items into self.temp_dir, return local paths., Interface every region's source module implements. (+23 more)

### Community 14 - "test_decision_data_exchange.py"
Cohesion: 0.13
Nodes (35): gzip, main(), parse_args(), main(), parse_args(), _add_items(), _apply_fields(), _document_record() (+27 more)

### Community 15 - "galway/decision_documents.py"
Cohesion: 0.24
Nodes (10): dataclasses, http_cookiejar, City document fetcher for Galway City Council decision notices (idocsweb).…, fetch_eplanning_condition_count(), County document fetcher for Galway County Council decision notices and…, Convenience helper to fetch ePlanning condition count., time, urllib_error (+2 more)

### Community 16 - "galway_city.py"
Cohesion: 0.20
Nodes (17): pdfplumber, _clean_cells(), _extract_rows(), _is_boilerplate(), _is_duplicate_header(), _looks_like_header(), _map_column(), _norm() (+9 more)

### Community 17 - "test_web_routes.py"
Cohesion: 0.12
Nodes (6): Task 8: Surface eircode and address in the UI, fastapi_testclient, _cleanup_detail(), _seed_detail(), test_chat_post_returns_answer(), test_detail_page_shows_all_expected_fields()

### Community 18 - "CountyDocFetcher"
Cohesion: 0.17
Nodes (7): CountyDocFetcher, Any, Fetch the HTML document list page for an application ref. Raises ListFetchError…, Fetch PDF bytes for a DocLink. Returns None if body does not start with %PDF., Fetch condition count stated on ePlanning summary page., Polite fetcher for Galway County Council decision notices and ePlanning details., test_fetch_list_raises_when_page_cannot_be_fetched()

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
Cohesion: 0.07
Nodes (58): collections, csv, Phase 0 — Extractor, Self-review notes, Task 1: Notice extractor (pure text → items), glob, skipif, get_metrics_snapshot() (+50 more)

### Community 24 - "test_ingest_decision_documents.py"
Cohesion: 0.07
Nodes (60): Task 4: Ingest CLI, hashlib, random, get_stated_count(), Extract explicit condition/reason count stated on page 1 of County notices., DocFetcher, extract_pdf_layout_text(), ingest_application() (+52 more)

### Community 25 - "parse_question"
Cohesion: 0.11
Nodes (38): parse_question(), date, Resolve a DateRangeRequest to (date_from, date_to, error). date_to is…, resolve_date_range(), parametrize, test_bare_year_and_month_unaffected_by_range_detection(), test_between_span_with_year(), test_between_span_without_year() (+30 more)

### Community 26 - "LLM hallucinated application_type value applied as hard filter (bug)"
Cohesion: 0.50
Nodes (4): LLM hallucinated application_type value applied as hard filter (bug), Chat Search Filter Bugs Implementation Plan, q filter does not match application_ref (bug), Rationale: validate application_type in code, not prompt wording alone

### Community 27 - "Knowledge Graph (graphify-out)"
Cohesion: 0.67
Nodes (4): graphify Repo Rules, Knowledge Graph (graphify-out), Pre-commit Hook (.githooks/pre-commit), Two-Person Team Git Workflow

### Community 28 - "Discovery: Galway County publishes data via public ArcGIS Feature Service"
Cohesion: 0.50
Nodes (4): Discovery: Galway County publishes data via public ArcGIS Feature Service, Real end-to-end smoke test (City + County, live data), Next Steps handoff notes (2026-06-28), Rationale: ArcGIS feed is strictly better than the original PDF plan

### Community 29 - "Decision Reasons & Conditions Implementation Plan"
Cohesion: 0.04
Nodes (45): Decision Reasons & Conditions Implementation Plan, Global Constraints, Parallel tracks (Antigravity, separate prompts; none block Phases 0–4), Parked by the user (2026-11-04), Phase 1 — Storage, Phase 2 — Fetch and ingest (dry run), Phase 3 — Full County run and independent audit, Phase 4 — Chat integration and guardrails (+37 more)

### Community 30 - "Value Proposition"
Cohesion: 0.67
Nodes (3): Competitive Landscape (EirePlan, Precedent.ai), User Personas (Regulatory Planner, Developer/Architect), Value Proposition

### Community 31 - "Risks and Mitigation Register"
Cohesion: 0.67
Nodes (3): Legal and Regulatory Considerations (GDPR), Metrics and KPIs, Risks and Mitigation Register

### Community 32 - "test_decision_documents.py"
Cohesion: 0.20
Nodes (9): Task 3: County document fetcher, list_decision_docs(), Parse document viewer HTML table and extract decision document links. Filters…, read_fixture(), test_condition_count_regex(), open(), test_fetch_pdf_rejects_html(), test_list_decision_docs_filters_types() (+1 more)

### Community 33 - "registry.py"
Cohesion: 0.29
Nodes (8): is_galway_city(), is_galway_county(), derive_market_entities(), Market-entity derivation registry. Metro derivation is deliberately NOT wired…, FakeApplication, test_galway_city_council_maps_to_galway_city(), test_galway_county_council_maps_to_galway_county(), test_unknown_authority_maps_to_empty_list()

### Community 34 - "data.py"
Cohesion: 0.17
Nodes (27): Part B — Relative and range dates, Agent demo: spreadsheet export + stats charts, Open questions for the owner, Part A — Export a list answer to CSV/Excel, Part B — Chart for stats questions, _answer(), count_by_decision(), coverage() (+19 more)

### Community 36 - "Web Dashboard v1 — Design"
Cohesion: 0.67
Nodes (3): Rationale: prioritize credibility/provenance/speed over visual polish, Web Dashboard v1 — Design, Web Dashboard v1 Implementation Plan

### Community 37 - "Structured Location Data: What We Actually Have, and How to Pitch It"
Cohesion: 0.22
Nodes (8): 1. The Finding, in Plain Terms, 2. Current Coverage (Live Data, Verified), 3. Your Question: If We Have the Address, Why Can't We Convert It?, 4. What We Checked, and What It Costs, 5. Recommendation, 6. Vocabulary to Use From Now On, 7. The Pitch-Ready Paragraph, Structured Location Data: What We Actually Have, and How to Pitch It

### Community 43 - "test_agent.py"
Cohesion: 0.26
Nodes (20): answer_question(), _app(), _cleanup(), _doc(), _prior_from(), fixture, Agent answers from the DB only. Synthetic applications and notice text., test_followup_about_a_refused_apps_conditions_does_not_pollute_later_scope() (+12 more)

### Community 44 - "CityDocFetcher"
Cohesion: 0.15
Nodes (11): CityDocFetcher, _extract_viewstate_fields(), ListFetchError, Any, Exception, Polite fetcher for Galway City Council decision notices via idocsweb., Fetch the HTML document list page for an application ref. Runs the two-step…, Fetch PDF bytes for a DocLink. Returns None if the final body does not start… (+3 more)

### Community 46 - "run_city_ingestion"
Cohesion: 0.16
Nodes (15): main(), _match_source_type(), Re-derive which pdf_patterns key matched this filename.…, run_city_ingestion(), load_region_config(), Path, Load a `config/<county>/<region>.yaml` region config file., _cleanup() (+7 more)

### Community 47 - "normalize_row"
Cohesion: 0.19
Nodes (17): _expand_app_type(), _flag_yes(), normalize_row(), _parse_date(), Maps a raw parser row (dict, source-specific keys) into the canonical…, parametrize, test_normalize_row_application_type_matches_county_vocabulary(), test_normalize_row_blank_source_type_flags_for_review() (+9 more)

### Community 94 - "backfill_galway_city_chunked.py"
Cohesion: 0.16
Nodes (16): logging, main(), _match_source_type(), Chunked backfill runner for Galway City: processes the discovered PDF backlog…, run_batch(), Galway City ingestion CLI: discover -> acquire -> parse -> normalize -> resolve…, extract_planning_table(), Path (+8 more)

### Community 95 - "Decision reasons: handoff (2026-11-04)"
Cohesion: 0.13
Nodes (14): Decision reasons: handoff (2026-11-04), How to test, Not in scope here (separate tracks), Open questions for the owner, Original Phase 3 brief (kept for reference; see Status and "Phase 3 results" for what was done), Parser v2 fix (2026-11-17, after the audit), Phase 2 live-run result (100 County apps, seed 42, local DB), Phase 3 results (County, local DB, numbers from SQL) (+6 more)

### Community 96 - "agent.py"
Cohesion: 0.24
Nodes (10): sqlalchemy_engine, _application_answer(), _decision_phrase(), _fmt_date(), _format_range(), Connection, Planning Q&A agent: question -> structured, cited answer. Facts come only from…, Render a resolved (date_from, date_to) back to the user, so a relative or span… (+2 more)

### Community 97 - "test_city_decision_documents.py"
Cohesion: 0.21
Nodes (13): base64, DocLink, list_decision_docs(), Parse the listFiles.aspx document table and extract decision document links.…, FakeOpener, Simulates the idocsweb hop sequence by URL/body pattern., read_fixture(), test_fetch_list_runs_two_step_copyright_postback_and_returns_listfiles_html() (+5 more)

### Community 98 - "ingestion_state.py"
Cohesion: 0.29
Nodes (12): Deletes staged Galway City PDFs from data/galway/city/raw/ once they are older…, get_watermark(), is_file_ingested(), mark_file_ingested(), Session, Persisted incremental-ingestion state: County's OBJECTID watermark and City's…, set_watermark(), test_get_watermark_returns_none_when_unset() (+4 more)

### Community 99 - "ingest_galway_county.py"
Cohesion: 0.28
Nodes (11): main(), Galway County ingestion CLI: discover -> normalize -> resolve -> publish…, run_county_ingestion(), _cleanup(), _fake_records(), A mid-batch failure (OBJECTID 3002) must not block 3003 (a later, successful…, test_dry_run_does_not_write_to_db_or_set_watermark(), test_first_run_ingests_all_and_sets_watermark() (+3 more)

### Community 100 - "pytest"
Cohesion: 0.40
Nodes (3): pytest, fixture, _reset_metrics_counters()

### Community 101 - "ingest_dhlgh.py"
Cohesion: 0.31
Nodes (10): main(), DHLGH ingestion CLI: discover -> normalize_dhlgh_row ->…, run_dhlgh_ingestion(), _cleanup(), _fake_records(), test_dry_run_does_not_write_to_db_or_set_watermark(), test_first_run_ingests_all_and_sets_watermark(), test_forced_failure_does_not_block_later_successes_from_advancing_watermark() (+2 more)

### Community 102 - "File Structure"
Cohesion: 0.21
Nodes (13): File Structure, Task 1: Fix and verify the Eircode extraction regex, Task 2: Add `eircode` to the schema and ORM model, Task 3: Database migration to add the `eircode` column, Task 4: Wire eircode extraction into the normalization pipeline, Task 5: Backfill eircode for existing rows, _extract_address(), _extract_area() (+5 more)

### Community 103 - "backfill_eircode.py"
Cohesion: 0.33
Nodes (7): main(), One-off backfill: populate applications.eircode for existing rows by re-running…, run_backfill(), extract_eircode(), parametrize, test_extract_eircode(), test_extract_eircode_from_county_style_location_field()

### Community 104 - "ApplicationCreate"
Cohesion: 0.36
Nodes (8): pydantic, ApplicationCreate, OtherRegulatoryFlags, BaseModel, test_application_create_accepts_eircode(), test_application_create_eircode_defaults_to_none(), test_application_create_rejects_missing_application_ref(), test_application_create_requires_natural_key()

### Community 105 - "ingest_decision_documents.py"
Cohesion: 0.39
Nodes (7): main(), parse_args(), CLI script for ingesting decision documents and items for Galway County…, test_parse_args_custom(), test_parse_args_defaults(), test_parse_args_skip_known_default_on_and_refresh_turns_it_off(), test_parse_args_until_year()

### Community 106 - "Galway Planning Assistant: demo guide"
Cohesion: 0.29
Nodes (6): Galway Planning Assistant: demo guide, How it answers, How to test (reviewers), Limits to state plainly, Start it (Windows PC used for the crawl), Suggested demo flow

### Community 108 - "DecisionDocument"
Cohesion: 0.19
Nodes (25): Task 2: Models and migration 0006, sqlalchemy_exc, DecisionDocument, DecisionItem, Session, reparse_documents(), _items(), Re-parse stored documents from raw_text. Synthetic notice text only. (+17 more)

### Community 109 - "schemas/application_event.py"
Cohesion: 0.60
Nodes (3): ApplicationEventCreate, BaseModel, test_application_event_create()

### Community 117 - "sqlalchemy"
Cohesion: 0.23
Nodes (12): datetime, DeclarativeBase, geoalchemy2, geoalchemy2_functions, sqlalchemy, sqlalchemy_dialects_postgresql, sqlalchemy_orm, Base (+4 more)

### Community 120 - "search"
Cohesion: 0.21
Nodes (22): Eircode and Address Section Implementation Plan, Global Constraints, Post-plan note: the Eircode Finder website, Review Focus, Task 6: Add `eircode` as a search filter, get_by_natural_key(), Session, search() (+14 more)

### Community 121 - "alembic"
Cohesion: 0.09
Nodes (4): alembic, sqlalchemy_dialects, # NOTE: a GIST spatial index on applications.site_geometry is created, # NOTE: a GIST spatial index on dhlgh_applications.site_geometry is

### Community 122 - "resolve.py"
Cohesion: 0.27
Nodes (13): ApplicationEvent, Session, Resolve stage: dedup applications by the natural key (planning_authority +…, Dedup DHLGH rows by (planning_authority, application_ref) against…, resolve_and_upsert(), resolve_and_upsert_dhlgh(), _cleanup(), test_normalize_resolve_publish_roundtrip() (+5 more)

### Community 123 - "normalize_address"
Cohesion: 0.27
Nodes (11): re, normalize_address(), normalize_address() — cross-source identity matching ladder rung 2 helper (spec…, test_co_galway_variants_all_equivalent(), test_collapses_whitespace(), test_hyphenated_place_name_hyphen_preserved(), test_lowercases_and_strips_punctuation(), test_rd_and_st_abbreviations_expand() (+3 more)

### Community 124 - "core/test_enrich_from_dhlgh.py"
Cohesion: 0.39
Nodes (8): FakeApplication, FakeDHLGH, _make_session_with_rows(), test_ambiguous_match_produces_no_planned_update(), test_match_with_non_null_site_address_produces_no_planned_update_for_that_field(), test_no_match_produces_no_planned_update(), test_rung1_match_with_null_site_address_produces_planned_update(), test_two_distinct_dhlgh_rows_matching_same_application_field_are_both_dropped()

### Community 125 - "push_snapshot.py"
Cohesion: 0.53
Nodes (5): get_cloud_url(), main(), push(), Push a full-replace snapshot of the local database to the hosted read replica.…, row_counts()

### Community 126 - "DateRangeRequest"
Cohesion: 0.50
Nodes (4): DateRangeRequest, _extract_date_range_request(), An unresolved relative/open/span time phrase, found by parse_question but not…, Detect (but do not resolve -- that needs "now") a relative, open-ended, or span…

## Knowledge Gaps
- **142 isolated node(s):** `planning-intelligence`, `run_weekly_ingestion.sh script`, `start_stack.sh script`, `How it answers`, `Start it (Windows PC used for the crawl)` (+137 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 455 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **67 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Logging configuration` connect `DHLGH National Planning Dataset Design Spec` to `sqlalchemy`?**
  _High betweenness centrality (0.071) - this node is a cross-community bridge._
- **Are the 27 inferred relationships involving `DecisionDocument` (e.g. with `Task 2: Models and migration 0006` and `_add_items()`) actually correct?**
  _`DecisionDocument` has 27 INFERRED edges - model-reasoned connections that need verification._
- **Are the 3 inferred relationships involving `parse_notice()` (e.g. with `Self-review notes` and `Task 1: Notice extractor (pure text → items)`) actually correct?**
  _`parse_notice()` has 3 INFERRED edges - model-reasoned connections that need verification._
- **Are the 15 inferred relationships involving `Application` (e.g. with `Task 8: Surface eircode and address in the UI` and `run_backfill()`) actually correct?**
  _`Application` has 15 INFERRED edges - model-reasoned connections that need verification._
- **What connects `planning-intelligence`, `run_weekly_ingestion.sh script`, `start_stack.sh script` to the rest of the system?**
  _142 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `test_matching_ladder.py` be split into smaller, more focused modules?**
  _Cohesion score 0.07982583454281568 - nodes in this community are weakly interconnected._
- **Should `session.py` be split into smaller, more focused modules?**
  _Cohesion score 0.11076923076923077 - nodes in this community are weakly interconnected._