"""Integration & mandatory regression tests for the agent_applications view."""

from datetime import date, datetime
import uuid

import sqlalchemy as sa

from src.agent import data
from src.agent.agent import NOT_IN_RECORDS, answer_question
from src.core.db.session import engine

EXPECTED_VIEW_COLUMNS = [
    "id",
    "planning_authority",
    "application_ref",
    "site_address",
    "site_county",
    "development_description",
    "application_type",
    "planning_status_current",
    "date_received",
    "decision",
    "decision_date",
    "decision_due_date",
    "official_detail_url",
    "source_system",
    "grant_date",
    "withdrawn_date",
    "expiry_date",
    "fi_request_date",
    "fi_received_date",
    "appeal_ref_number",
    "appeal_status",
    "appeal_decision",
    "appeal_decision_date",
    "has_appeal_tracking",
    "has_geometry",
    "has_decision_reasons",
]


def test_agent_applications_view_has_exact_frozen_columns():
    with engine.connect() as conn:
        cols = [
            r[0]
            for r in conn.execute(
                sa.text(
                    """
                    SELECT column_name
                      FROM information_schema.columns
                     WHERE table_schema = 'public'
                       AND table_name = 'agent_applications'
                     ORDER BY ordinal_position
                    """
                )
            )
        ]
    assert cols == EXPECTED_VIEW_COLUMNS


def test_galway_refusal_reasons_byte_identical_old_vs_new_path():
    """Mandatory regression gate: a Galway refused application's decision reasons
    must return byte-identical text and identical application fields through
    agent_applications as through dhlgh_applications directly.

    Seeds its own synthetic DHLGH application + validated decision document in a
    rolled-back transaction rather than depending on a specific real application
    ref existing in the database -- CI runs against a freshly migrated, unseeded
    Postgres container with no ingested rows at all, so a hardcoded real ref
    (e.g. '2660494', present in the shared dev/Neon database this was first
    verified against) would otherwise only pass locally and fail in CI."""
    import uuid as _uuid

    synth_ref = "99887733"
    with engine.connect() as conn:
        trans = conn.begin()
        try:
            app_id = _uuid.uuid4()
            conn.execute(
                sa.text(
                    """
                    INSERT INTO dhlgh_applications (
                        id, planning_authority, source_entity, application_ref,
                        development_description, site_address,
                        application_type, planning_status_current, decision,
                        date_received, decision_date, official_detail_url,
                        source_system, source_ingested_at, raw_payload_json
                    ) VALUES (
                        :id, 'Galway County Council', 'TEST', :ref,
                        'Synthetic test shed', 'Testtown, Co. Galway',
                        'PERMISSION', 'DECIDED', 'REFUSED',
                        :recd, :dec_date, 'https://example.invalid/app',
                        'dhlgh', :now, '{}'::json
                    )
                    """
                ),
                {
                    "id": app_id,
                    "ref": synth_ref,
                    "recd": date(2026, 1, 1),
                    "dec_date": date(2026, 3, 1),
                    "now": datetime(2026, 12, 6, 12, 0, 0),
                },
            )
            doc_id = _uuid.uuid4()
            conn.execute(
                sa.text(
                    """
                    INSERT INTO decision_documents (
                        id, planning_authority, application_ref, dhlgh_application_id,
                        council_doc_id, doc_type, source_url, content_sha256,
                        page_count, extraction_method, raw_text, parser_version,
                        status, stated_count, target_count, parsed_count
                    ) VALUES (
                        :id, 'Galway County Council', :ref, :app_id,
                        '900001', 'notification_of_decision', 'https://example.invalid/900001',
                        :sha, 1, 'pdftotext', 'SYNTHETIC', '2',
                        'validated', 1, 1, 1
                    )
                    """
                ),
                {"id": doc_id, "ref": synth_ref, "app_id": app_id, "sha": "0" * 64},
            )
            conn.execute(
                sa.text(
                    """
                    INSERT INTO decision_items (document_id, item_no, kind, text, reason_text)
                    VALUES (:doc_id, 1, 'refusal_reason', :text, NULL)
                    """
                ),
                {"doc_id": doc_id, "text": "The synthetic quokkas habitat would be harmed."},
            )

            # Old path: query dhlgh_applications directly
            old_rows = conn.execute(
                sa.text(
                    """
                    SELECT a.planning_authority, a.application_ref, a.application_type,
                           a.development_description, a.site_address, a.decision,
                           a.planning_status_current, a.date_received, a.decision_due_date,
                           a.decision_date, a.grant_date, a.withdrawn_date, a.expiry_date,
                           a.fi_request_date, a.fi_received_date, a.appeal_ref_number,
                           a.appeal_status, a.appeal_decision, a.appeal_decision_date,
                           a.official_detail_url
                      FROM dhlgh_applications a
                     WHERE a.application_ref = :ref
                     ORDER BY a.planning_authority
                    """
                ),
                {"ref": synth_ref},
            ).fetchall()
            assert len(old_rows) == 1
            old_app = {k: data._iso(v) for k, v in old_rows[0]._mapping.items()}
            old_source, old_items = data.decision_items(conn, old_app["planning_authority"], synth_ref)
            assert len(old_items) >= 1

            # New path: query via data.find_applications() (backed by agent_applications)
            new_apps = data.find_applications(conn, synth_ref)
            assert len(new_apps) == 1
            new_app = new_apps[0]
            new_source, new_items = data.decision_items(conn, new_app["planning_authority"], synth_ref)

            # Every pre-existing field matches identically
            for key, expected_val in old_app.items():
                assert new_app[key] == expected_val, f"Mismatch on field {key!r}"

            # New capability & county fields are populated accurately for Tier 2 Galway
            assert new_app["site_county"] == "Galway"
            assert new_app["has_appeal_tracking"] is True
            assert new_app["has_decision_reasons"] is True

            # Decision reasons text is byte-identical
            assert new_source == old_source
            assert new_items == old_items
            assert [i["text"].encode("utf-8") for i in new_items] == [
                i["text"].encode("utf-8") for i in old_items
            ]
        finally:
            trans.rollback()


