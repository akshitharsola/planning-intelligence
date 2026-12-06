from datetime import date
from pathlib import Path

import pytest

from src.core.schemas.application_event import EVENT_TYPES
from src.pipelines.discover import load_region_config
from src.pipelines.normalize import normalize_row

REPO_ROOT = Path(__file__).resolve().parents[3]
CLARE_CONFIG_PATH = REPO_ROOT / "config" / "clare" / "county.yaml"
GALWAY_CITY_CONFIG_PATH = REPO_ROOT / "config" / "galway" / "city.yaml"


def test_normalize_row_clare_sets_county_and_source_system():
    clare_config = load_region_config(CLARE_CONFIG_PATH)
    raw_row = {
        "file_number": "26/323",
        "applicant": "Michael Lynch",
        "app_type": "P",
        "date_received": "23/11/2026",
        "description": "to build a single storey extension Manusmore Clarecastle Co. Clare",
        "eis": "",
        "protected_structure": "N",
        "ipc_licence": "N",
        "waste_licence": "N",
    }
    app = normalize_row(
        raw_row,
        source_type="received",
        region_config=clare_config,
        source_file="Received291126.pdf",
    )
    assert app.planning_authority == "Clare County Council"
    assert app.source_entity == "CLARE_COUNTY_COUNCIL"
    assert app.site_county == "Clare"
    assert app.site_locality is None
    assert app.source_system == "Clare County Council Weekly Lists PDF"
    assert app.planning_status_current == "Received"
    assert app.status_event_type == "APPLICATION_RECEIVED"
    assert app.date_received == date(2026, 11, 23)


def test_normalize_row_galway_city_has_no_regression():
    galway_config = load_region_config(GALWAY_CITY_CONFIG_PATH)
    raw_row = {
        "file_number": "26/60159",
        "applicant": "John Smith",
        "app_type": "P",
        "date_received": "02/03/2026",
        "description": "Construction of extension at 19 Monivea Road Mervue Galway",
        "eis": "N",
        "protected_structure": "N",
    }
    app = normalize_row(
        raw_row,
        source_type="received",
        region_config=galway_config,
        source_file="Weekly Lists - Planning Applications Received.pdf",
    )
    assert app.site_county == "Galway"
    assert app.site_locality == "Mervue"
    assert app.source_system == "Galway City Council Weekly Lists PDF"
    assert app.planning_status_current == "Received"
    assert app.status_event_type == "APPLICATION_RECEIVED"


def test_normalize_row_county_falls_back_to_planning_authority_when_key_omitted():
    minimal_config = {
        "source_entity": "GALWAY_CITY_COUNCIL",
        "planning_authority": "Galway City Council",
    }
    raw_row = {
        "file_number": "24/1234",
        "applicant": "Jane Doe",
        "app_type": "P",
        "description": "Extension at Salthill Galway",
    }
    app = normalize_row(
        raw_row,
        source_type="received",
        region_config=minimal_config,
        source_file="test.pdf",
    )
    assert app.site_county == "Galway"
    assert app.site_locality == "Salthill"


@pytest.mark.parametrize(
    ("source_type", "expected_status", "expected_event"),
    [
        ("withdrawn", "Withdrawn", "APPLICATION_WITHDRAWN"),
        ("appeals_lodged", "Appeal Lodged", "APPEAL_LODGED"),
        ("decisions_notified", "Appeal Decision Notified", "APPEAL_DECIDED"),
    ],
)
def test_normalize_row_clare_additional_source_types(
    source_type, expected_status, expected_event
):
    clare_config = load_region_config(CLARE_CONFIG_PATH)
    raw_row = {
        "file_number": "26/325",
        "applicant": "Gerard Lynch",
        "app_type": "R",
        "date_received": "24/11/2026",
        "description": "RETAIN change of use Ennis Co. Clare",
    }
    app = normalize_row(
        raw_row,
        source_type=source_type,
        region_config=clare_config,
        source_file="test.pdf",
    )
    assert app.planning_status_current == expected_status
    assert app.status_event_type == expected_event
    assert app.status_event_type in EVENT_TYPES
    assert app.site_county == "Clare"
