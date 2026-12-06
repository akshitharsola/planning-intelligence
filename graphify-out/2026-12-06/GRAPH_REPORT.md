# Graph Report - planning-intelligence  (2026-12-06)

## Corpus Check
- 227 files · ~154,923 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 15 file(s) not represented in the graph (top: (none) 9, .example 1, .ini 1)

## Summary
- 1597 nodes · 3641 edges · 143 communities (76 shown, 67 thin omitted)
- Extraction: 93% EXTRACTED · 7% INFERRED · 0% AMBIGUOUS · INFERRED: 246 edges (avg confidence: 0.91)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `e7b12bc5`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- test_matching_ladder.py
- search
- Application
- resolve_date_range
- Ask Planning Intelligence Chat Feature
- Decision reasons Phase 3: how to test
- DHLGH National Planning Dataset Design Spec
- BaseSource
- Base
- BaseModel
- test_chat_service.py
- enrich_from_dhlgh.py
- normalize_dhlgh_row
- BaseSource
- DecisionDocument
- test_city_decision_documents.py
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
- decision_items
- Value Proposition
- Risks and Mitigation Register
- test_fetch_pdf_rejects_html
- derive_market_entities
- data.py
- main.py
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
- normalize_address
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
- pathlib
- Decision reasons: handoff (2026-11-04)
- agent.py
- location.py
- Prior
- run_county_ingestion
- Decision reasons & conditions: design (DRAFT for approval)
- ingestion_state.py
- Pointing your local setup at the shared (Neon) database
- session.py
- normalize_row
- GalwayCityScraper
- Galway Planning Assistant: demo guide
- clare_county.py
- llm_client.py
- demo_app.py
- Rationale: table rendered via partial so it can be swapped to HTMX/fetch later
- Rationale: charts are global, not filter-aware (v1 simplicity)
- Rationale: :path converter verified safe for slash-bearing application_ref
- Rationale: filter inputs are plain text, not dropdowns, in v1
- Rationale: only delete stale files confirmed ingested, never data loss
- normalize_county_row
- sqlalchemy
- DHLGHScraper
- ClareCountyScraper
- alembic
- backfill_galway_city_chunked.py
- normalize_application_ref
- galway/decision_documents.py
- ParsedQuestion
- chat_service.py
- test_dashboard_service.py
- Implementation plan: rules-only parser upgrade (deprecate Ollama as default)
- test_agent_export.py
- GalwayCountyScraper
- test_clare_county_pdf_lines.py
- metrics.py
- Decision brief: should the planning assistant keep using an LLM at all?
- datetime
- test_decision_documents.py
- test_rate_limiter_spaces_requests
- Eircode and Address Section Implementation Plan
- test_fetch_pdf_accepts_valid_pdf
- Connecting to the shared Neon database

## God Nodes (most connected - your core abstractions)
1. `parse_question()` - 105 edges
2. `DecisionDocument` - 55 edges
3. `parse_notice()` - 40 edges
4. `Application` - 37 edges
5. `normalize_row()` - 37 edges
6. `DHLGHApplication` - 33 edges
7. `DecisionItem` - 29 edges
8. `load_region_config()` - 27 edges
9. `answer_question()` - 26 edges
10. `answer_question()` - 26 edges

## Surprising Connections (you probably didn't know these)
- `Phase 6 — Instrument real misses (groundwork for any future Option B)` --references--> `_answer()`  [INFERRED]
  docs/superpowers/plans/2026-12-03-rules-only-parser-upgrade.md → src/agent/agent.py
- `Task 10: Red-team (Antigravity)` --references--> `decision_items()`  [INFERRED]
  docs/superpowers/plans/2026-11-04-decision-reasons.md → src/agent/data.py
- ``decision_items` (one row per condition or refusal reason)` --references--> `decision_items()`  [INFERRED]
  docs/superpowers/specs/2026-11-04-decision-reasons-design.md → src/agent/data.py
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

## Communities (143 total, 67 thin omitted)

