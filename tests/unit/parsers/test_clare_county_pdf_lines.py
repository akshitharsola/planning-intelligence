from datetime import date, datetime
from pathlib import Path
import re

import pytest

from src.core.schemas.application import ApplicationCreate, OtherRegulatoryFlags
from src.parsers.pdf_lines.clare_county import (
    _is_boilerplate,
    _map_column,
    _normalise_rows,
    extract_planning_table,
)
from src.pipelines.discover import load_region_config
from src.pipelines.normalize import is_plausible_application_row, normalize_row

REPO_ROOT = Path(__file__).resolve().parents[3]
CONFIG_PATH = REPO_ROOT / "config" / "clare" / "county.yaml"
SAMPLES_DIR = REPO_ROOT / "data" / "clare" / "county" / "temp" / "samples"
SAMPLE_WEEK_48 = SAMPLES_DIR / "Received291126.pdf"
SAMPLE_WEEK_47 = SAMPLES_DIR / "Received221126.pdf"
SAMPLE_GRANTED_WEEK_48 = SAMPLES_DIR / "Granted291126.pdf"

_APP_TYPE_CODES = {
    "P": "PERMISSION",
    "R": "RETENTION",
    "O": "OUTLINE PERMISSION",
    "E": "EXTENSION OF DURATION",
    "C": "PERMISSION CONSEQUENT",
}


@pytest.fixture(scope="module")
def clare_config() -> dict:
    return load_region_config(CONFIG_PATH)


def test_map_column_exact_and_fallback(clare_config):
    col_map = clare_config["column_map"]
    assert _map_column("FILE\nNUMBER", col_map) == "file_number"
    assert _map_column("APPLICANTS NAME", col_map) == "applicant"
    assert _map_column("APP.\nTYPE", col_map) == "app_type"
    assert _map_column("DATE\nRECEIVED", col_map) == "date_received"
    assert _map_column("DEVELOPMENT DESCRIPTION AND LOCATION", col_map) == "description"
    assert _map_column("EIS\nRECD.", col_map) == "eis"
    assert _map_column("PROT.\nSTRU", col_map) == "protected_structure"
    assert _map_column("IPC\nLIC.", col_map) == "ipc_licence"
    assert _map_column("WASTE\nLIC.", col_map) == "waste_licence"
    assert _map_column("", col_map) == "_unnamed"
    assert _map_column("   ", col_map) == "_unnamed"


def test_is_boilerplate_detects_clare_legal_notices():
    assert _is_boilerplate("under section 95 of the Act of 2024 the applications for permission")
    assert _is_boilerplate("requirements of the Data Protection Acts 1998 to 2018")
    assert _is_boilerplate("*** END OF REPORT ***")
    assert not _is_boilerplate("to build a dwelling house, garage, Manusmore, Clarecastle, Co. Clare")


def test_normalise_rows_merges_multipage_continuation_row(clare_config):
    raw_rows = [
        ["FILE NUMBER", "APPLICANTS NAME", "APP. TYPE", "DATE RECEIVED",
         "DEVELOPMENT DESCRIPTION AND LOCATION", "EIS RECD.", "PROT. STRU",
         "IPC LIC.", "WASTE LIC."],
        ["26/8019", "Clare County Council", "P", "25/11/2026",
         "redevelopment of Lisdoonvarna Square", "", "N", "N", "N"],
        ["", "", "", "", "The Square Lisdoonvarna Co. Clare", "", "", "", ""],
        ["26/60767", "Kevin Quinn", "R", "23/11/2026",
         "RETAIN Attic conversion", "", "N", "N", "N"],
    ]
    records = _normalise_rows(raw_rows, clare_config["column_map"])
    assert len(records) == 2
    assert records[0]["file_number"] == "26/8019"
    assert records[0]["description"] == (
        "redevelopment of Lisdoonvarna Square The Square Lisdoonvarna Co. Clare"
    )
    assert records[1]["file_number"] == "26/60767"


@pytest.mark.parametrize(
    ("sample_path", "expected_rows"),
    [
        (SAMPLE_WEEK_48, 37),
        (SAMPLE_WEEK_47, 37),
    ],
)
def test_extract_planning_table_against_real_samples(clare_config, sample_path, expected_rows):
    assert sample_path.exists(), f"Missing downloaded sample PDF: {sample_path}"
    col_map = clare_config["column_map"]
    valid_target_keys = set(col_map.values())

    records = extract_planning_table(sample_path, col_map)
    assert len(records) == expected_rows

    expected_received_keys = {
        "file_number",
        "applicant",
        "app_type",
        "date_received",
        "description",
        "eis",
        "protected_structure",
        "ipc_licence",
        "waste_licence",
    }
    for row in records:
        assert set(row.keys()) == expected_received_keys
        assert set(row.keys()).issubset(valid_target_keys)
        assert re.fullmatch(r"\d{2}/\d+", row["file_number"]), f"Unexpected file_number: {row['file_number']}"
        assert row["applicant"].strip()
        assert re.fullmatch(r"\d{2}/\d{2}/\d{4}", row["date_received"])
        assert row["description"].strip()
        assert row["app_type"] in _APP_TYPE_CODES


