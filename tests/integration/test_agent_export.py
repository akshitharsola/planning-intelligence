"""CSV export: the uncapped data.py query paths, agent.export_rows, and the /api/export route.

Synthetic applications (same REFS pattern as test_agent.py), so this needs the real DB.
"""

import csv
import io
from datetime import date

import pytest
import sqlalchemy as sa
from fastapi.testclient import TestClient

from src.agent import data
from src.agent.agent import export_rows
from src.agent.demo_app import app
from src.agent.question import Prior
from src.core.db.session import SessionLocal, engine
from src.core.models.decision_document import DecisionDocument
from src.core.models.decision_item import DecisionItem
from src.core.models.dhlgh_application import DHLGHApplication

COUNTY = "Galway County Council"
REFS = ("99999911", "99999912", "99999913")

client = TestClient(app)


def _cleanup():
    s = SessionLocal()
    try:
        s.execute(sa.text("DELETE FROM decision_documents WHERE application_ref IN :r").bindparams(sa.bindparam("r", expanding=True)), {"r": list(REFS)})
        s.execute(sa.text("DELETE FROM dhlgh_applications WHERE application_ref IN :r").bindparams(sa.bindparam("r", expanding=True)), {"r": list(REFS)})
        s.commit()
    finally:
        s.close()


@pytest.fixture(autouse=True)
def cleanup():
    _cleanup()
    yield
    _cleanup()


def _app(s, ref, decision, address="Testtown, Co. Galway", description="of a synthetic test shed", when=date(2026, 3, 1)):
    a = DHLGHApplication(planning_authority=COUNTY, source_entity="TEST", application_ref=ref,
                         development_description=description, site_address=address,
                         planning_status_current="DECIDED", decision=decision, application_type="PERMISSION",
                         date_received=date(2025, 12, 1), decision_date=when, source_system="dhlgh")
    s.add(a); s.flush()
    return a


def _doc(s, app_row, doc_id, items, kind):
    d = DecisionDocument(planning_authority=app_row.planning_authority, application_ref=app_row.application_ref,
                         dhlgh_application_id=app_row.id, council_doc_id=doc_id, doc_type="notification_of_decision",
                         source_url=f"https://example.invalid/{doc_id}", content_sha256="0" * 64, page_count=1,
                         extraction_method="pdftotext", raw_text="SYNTHETIC", parser_version="2", status="validated",
                         stated_count=len(items), target_count=len(items), parsed_count=len(items))
    s.add(d); s.flush()
    for n, (text, reason) in enumerate(items, 1):
        s.add(DecisionItem(document_id=d.id, item_no=n, kind=kind, text=text, reason_text=reason))
    return d


def test_list_applications_uncapped_returns_every_row_not_just_the_preview():
    s = SessionLocal()
    try:
        for ref in REFS:
            _app(s, ref, "REFUSED")
        s.commit()
    finally:
        s.close()
    with engine.connect() as c:
        total, rows = data.list_applications(c, COUNTY, 2026, "REFUSED", "Testtown", limit=2)
        total_all, rows_all = data.list_applications(c, COUNTY, 2026, "REFUSED", "Testtown", limit=None)
    assert total == total_all == len(REFS)
    assert len(rows) == 2          # capped preview, as before
    assert len(rows_all) == len(REFS)  # uncapped export path returns everything


def test_export_rows_list_type_returns_application_rows():
    s = SessionLocal()
    try:
        _app(s, REFS[0], "REFUSED")
        s.commit()
    finally:
        s.close()
    with engine.connect() as c:
        scope = Prior(authority=COUNTY, year=2026, decision="REFUSED", place="Testtown")
        kind, rows = export_rows(c, scope, "list")
    assert kind == "applications"
    assert [r["application_ref"] for r in rows] == [REFS[0]]


def test_export_rows_search_type_returns_item_rows_for_every_match():
    s = SessionLocal()
    try:
        a1 = _app(s, REFS[0], "REFUSED")
        a2 = _app(s, REFS[1], "REFUSED")
        _doc(s, a1, "800101", [("Concerns about wastewater treatment capacity.", None)], "refusal_reason")
        _doc(s, a2, "800102", [("Unrelated reason about traffic.", None)], "refusal_reason")
        s.commit()
    finally:
        s.close()
    with engine.connect() as c:
        scope = Prior(authority=COUNTY, year=2026, decision="REFUSED", place="Testtown", topic_groups=[["wastewater"]])
        kind, rows = export_rows(c, scope, "search")
    assert kind == "items"
    assert [r["application_ref"] for r in rows] == [REFS[0]]


def test_export_rows_reasons_list_type_returns_one_row_per_item():
    s = SessionLocal()
    try:
        a1 = _app(s, REFS[0], "REFUSED")
        _doc(s, a1, "800201", [("Reason one.", None), ("Reason two.", None)], "refusal_reason")
        s.commit()
    finally:
        s.close()
    with engine.connect() as c:
        scope = Prior(authority=COUNTY, year=2026, decision="REFUSED", place="Testtown")
        kind, rows = export_rows(c, scope, "reasons_list")
    assert kind == "items"
    assert len(rows) == 2
    assert {r["item_no"] for r in rows} == {1, 2}
    assert all(r["application_ref"] == REFS[0] for r in rows)


def test_export_route_escapes_commas_and_quotes_and_newlines_in_free_text():
    # Review focus from docs/superpowers/plans/2026-12-03-export-and-charts.md Part A: reason
    # text and addresses are free text from council PDFs and can contain commas, quotes, or
    # newlines -- must use the stdlib csv writer (never hand-rolled joining), or a file opened
    # in Excel silently misaligns columns.
    s = SessionLocal()
    try:
        _app(s, REFS[0], "REFUSED", address='Odd, "Address" Ltd, Testtown, Co. Galway',
             description='Contains a "quote", a comma, and a\nnewline.')
        s.commit()
    finally:
        s.close()
    body = {"scope": {"authority": COUNTY, "year": 2026, "decision": "REFUSED", "place": "Testtown"}, "response_type": "list"}
    resp = client.post("/api/export", json=body)
    assert resp.status_code == 200
    assert resp.headers["content-type"].startswith("text/csv")
    rows = list(csv.reader(io.StringIO(resp.text)))
    header, data_row = rows[0], rows[1]
    assert data_row[header.index("application_ref")] == REFS[0]
    assert data_row[header.index("site_address")] == 'Odd, "Address" Ltd, Testtown, Co. Galway'
    assert data_row[header.index("development_description")] == 'Contains a "quote", a comma, and a\nnewline.'


def test_export_route_with_no_matches_returns_header_only():
    body = {"scope": {"authority": COUNTY, "year": 1999, "decision": "REFUSED", "place": "Testtown"}, "response_type": "list"}
    resp = client.post("/api/export", json=body)
    assert resp.status_code == 200
    rows = list(csv.reader(io.StringIO(resp.text)))
    assert len(rows) == 1  # header only, no data rows