def test_clare_granted_2026_count_matches_direct_sql_and_agent_answer():
    """Clare data in `applications` must be visible to both data.py and
    answer_question('How many applications were granted in Clare in 2026?').

    Seeds its own synthetic Clare application in a rolled-back transaction
    rather than depending on real ingested rows being present -- CI runs
    against a freshly migrated, unseeded Postgres container, so a direct-SQL
    count against real production data (correct against the shared dev/Neon
    database this was first verified against) would otherwise return 0 and
    fail in CI."""
    import uuid as _uuid

    synth_ref = "99887722"
    with engine.connect() as conn:
        trans = conn.begin()
        try:
            conn.execute(
                sa.text(
                    """
                    INSERT INTO applications (
                        id, planning_authority, source_entity, application_ref,
                        applicant_name, site_address, site_county,
                        development_description, application_type,
                        planning_status_current, status_event_type,
                        date_received, decision_date,
                        further_information_flag, protected_structure_flag,
                        eia_eis_flag, other_regulatory_flags,
                        source_system, source_file, source_ingested_at,
                        raw_payload_json, commuter_belt_flag
                    ) VALUES (
                        :id, 'Clare County Council', 'CLARE_COUNTY_COUNCIL', :ref,
                        'Synthetic Applicant', 'Ennis, Co. Clare', 'Clare',
                        'Synthetic granted dwelling', 'PERMISSION',
                        'Granted', 'DECISION_GRANTED',
                        :recd, :dec_date,
                        false, false,
                        false, '{}'::json,
                        'Clare County Council Weekly Lists PDF', 'Granted_test.pdf', :now,
                        '{}'::json, false
                    )
                    """
                ),
                {
                    "id": _uuid.uuid4(),
                    "ref": synth_ref,
                    "recd": date(2026, 8, 1),
                    "dec_date": date(2026, 11, 10),
                    "now": datetime(2026, 12, 6, 12, 0, 0),
                },
            )

            direct_sql_count = conn.execute(
                sa.text(
                    """
                    SELECT count(*)
                      FROM applications
                     WHERE planning_authority = 'Clare County Council'
                       AND (status_event_type = 'DECISION_GRANTED' OR lower(planning_status_current) = 'granted')
                       AND extract(year from decision_date) = 2026
                    """
                )
            ).scalar()
            assert direct_sql_count > 0

            counts = data.count_by_decision(conn, authority="Clare County Council", year=2026)
            assert counts.get("CONDITIONAL", 0) == direct_sql_count

            total_list, rows = data.list_applications(
                conn, authority="Clare County Council", year=2026, decision="CONDITIONAL"
            )
            assert total_list == direct_sql_count
            assert len(rows) > 0
            assert all(r["planning_authority"] == "Clare County Council" for r in rows)
            assert all(r["has_reasons"] is False for r in rows)

            answer = answer_question(conn, "How many applications were granted in Clare in 2026?")
            assert answer["type"] == "count"
            assert answer["parsed"]["authority"] == "Clare County Council"
            assert answer["counts"].get("CONDITIONAL", 0) == direct_sql_count
            assert f"{direct_sql_count:,} applications were granted with conditions" in answer["message"]
        finally:
            trans.rollback()