def test_real_sample_multipage_continuations_preserved(clare_config):
    records_w48 = extract_planning_table(SAMPLE_WEEK_48, clare_config["column_map"])
    by_fn_w48 = {r["file_number"]: r for r in records_w48}
    assert "The Square Lisdoonvarna Co. Clare" in by_fn_w48["26/8019"]["description"]

    records_w47 = extract_planning_table(SAMPLE_WEEK_47, clare_config["column_map"])
    by_fn_w47 = {r["file_number"]: r for r in records_w47}
    assert "The Square Lisdoonvarna Co. Clare" in by_fn_w47["26/8017"]["description"]
    assert "Drumcliff Road Ennis Co. Clare" in by_fn_w47["26/8018"]["description"]


def test_extracted_rows_validate_against_application_create_schema(clare_config):
    records = extract_planning_table(SAMPLE_WEEK_48, clare_config["column_map"])
    assert records

    for row in records:
        app = ApplicationCreate(
            planning_authority=clare_config["planning_authority"],
            source_entity=clare_config["source_entity"],
            application_ref=row["file_number"],
            applicant_name=row["applicant"],
            site_county="Clare",
            development_description=row["description"],
            application_type=_APP_TYPE_CODES.get(row["app_type"], row["app_type"]),
            planning_status_current="Received",
            status_event_type="APPLICATION_RECEIVED",
            date_received=datetime.strptime(row["date_received"], "%d/%m/%Y").date(),
            protected_structure_flag=row["protected_structure"].upper() == "Y",
            eia_eis_flag=row["eis"].upper() == "Y",
            other_regulatory_flags=OtherRegulatoryFlags(
                ipc_licence=row["ipc_licence"].upper() == "Y",
                waste_licence=row["waste_licence"].upper() == "Y",
            ),
            source_system="Clare County Weekly Lists PDF",
            source_file=SAMPLE_WEEK_48.name,
            raw_payload_json=row,
        )
        assert app.planning_authority == "Clare County Council"
        assert app.application_ref == row["file_number"]


def test_extract_planning_table_against_real_granted_sample(clare_config):
    assert SAMPLE_GRANTED_WEEK_48.exists(), f"Missing downloaded sample PDF: {SAMPLE_GRANTED_WEEK_48}"
    col_map = clare_config["column_map"]
    valid_target_keys = set(col_map.values())

    records = extract_planning_table(SAMPLE_GRANTED_WEEK_48, col_map)
    assert len(records) == 22

    expected_granted_keys = {
        "file_number",
        "applicant",
        "app_type",
        "date_received",
        "description",
        "mo_date",
        "mo_number",
    }
    for row in records:
        assert set(row.keys()) == expected_granted_keys
        assert set(row.keys()).issubset(valid_target_keys)
        assert re.fullmatch(r"\d{2}/\d+", row["file_number"])
        assert row["applicant"].strip()
        assert re.fullmatch(r"\d{2}/\d{2}/\d{4}", row["date_received"])
        assert re.fullmatch(r"\d{2}/\d{2}/\d{4}", row["mo_date"])
        assert row["mo_number"].isdigit()

    by_fn = {r["file_number"]: r for r in records}
    assert by_fn["25/60812"]["applicant"] == "Fergal Cleary"
    assert by_fn["25/60812"]["mo_date"] == "24/11/2026"
    assert by_fn["25/60812"]["mo_number"] == "88981"
    assert by_fn["26/60666"]["applicant"] == "Clare Marts Ltd"
    assert by_fn["26/60666"]["mo_date"] == "27/11/2026"
    assert by_fn["26/60666"]["mo_number"] == "89009"

    # End-to-end normalization check on every real Granted row
    for row in records:
        app = normalize_row(
            row,
            source_type="granted",
            region_config=clare_config,
            source_file=SAMPLE_GRANTED_WEEK_48.name,
        )
        assert is_plausible_application_row(app)
        assert app.site_county == "Clare"
        assert app.planning_status_current == "Granted"
        assert app.status_event_type == "DECISION_GRANTED"
        assert app.decision_date is not None
        assert app.source_system == "Clare County Council Weekly Lists PDF"

    first_app = normalize_row(
        by_fn["25/60812"],
        source_type="granted",
        region_config=clare_config,
        source_file=SAMPLE_GRANTED_WEEK_48.name,
    )
    assert first_app.decision_date == date(2026, 11, 24)
    assert first_app.date_received == date(2025, 12, 18)


def test_real_clare_eircode_extracted_during_normalization(clare_config):
    records = extract_planning_table(SAMPLE_WEEK_48, clare_config["column_map"])
    by_fn = {r["file_number"]: r for r in records}
    app = normalize_row(
        by_fn["26/325"],
        source_type="received",
        region_config=clare_config,
        source_file=SAMPLE_WEEK_48.name,
    )
    assert app.eircode == "V95YF25"
    assert app.site_county == "Clare"