### Community 0 - "test_matching_ladder.py"
Cohesion: 0.14
Nodes (36): geoalchemy2_functions, NamedTuple, MatchCandidate, MatchResult, Session, Cross-source identity matching ladder (spec section 9,…, Last-resort fuzzy rung (spec section 9): matches here are surfaced for manual…, run_ladder() (+28 more)

### Community 1 - "search"
Cohesion: 0.30
Nodes (18): Task 6: Add `eircode` as a search filter, get_by_natural_key(), Session, search(), _cleanup(), _insert(), _seed(), test_get_by_natural_key_found() (+10 more)

### Community 2 - "Application"
Cohesion: 0.30
Nodes (16): apply_enrichment_plan(), build_validation_report(), Session, DHLGH cross-source identity matching validation pass (spec section 9,…, Application, DHLGHApplication, _base_application_kwargs(), _base_dhlgh_kwargs() (+8 more)

### Community 3 - "resolve_date_range"
Cohesion: 0.09
Nodes (24): _add_months(), DateRangeRequest, _extract_date_range_request(), _mask(), date, Rule-based question understanding. Deterministic, so the demo never guesses., An unresolved relative/open/span time phrase, found by parse_question but not…, Detect (but do not resolve -- that needs "now") a relative, open-ended, or span… (+16 more)

### Community 4 - "Ask Planning Intelligence Chat Feature"
Cohesion: 0.05
Nodes (45): Task 1: Reject Blank/Missing file_number, Task 2: Unrecognized source_type Fallback (STATUS_UNRECOGNIZED), DHLGH Cross-Source Identity Matching Ladder Plan, Friend-Hosted Ollama (LAN), OLLAMA_BASE_URL Config Switch, Jetson AGX Orin Ollama Hosting, OLLAMA_HOST=0.0.0.0 Binding, "AI Chat Is a Small Thing" - DB/Backend Priority Concern (+37 more)

### Community 5 - "Decision reasons Phase 3: how to test"
Cohesion: 0.22
Nodes (8): 1. Set up, 2. Run the tests, 3. Load the shared data and check it, 4. Check the parser v2 fix, 5. Export round-trip (optional), 6. Small live run (optional, uses the network), Decision reasons Phase 3: how to test, What to decide while reviewing

### Community 6 - "DHLGH National Planning Dataset Design Spec"
Cohesion: 0.07
Nodes (38): parser-dev Subagent, ApplicationCreate validation step, extract_planning_table interface signature, source-onboarding Subagent, docs/source-inventory.md entry, onboard-council Skill, DHLGH Galway source config, Galway City Council source config (+30 more)

### Community 10 - "test_chat_service.py"
Cohesion: 0.22
Nodes (25): answer_question(), Returns {"answer": str, "filters": dict, "applications": list, "total": int}., _cleanup(), FakeLLMClient, RaisingLLMClient, Scripted client: returns queued replies in order, one per .chat() call., _seed(), _seed_with_eircode() (+17 more)

### Community 11 - "enrich_from_dhlgh.py"
Cohesion: 0.22
Nodes (15): build_enrichment_plan(), _drop_conflicting_targets(), _find_matched_candidate(), Session, DHLGH enrichment backfill (spec docs/superpowers/specs/2026-07-28-dhlgh-…, Distinct DHLGH rows can each independently resolve to the same applications…, Re-applies the same equality predicate the winning rung used, to recover which…, FakeApplication (+7 more)

### Community 12 - "normalize_dhlgh_row"
Cohesion: 0.13
Nodes (25): _arcgis_date(), _clean_float(), _clean_str(), normalize_dhlgh_row(), DHLGH normalization maps the national ArcGIS Feature Service's `attributes`…, Converts an Esri JSON polygon (`{"rings": [[[x, y], ...], ...]}`) into EWKT…, DHLGH ArcGIS dates arrive as epoch milliseconds (unlike County's DD/MM/YYYY…, _rings_to_wkt() (+17 more)

### Community 13 - "BaseSource"
Cohesion: 0.16
Nodes (13): ABC, bs4, requests, requests_adapters, BaseSource, Path, Return a list of dicts describing available remote items (e.g. PDF links), not…, Download the given items into self.temp_dir, return local paths. (+5 more)

### Community 14 - "DecisionDocument"
Cohesion: 0.06
Nodes (76): Task 2: Models and migration 0006, gzip, pytest, main(), parse_args(), Export decision_documents + decision_items to a gzipped JSONL file. Usage:…, main(), parse_args() (+68 more)

### Community 15 - "test_city_decision_documents.py"
Cohesion: 0.21
Nodes (13): base64, DocLink, list_decision_docs(), Parse the listFiles.aspx document table and extract decision document links.…, FakeOpener, Simulates the idocsweb hop sequence by URL/body pattern., read_fixture(), test_fetch_list_runs_two_step_copyright_postback_and_returns_listfiles_html() (+5 more)

### Community 16 - "galway_city.py"
Cohesion: 0.20
Nodes (17): pdfplumber, _clean_cells(), _extract_rows(), _is_boilerplate(), _is_duplicate_header(), _looks_like_header(), _map_column(), _norm() (+9 more)

### Community 17 - "test_web_routes.py"
Cohesion: 0.12
Nodes (6): Task 8: Surface eircode and address in the UI, fastapi_testclient, _cleanup_detail(), _seed_detail(), test_chat_post_returns_answer(), test_detail_page_shows_all_expected_fields()

### Community 18 - "CountyDocFetcher"
Cohesion: 0.14
Nodes (13): main(), parse_args(), CLI script for ingesting decision documents and items for Galway County…, CountyDocFetcher, Any, Fetch the HTML document list page for an application ref. Raises ListFetchError…, Fetch PDF bytes for a DocLink. Returns None if body does not start with %PDF., Fetch condition count stated on ePlanning summary page. (+5 more)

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
Nodes (65): collections, csv, Decision Reasons & Conditions Implementation Plan, Parallel tracks (Antigravity, separate prompts; none block Phases 0–4), Parked by the user (2026-11-04), Phase 0 — Extractor, Phase 1 — Storage, Phase 3 — Full County run and independent audit (+57 more)

### Community 24 - "test_ingest_decision_documents.py"
Cohesion: 0.07
Nodes (57): Task 4: Ingest CLI, hashlib, random, DocFetcher, extract_pdf_layout_text(), ingest_application(), ingest_authority(), _ingest_one() (+49 more)

### Community 25 - "parse_question"
Cohesion: 0.07
Nodes (61): parse_question(), parametrize, test_bare_conditions_word_still_triggers_wants_conditions(), test_bare_year_and_month_unaffected_by_range_detection(), test_between_span_with_year(), test_between_span_without_year(), test_conditional_approval_wording_does_not_trigger_wants_conditions(), test_conditional_word_does_not_trigger_wants_conditions() (+53 more)

### Community 26 - "LLM hallucinated application_type value applied as hard filter (bug)"
Cohesion: 0.50
Nodes (4): LLM hallucinated application_type value applied as hard filter (bug), Chat Search Filter Bugs Implementation Plan, q filter does not match application_ref (bug), Rationale: validate application_type in code, not prompt wording alone

### Community 27 - "Knowledge Graph (graphify-out)"
Cohesion: 0.67
Nodes (4): graphify Repo Rules, Knowledge Graph (graphify-out), Pre-commit Hook (.githooks/pre-commit), Two-Person Team Git Workflow

### Community 28 - "Discovery: Galway County publishes data via public ArcGIS Feature Service"
Cohesion: 0.50
Nodes (4): Discovery: Galway County publishes data via public ArcGIS Feature Service, Real end-to-end smoke test (City + County, live data), Next Steps handoff notes (2026-06-28), Rationale: ArcGIS feed is strictly better than the original PDF plan

### Community 29 - "decision_items"
Cohesion: 0.12
Nodes (16): Global Constraints, Agent demo follow-ups: conversation memory + relative dates, Deferred — not part of this plan, Global constraints, Open questions for the owner, Verified separately (2026-12-01, not blocking this plan), Current state (confirmed 2026-12-03), Explicitly out of scope for this plan (+8 more)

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
Cohesion: 0.14
Nodes (29): Part B — Relative and range dates, Agent demo: spreadsheet export + stats charts, Global constraints, Open questions for the owner, Part A — Export a list answer to CSV/Excel, Phase 1 — Onboard one real second council, export_rows(), Every matching row for the given scope, for a CSV download -- never capped like… (+21 more)

### Community 35 - "main.py"
Cohesion: 0.15
Nodes (13): fastapi, fastapi_responses, fastapi_staticfiles, fastapi_templating, Request, application_detail(), chat_ask(), chat_page() (+5 more)

### Community 36 - "Web Dashboard v1 — Design"
Cohesion: 0.67
Nodes (3): Rationale: prioritize credibility/provenance/speed over visual polish, Web Dashboard v1 — Design, Web Dashboard v1 Implementation Plan

### Community 37 - "Structured Location Data: What We Actually Have, and How to Pitch It"
Cohesion: 0.22
Nodes (8): 1. The Finding, in Plain Terms, 2. Current Coverage (Live Data, Verified), 3. Your Question: If We Have the Address, Why Can't We Convert It?, 4. What We Checked, and What It Costs, 5. Recommendation, 6. Vocabulary to Use From Now On, 7. The Pitch-Ready Paragraph, Structured Location Data: What We Actually Have, and How to Pitch It

### Community 43 - "test_agent.py"
Cohesion: 0.22
Nodes (23): Part B — Chart for stats questions, answer_question(), _app(), _cleanup(), _doc(), _prior_from(), fixture, Agent answers from the DB only. Synthetic applications and notice text. (+15 more)

### Community 44 - "CityDocFetcher"
Cohesion: 0.15
Nodes (11): CityDocFetcher, _extract_viewstate_fields(), ListFetchError, Any, Exception, Polite fetcher for Galway City Council decision notices via idocsweb., Fetch the HTML document list page for an application ref. Runs the two-step…, Fetch PDF bytes for a DocLink. Returns None if the final body does not start… (+3 more)

### Community 46 - "ingest_galway_city.py"
Cohesion: 0.24
Nodes (12): main(), _match_source_type(), Galway City ingestion CLI: discover -> acquire -> parse -> normalize -> resolve…, Re-derive which pdf_patterns key matched this filename.…, run_city_ingestion(), is_file_ingested(), _cleanup(), test_file_with_one_bad_row_is_not_marked_ingested_and_retries() (+4 more)

### Community 47 - "normalize_address"
Cohesion: 0.30
Nodes (10): normalize_address(), normalize_address() — cross-source identity matching ladder rung 2 helper (spec…, test_co_galway_variants_all_equivalent(), test_collapses_whitespace(), test_hyphenated_place_name_hyphen_preserved(), test_lowercases_and_strips_punctuation(), test_rd_and_st_abbreviations_expand(), test_standalone_galway_not_dropped_to_empty_string() (+2 more)

### Community 94 - "pathlib"
Cohesion: 0.16
Nodes (13): argparse, functools, logging, pathlib, Deletes staged Galway City PDFs from data/galway/city/raw/ once they are older…, DHLGH ingestion CLI: discover -> normalize_dhlgh_row ->…, Galway County ingestion CLI: discover -> normalize -> resolve -> publish…, Market-entity derivation registry. Loads per-council market memberships from… (+5 more)

### Community 95 - "Decision reasons: handoff (2026-11-04)"
Cohesion: 0.13
Nodes (14): Decision reasons: handoff (2026-11-04), How to test, Not in scope here (separate tracks), Open questions for the owner, Original Phase 3 brief (kept for reference; see Status and "Phase 3 results" for what was done), Parser v2 fix (2026-11-17, after the audit), Phase 2 live-run result (100 County apps, seed 42, local DB), Phase 3 results (County, local DB, numbers from SQL) (+6 more)

### Community 96 - "agent.py"
Cohesion: 0.16
Nodes (21): json, sqlalchemy_engine, _answer(), _application_answer(), _decision_phrase(), _fmt_date(), _format_range(), _log_miss() (+13 more)

### Community 97 - "location.py"
Cohesion: 0.21
Nodes (13): Task 4: Wire eircode extraction into the normalization pipeline, Task 5: Backfill eircode for existing rows, _extract_address(), _extract_area(), extract_eircode(), extract_location(), _looks_like_address(), Location extraction for Galway descriptions — ported from duffy's… (+5 more)

### Community 98 - "Prior"
Cohesion: 0.14
Nodes (16): Ask, Export, PriorIn, BaseModel, post, The previous turn's `next_prior`, resent as-is by the client. The server stays…, Exports the SAME scope the client already has as that answer's `next_prior`,…, Prior (+8 more)

### Community 99 - "run_county_ingestion"
Cohesion: 0.32
Nodes (10): main(), run_county_ingestion(), _cleanup(), _fake_records(), A mid-batch failure (OBJECTID 3002) must not block 3003 (a later, successful…, test_dry_run_does_not_write_to_db_or_set_watermark(), test_first_run_ingests_all_and_sets_watermark(), test_forced_failure_does_not_block_later_successes_from_advancing_watermark() (+2 more)

### Community 100 - "Decision reasons & conditions: design (DRAFT for approval)"
Cohesion: 0.13
Nodes (14): Anti-goals, Calls I made (change any), `decision_documents` (one row per downloaded notice), `decision_items` (one row per condition or refusal reason), Decision reasons & conditions: design (DRAFT for approval), Evidence it works (spike, offline), Extraction job (scope for the plan), Goals (+6 more)

### Community 101 - "ingestion_state.py"
Cohesion: 0.19
Nodes (19): main(), run_dhlgh_ingestion(), get_watermark(), mark_file_ingested(), Session, Persisted incremental-ingestion state: County's OBJECTID watermark and City's…, set_watermark(), _cleanup() (+11 more)

### Community 102 - "Pointing your local setup at the shared (Neon) database"
Cohesion: 0.29
Nodes (6): 1. Get the connection string, 2. Set up the repo (same as the normal setup, with one difference), 3. Run things directly — skip `start_stack.sh`, 4. What "stale until the next push" means, Pointing your local setup at the shared (Neon) database, What you can't do

### Community 103 - "session.py"
Cohesion: 0.13
Nodes (10): get_database_url(), dotenv, main(), One-off backfill: populate applications.eircode for existing rows by re-running…, run_backfill(), get_cloud_url(), main(), push() (+2 more)

### Community 104 - "normalize_row"
Cohesion: 0.14
Nodes (23): _derive_county(), _expand_app_type(), _flag_yes(), normalize_row(), Maps a raw parser row (dict, source-specific keys) into the canonical…, Return the county name from region_config['county'], falling back to stripping…, parametrize, test_normalize_row_clare_additional_source_types() (+15 more)

### Community 105 - "GalwayCityScraper"
Cohesion: 0.25
Nodes (6): GalwayCityScraper, Path, Session, Galway City Council weekly planning lists scraper. Ported from duffy's…, test_build_local_path_uses_temp_dir(), test_normalise_week_handles_dot_date_ranges()

### Community 106 - "Galway Planning Assistant: demo guide"
Cohesion: 0.29
Nodes (6): Galway Planning Assistant: demo guide, How it answers, How to test (reviewers), Limits to state plainly, Start it (Windows PC used for the crawl), Suggested demo flow

### Community 108 - "clare_county.py"
Cohesion: 0.18
Nodes (17): _clean_cells(), _extract_rows(), _is_boilerplate(), _is_continuation_row(), _is_duplicate_header(), _is_summary_row(), _looks_like_header(), _map_column() (+9 more)

### Community 109 - "llm_client.py"
Cohesion: 0.13
Nodes (15): extract_json(), get_llm_client(), HostedApiClient, LLMClient, OllamaClient, Protocol, Pluggable LLM backend for the chat feature. LLM_BACKEND env var selects the…, Send a system + user prompt, return the model's raw text reply. (+7 more)

### Community 110 - "demo_app.py"
Cohesion: 0.19
Nodes (9): os, index(), info(), get, Standalone demo web app for the planning Q&A agent (separate from src/web).…, make_ollama_interpreter(), ollama_available(), Optional Ollama step: turn a free-form question into search filters. The model… (+1 more)

### Community 116 - "normalize_county_row"
Cohesion: 0.20
Nodes (17): _arcgis_date(), _clean_str(), _derive_status(), normalize_county_row(), County normalization maps Galway County Council's ArcGIS Feature Service…, ArcGIS dates here are DD/MM/YYYY strings; reject null-sentinel values., test_normalize_county_row_appeal_granted(), test_normalize_county_row_appeal_refused() (+9 more)

### Community 117 - "sqlalchemy"
Cohesion: 0.22
Nodes (14): DeclarativeBase, geoalchemy2, sqlalchemy, sqlalchemy_dialects_postgresql, sqlalchemy_orm, Base, ApplicationEvent, Resolve stage: dedup applications by the natural key (planning_authority +… (+6 more)

### Community 118 - "DHLGHScraper"
Cohesion: 0.27
Nodes (9): DHLGHScraper, Session, _response(), test_acquire_is_passthrough(), test_discover_geometry_is_attached_when_present(), test_discover_includes_planning_authority_filter_in_where_clause(), fake_get(), test_discover_paginates_until_short_page() (+1 more)

### Community 120 - "ClareCountyScraper"
Cohesion: 0.17
Nodes (11): ClareCountyScraper, date, Path, Session, Discover available weekly planning-list PDFs within lookback_months., Download the discovered PDFs into self.temp_dir, returning saved paths., Extract matched PDF link metadata from the Clare planning-lists HTML., test_build_local_path_uses_year_and_zero_padded_week() (+3 more)

### Community 121 - "alembic"
Cohesion: 0.09
Nodes (4): alembic, sqlalchemy_dialects, # NOTE: a GIST spatial index on applications.site_geometry is created, # NOTE: a GIST spatial index on dhlgh_applications.site_geometry is

### Community 122 - "backfill_galway_city_chunked.py"
Cohesion: 0.23
Nodes (12): main(), _match_source_type(), Chunked backfill runner for Galway City: processes the discovered PDF backlog…, run_batch(), extract_planning_table(), Path, Open a PDF and extract all table rows as a list of dicts keyed by column_map's…, publish() (+4 more)

### Community 123 - "normalize_application_ref"
Cohesion: 0.27
Nodes (10): normalize_application_ref(), normalize_application_ref() — cross-source identity matching ladder rung 1…, Returns the normalized ref string, or None (NORMALIZE_FAILED) if no known rule…, Fixture table from spec section 9.1 (docs/superpowers/specs/2026-07-10-dhlgh-…, test_already_normalized_city_ref_is_idempotent(), test_blank_input_cannot_normalize(), test_city_2660243_normalizes_to_slashed_form(), test_county_163_cannot_normalize() (+2 more)

### Community 124 - "galway/decision_documents.py"
Cohesion: 0.29
Nodes (9): dataclasses, http_cookiejar, re, City document fetcher for Galway City Council decision notices (idocsweb).…, County document fetcher for Galway County Council decision notices and…, time, urllib_error, urllib_parse (+1 more)

### Community 125 - "ParsedQuestion"
Cohesion: 0.15
Nodes (16): Part A — Multi-turn follow-ups, Phase 2 — Span-masking refactor of `parse_question()`, Phase 3 — Generalize the agent layer, _next_prior(), interpret(), merge_llm_filters(), Fill only what the rules left empty, and only with values that pass validation.…, _apply_prior() (+8 more)

### Community 126 - "chat_service.py"
Cohesion: 0.16
Nodes (21): File Structure, Task 1: Fix and verify the Eircode extraction regex, Task 2: Add `eircode` to the schema and ORM model, Task 3: Database migration to add the `eircode` column, Task 7: Teach the chat assistant to recognize Eircode questions, _contains_application_ref(), _extract_filters(), _extraction_prompt() (+13 more)

### Community 127 - "test_dashboard_service.py"
Cohesion: 0.33
Nodes (14): get_distinct_authorities(), get_monthly_counts(), get_status_breakdown(), get_summary(), get_type_breakdown(), Session, dashboard(), _cleanup() (+6 more)

### Community 128 - "Implementation plan: rules-only parser upgrade (deprecate Ollama as default)"
Cohesion: 0.17
Nodes (11): Implementation plan: rules-only parser upgrade (deprecate Ollama as default), Phase 1 — Turn Ollama off by default, Phase 3 — Strict, synonym-only topic extraction, Phase 4 — Regression test suite, Phase 5 — Deprecate, don't delete, the LLM path, Phase 6 — Instrument real misses (groundwork for any future Option B), Rough effort estimate, Scope (+3 more)

### Community 129 - "test_agent_export.py"
Cohesion: 0.20
Nodes (12): io, Planning Q&A agent prototype (standalone; does not touch src/web or the chat…, _app(), _cleanup(), _doc(), fixture, CSV export: the uncapped data.py query paths, agent.export_rows, and the…, test_export_route_escapes_commas_and_quotes_and_newlines_in_free_text() (+4 more)

### Community 130 - "GalwayCountyScraper"
Cohesion: 0.33
Nodes (6): GalwayCountyScraper, Session, _response(), test_acquire_is_passthrough(), test_discover_paginates_until_short_page(), test_discover_stops_on_empty_page()

### Community 131 - "test_clare_county_pdf_lines.py"
Cohesion: 0.21
Nodes (15): extract_planning_table(), Path, Open a Clare weekly-list PDF and extract all table rows as a list of dicts…, is_plausible_application_row(), Reject rows that don't look like real planning applications. Guards against…, clare_config(), fixture, parametrize (+7 more)

### Community 132 - "metrics.py"
Cohesion: 0.29
Nodes (6): get_metrics_snapshot(), Minimal ingestion KPIs: rows ingested per run, per-region parser error…, record_ingestion_run(), fixture, _reset_metrics_counters(), test_record_ingestion_run_increments_counters()

### Community 133 - "Decision brief: should the planning assistant keep using an LLM at all?"
Cohesion: 0.18
Nodes (10): 1. Project scope (what this assistant has to do), 2. Why an LLM is in the pipeline at all today, 3. Why we are now reconsidering it, 4. What "removing it" would actually require, 5. Recommendation, 6. Concrete next steps to "get the questionnaire work done" without the LLM, Decision brief: should the planning assistant keep using an LLM at all?, Option A — Delete the LLM layer, extend the rules (+2 more)

### Community 134 - "datetime"
Cohesion: 0.19
Nodes (13): datetime, pydantic, ApplicationCreate, ApplicationEventCreate, BaseModel, OtherRegulatoryFlags, BaseModel, test_application_event_create() (+5 more)

### Community 135 - "test_decision_documents.py"
Cohesion: 0.27
Nodes (8): fetch_eplanning_condition_count(), list_decision_docs(), Convenience helper to fetch ePlanning condition count., Parse document viewer HTML table and extract decision document links. Filters…, read_fixture(), test_fetch_list_raises_when_page_cannot_be_fetched(), test_list_decision_docs_filters_types(), test_list_decision_docs_final_grant()

### Community 137 - "Eircode and Address Section Implementation Plan"
Cohesion: 0.40
Nodes (4): Eircode and Address Section Implementation Plan, Global Constraints, Post-plan note: the Eircode Finder website, Review Focus

### Community 140 - "Connecting to the shared Neon database"
Cohesion: 0.40
Nodes (4): Connecting to the shared Neon database, Getting the connection string, Notes, Setting it up locally

## Knowledge Gaps
- **164 isolated node(s):** `planning-intelligence`, `run_weekly_ingestion.sh script`, `start_stack.sh script`, `How it answers`, `Start it (Windows PC used for the crawl)` (+159 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 511 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **67 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `decision_items()` connect `decision_items` to `agent.py`, `data.py`, `Decision reasons & conditions: design (DRAFT for approval)`, `parse_notice`?**
  _High betweenness centrality (0.049) - this node is a cross-community bridge._
- **Why does `Logging configuration` connect `DHLGH National Planning Dataset Design Spec` to `sqlalchemy`?**
  _High betweenness centrality (0.044) - this node is a cross-community bridge._
- **Are the 5 inferred relationships involving `parse_question()` (e.g. with `Phase 2 — Span-masking refactor of `parse_question()`` and `Rough effort estimate`) actually correct?**
  _`parse_question()` has 5 INFERRED edges - model-reasoned connections that need verification._
- **Are the 27 inferred relationships involving `DecisionDocument` (e.g. with `Task 2: Models and migration 0006` and `_add_items()`) actually correct?**
  _`DecisionDocument` has 27 INFERRED edges - model-reasoned connections that need verification._
- **Are the 3 inferred relationships involving `parse_notice()` (e.g. with `Self-review notes` and `Task 1: Notice extractor (pure text → items)`) actually correct?**
  _`parse_notice()` has 3 INFERRED edges - model-reasoned connections that need verification._
- **Are the 15 inferred relationships involving `Application` (e.g. with `Task 8: Surface eircode and address in the UI` and `run_backfill()`) actually correct?**
  _`Application` has 15 INFERRED edges - model-reasoned connections that need verification._
- **What connects `planning-intelligence`, `run_weekly_ingestion.sh script`, `start_stack.sh script` to the rest of the system?**
  _164 weakly-connected nodes found - possible documentation gaps or missing edges._