def test_clare_refused_application_returns_honest_not_in_records_and_capability_flags():
    """A refused Clare application (Tier 1, no decision-documents pipeline) must
    surface has_decision_reasons=False, has_appeal_tracking=False, and the honest
    NOT_IN_RECORDS response without crashing. Runs inside a rolled-back transaction
    so nothing is persisted to the shared DB."""
    synth_ref = "99887766"
    with engine.connect() as conn:
        trans = conn.begin()
        try:
            conn.execute(
                sa.text(
                    """
                    INSERT INTO applications (
                        id, planning_authority, source_entity, application_ref,
                        applicant_name, site_address, site_county,
                        development_description, application_type,
                        planning_status_current, status_event_type,
                        date_received, decision_date,
                        further_information_flag, protected_structure_flag,
                        eia_eis_flag, other_regulatory_flags,
                        source_system, source_file, source_ingested_at,
                        raw_payload_json, commuter_belt_flag
                    ) VALUES (
                        :id, 'Clare County Council', 'CLARE_COUNTY_COUNCIL', :ref,
                        'Synthetic Applicant', 'Ennis, Co. Clare', 'Clare',
                        'Synthetic refused dwelling', 'PERMISSION',
                        'Refused', 'DECISION_REFUSED',
                        :recd, :dec_date,
                        false, false,
                        false, '{}'::json,
                        'Clare County Council Weekly Lists PDF', 'Refused_test.pdf', :now,
                        '{}'::json, false
                    )
                    """
                ),
                {
                    "id": uuid.uuid4(),
                    "ref": synth_ref,
                    "recd": date(2026, 8, 1),
                    "dec_date": date(2026, 11, 10),
                    "now": datetime(2026, 12, 6, 12, 0, 0),
                },
            )

            apps = data.find_applications(conn, synth_ref, "Clare County Council")
            assert len(apps) == 1
            app = apps[0]
            assert app["site_county"] == "Clare"
            assert app["decision"] == "REFUSED"
            assert app["has_appeal_tracking"] is False
            assert app["has_geometry"] is False
            assert app["has_decision_reasons"] is False

            ans = answer_question(conn, f"Why was Clare application {synth_ref} refused?")
            assert ans["type"] == "application"
            assert ans["items"] == []
            assert NOT_IN_RECORDS in ans["message"]
            assert ans["note"]
        finally:
            trans.rollback()