@pytest.mark.parametrize(
    ("source_type", "filename", "expected_rows", "expected_status", "expected_event"),
    [
        ("refused", "Refused151126.pdf", 1, "Refused", "DECISION_REFUSED"),
        ("withdrawn", "Withdrawn291126.pdf", 3, "Withdrawn", "APPLICATION_WITHDRAWN"),
        ("invalid", "Invalid151126.pdf", 4, "Invalid", "APPLICATION_INVALID"),
        ("further_recd", "Furtherinforec291126.pdf", 5, "Further Info", "FURTHER_INFORMATION_RECEIVED"),
        ("further_reqd", "Furtherinforeq291126.pdf", 9, "Further Info", "FURTHER_INFORMATION_REQUESTED"),
        ("appeals_lodged", "AppealLodged291126.pdf", 1, "Appeal Lodged", "APPEAL_LODGED"),
        ("decisions_notified", "Decisionnotified221126.pdf", 2, "Appeal Decision Notified", "APPEAL_DECIDED"),
    ],
)
def test_extract_and_normalize_all_remaining_clare_categories(
    clare_config, source_type, filename, expected_rows, expected_status, expected_event
):
    sample_path = SAMPLES_DIR / filename
    assert sample_path.exists(), f"Missing downloaded sample PDF: {sample_path}"
    col_map = clare_config["column_map"]
    valid_target_keys = set(col_map.values()) | {"_unnamed"}

    records = extract_planning_table(sample_path, col_map)
    assert len(records) == expected_rows

    for row in records:
        assert set(row.keys()).issubset(valid_target_keys), (
            f"Unmapped keys in {filename}: {set(row.keys()) - valid_target_keys}"
        )
        assert re.fullmatch(r"\d{2}/\d+", row["file_number"])
        app = normalize_row(
            row,
            source_type=source_type,
            region_config=clare_config,
            source_file=filename,
        )
        assert is_plausible_application_row(app)
        assert app.site_county == "Clare"
        assert app.planning_status_current == expected_status
        assert app.status_event_type == expected_event
        assert app.source_system == "Clare County Council Weekly Lists PDF"


def test_clare_withdrawn_and_appeal_specific_field_mappings(clare_config):
    col_map = clare_config["column_map"]

    # Withdrawn: summary control-report box must be excluded, APPN. RECEIVED
    # must map to date_received, and multi-page continuation on 26/8017 merged.
    withdrawn = extract_planning_table(SAMPLES_DIR / "Withdrawn291126.pdf", col_map)
    assert len(withdrawn) == 3
    by_fn_w = {r["file_number"]: r for r in withdrawn}
    assert by_fn_w["26/8017"]["date_received"] == "20/11/2026"
    assert by_fn_w["26/8017"]["withdrawn_date"] == "23/11/2026"
    assert "The Square Lisdoonvarna Co. Clare" in by_fn_w["26/8017"]["description"]
    w_app = normalize_row(
        by_fn_w["26/8017"],
        source_type="withdrawn",
        region_config=clare_config,
        source_file="Withdrawn291126.pdf",
    )
    assert w_app.date_received == date(2026, 11, 20)

    # Further Information Requested: APPN. RECEIVED maps to date_received.
    fi_req = extract_planning_table(SAMPLES_DIR / "Furtherinforeq291126.pdf", col_map)
    by_fn_fi = {r["file_number"]: r for r in fi_req}
    assert by_fn_fi["26/60636"]["date_received"] == "30/09/2026"
    assert by_fn_fi["26/60636"]["fi_req_date"] == "23/11/2026"
    fi_app = normalize_row(
        by_fn_fi["26/60636"],
        source_type="further_reqd",
        region_config=clare_config,
        source_file="Furtherinforeq291126.pdf",
    )
    assert fi_app.date_received == date(2026, 9, 30)
    assert fi_app.further_information_flag is True

    # Appeals Lodged: DECISION DATE must map to decision_date (not "decision").
    appeals = extract_planning_table(SAMPLES_DIR / "AppealLodged291126.pdf", col_map)
    assert appeals[0]["file_number"] == "26/60584"
    assert appeals[0]["decision_date"] == "29/10/2026"
    assert appeals[0]["la_decision"] == "C"
    assert appeals[0]["appeal_date"] == "23/11/2026"
    ap_app = normalize_row(
        appeals[0],
        source_type="appeals_lodged",
        region_config=clare_config,
        source_file="AppealLodged291126.pdf",
    )
    assert ap_app.decision_date == date(2026, 10, 29)

    # Decisions Notified: DECISION DATE and DECISION must stay distinct.
    dec_notified = extract_planning_table(SAMPLES_DIR / "Decisionnotified221126.pdf", col_map)
    assert dec_notified[0]["file_number"] == "26/60148"
    assert dec_notified[0]["decision_date"] == "05/05/2026"
    assert dec_notified[0]["appeal_decision_date"] == "18/11/2026"
    assert dec_notified[0]["decision"] == "MODIFIED"
    dn_app = normalize_row(
        dec_notified[0],
        source_type="decisions_notified",
        region_config=clare_config,
        source_file="Decisionnotified221126.pdf",
    )
    assert dn_app.decision_date == date(2026, 5, 5)