def test_clare_granted_application_does_not_assert_unknown_conditions():
    """A granted Clare application (Tier 1, no decision-documents pipeline) must not
    claim conditions exist that the source never recorded. Clare's weekly PDF lists
    only say 'Granted' -- there is no conditional/unconditional distinction -- so the
    agent must say conditions are simply not recorded by this council's source,
    rather than 'Granted with conditions' followed by 'not in our records' (which
    wrongly implies a notice should exist but is missing). Runs inside a rolled-back
    transaction so nothing is persisted to the shared DB."""
    synth_ref = "99887744"
    with engine.connect() as conn:
        trans = conn.begin()
        try:
            conn.execute(
                sa.text(
                    """
                    INSERT INTO applications (
                        id, planning_authority, source_entity, application_ref,
                        applicant_name, site_address, site_county,
                        development_description, application_type,
                        planning_status_current, status_event_type,
                        date_received, decision_date,
                        further_information_flag, protected_structure_flag,
                        eia_eis_flag, other_regulatory_flags,
                        source_system, source_file, source_ingested_at,
                        raw_payload_json, commuter_belt_flag
                    ) VALUES (
                        :id, 'Clare County Council', 'CLARE_COUNTY_COUNCIL', :ref,
                        'Synthetic Applicant', 'Ennis, Co. Clare', 'Clare',
                        'Synthetic granted dwelling', 'PERMISSION',
                        'Granted', 'DECISION_GRANTED',
                        :recd, :dec_date,
                        false, false,
                        false, '{}'::json,
                        'Clare County Council Weekly Lists PDF', 'Granted_test.pdf', :now,
                        '{}'::json, false
                    )
                    """
                ),
                {
                    "id": uuid.uuid4(),
                    "ref": synth_ref,
                    "recd": date(2026, 8, 1),
                    "dec_date": date(2026, 11, 10),
                    "now": datetime(2026, 12, 6, 12, 0, 0),
                },
            )

            apps = data.find_applications(conn, synth_ref, "Clare County Council")
            assert len(apps) == 1
            app = apps[0]
            assert app["decision"] == "CONDITIONAL"
            assert app["has_appeal_tracking"] is False
            assert app["has_decision_reasons"] is False

            ans = answer_question(conn, f"What conditions apply to {synth_ref}?")
            assert ans["type"] == "application"
            assert ans["items"] == []
            assert "not recorded by this council's source" in ans["message"]
            # Must NOT claim conditions exist but are missing from our records --
            # that would misrepresent a known gap in the source as a lookup failure.
            assert "conditions for this decision are not in our records" not in ans["message"].lower()
        finally:
            trans.rollback()


def test_tier2_takes_precedence_and_sets_has_geometry_true_when_geometry_present():
    """Verify both capability flags (has_appeal_tracking, has_geometry) and
    deduplication when a row exists in both applications and dhlgh_applications.
    Runs inside a rolled-back transaction."""
    synth_ref = "99887755"
    with engine.connect() as conn:
        trans = conn.begin()
        try:
            conn.execute(
                sa.text(
                    """
                    INSERT INTO applications (
                        id, planning_authority, source_entity, application_ref,
                        applicant_name, site_address, site_county,
                        development_description, application_type,
                        planning_status_current, status_event_type,
                        date_received, further_information_flag,
                        protected_structure_flag, eia_eis_flag,
                        other_regulatory_flags, source_system, source_file,
                        source_ingested_at, raw_payload_json, commuter_belt_flag
                    ) VALUES (
                        :id, 'Clare County Council', 'CLARE_COUNTY_COUNCIL', :ref,
                        'Tier 1 Applicant', 'Ennis, Co. Clare', 'Clare',
                        'Tier 1 description', 'PERMISSION',
                        'Received', 'APPLICATION_RECEIVED',
                        :recd, false, false, false, '{}'::json,
                        'Clare County Council Weekly Lists PDF', 't.pdf', :now,
                        '{}'::json, false
                    )
                    """
                ),
                {"id": uuid.uuid4(), "ref": synth_ref, "recd": date(2026, 11, 1), "now": datetime(2026, 12, 6)},
            )
            conn.execute(
                sa.text(
                    """
                    INSERT INTO dhlgh_applications (
                        id, planning_authority, source_entity, application_ref,
                        development_description, site_address, site_geometry,
                        application_type, planning_status_current, decision,
                        date_received, decision_date, source_system,
                        source_ingested_at, raw_payload_json
                    ) VALUES (
                        :id, 'Clare County Council', 'DHLGH_NATIONAL', :ref,
                        'Tier 2 DHLGH description', 'Ennis, Co. Clare',
                        ST_SetSRID(ST_MakePoint(-8.98, 52.84), 4326),
                        'PERMISSION', 'DECIDED', 'CONDITIONAL',
                        :recd, :dec_date, 'DHLGH National Planning Dataset',
                        :now, '{}'::json
                    )
                    """
                ),
                {
                    "id": uuid.uuid4(),
                    "ref": synth_ref,
                    "recd": date(2026, 11, 1),
                    "dec_date": date(2026, 11, 25),
                    "now": datetime(2026, 12, 6),
                },
            )

            apps = data.find_applications(conn, synth_ref, "Clare County Council")
            assert len(apps) == 1
            assert apps[0]["development_description"] == "Tier 2 DHLGH description"
            assert apps[0]["has_appeal_tracking"] is True
            assert apps[0]["has_geometry"] is True
            assert apps[0]["has_decision_reasons"] is False
            assert apps[0]["site_county"] == "Clare"
        finally:
            trans.rollback()
