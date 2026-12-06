"""Offline unit tests for the agent_applications view contract and capability flags."""

import importlib.util
from pathlib import Path
import re

from src.agent import data as data_module
from src.agent.agent import NOT_IN_RECORDS, _answer
from src.agent.question import parse_question

REPO_ROOT = Path(__file__).resolve().parents[3]
MIGRATION_PATH = (
    REPO_ROOT
    / "src"
    / "core"
    / "db"
    / "migrations"
    / "versions"
    / "0007_create_agent_applications_view.py"
)
DATA_PY_PATH = REPO_ROOT / "src" / "agent" / "data.py"

EXPECTED_FROZEN_COLUMNS = {
    # 13 Core fields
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
    # 10 Extra APP_COLUMNS fields
    "id",
    "grant_date",
    "withdrawn_date",
    "expiry_date",
    "fi_request_date",
    "fi_received_date",
    "appeal_ref_number",
    "appeal_status",
    "appeal_decision",
    "appeal_decision_date",
    # 3 Capability flags
    "has_appeal_tracking",
    "has_geometry",
    "has_decision_reasons",
}


def _load_migration_module():
    spec = importlib.util.spec_from_file_location("mig_0007", MIGRATION_PATH)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_migration_0007_revises_0006_and_exposes_exact_frozen_columns():
    mod = _load_migration_module()
    assert mod.revision == "0007"
    assert mod.down_revision == "0006"

    sql = mod.CREATE_VIEW_SQL
    assert "CREATE OR REPLACE VIEW agent_applications AS" in sql
    assert "UNION ALL" in sql

    # Verify both UNION ALL branches project the exact 26 frozen columns
    parts = sql.split("UNION ALL")
    assert len(parts) == 2
    for idx, branch in enumerate(parts):
        # Extract top-level SELECT list up to the branch's main FROM
        select_match = re.search(r"SELECT\s+(.*?)\nFROM\s+(?:dhlgh_applications|applications)\b", branch, re.S)
        assert select_match, f"Could not parse SELECT list of branch {idx}"
        select_body = select_match.group(1)

        # Split by top-level commas (outside parentheses)
        cols = []
        depth = 0
        cur = []
        for ch in select_body:
            if ch == "(":
                depth += 1
            elif ch == ")":
                depth -= 1
            if ch == "," and depth == 0:
                cols.append("".join(cur).strip())
                cur = []
            else:
                cur.append(ch)
        if cur:
            cols.append("".join(cur).strip())

        names = []
        for expr in cols:
            m_as = re.search(r"\bAS\s+([a-z_]+)\s*$", expr, re.I)
            if m_as:
                names.append(m_as.group(1).lower())
            else:
                names.append(expr.rsplit(".", 1)[-1].strip().lower())

        assert len(names) == len(EXPECTED_FROZEN_COLUMNS) == 26
        assert set(names) == EXPECTED_FROZEN_COLUMNS


def test_data_py_queries_agent_applications_not_dhlgh_applications():
    source = DATA_PY_PATH.read_text(encoding="utf-8")
    assert "FROM agent_applications" in source
    assert "JOIN agent_applications" in source
    assert "FROM dhlgh_applications" not in source
    assert "JOIN dhlgh_applications" not in source
    # Join-key stability: decision_documents still joins on (planning_authority, application_ref)
    assert "a.planning_authority = d.planning_authority" in source
    assert "a.application_ref = d.application_ref" in source


def test_agent_surfaces_both_tiers_and_degrades_honestly_for_clare_refusal(monkeypatch):
    galway_row = {
        "planning_authority": "Galway County Council",
        "application_ref": "2660494",
        "site_county": "Galway",
        "decision": "REFUSED",
        "decision_date": "2026-11-03",
        "planning_status_current": "APPLICATION FINALISED",
        "has_appeal_tracking": True,
        "has_geometry": True,
        "has_decision_reasons": True,
    }
    clare_row = {
        "planning_authority": "Clare County Council",
        "application_ref": "26/60540",
        "site_county": "Clare",
        "decision": "REFUSED",
        "decision_date": "2026-11-10",
        "planning_status_current": "Refused",
        "has_appeal_tracking": False,
        "has_geometry": False,
        "has_decision_reasons": False,
    }

    def fake_find(conn, ref, auth=None):
        if ref == "2660494":
            return [galway_row]
        if ref in ("26/60540", "60540"):
            return [clare_row]
        return []

    def fake_items(conn, auth, ref):
        if auth == "Galway County Council" and ref == "2660494":
            return (
                {"doc_type": "Notification of Decision", "source_url": "https://example.invalid/1"},
                [{"item_no": 1, "kind": "refusal_reason", "text": "Galway reason 1.", "reason_text": None}],
            )
        return None, []

    monkeypatch.setattr(data_module, "find_applications", fake_find)
    monkeypatch.setattr(data_module, "decision_items", fake_items)
    monkeypatch.setattr(data_module, "document_statuses", lambda conn, auth, ref: [])

    # Tier 2 (Galway): returns quoted reason and capability flags True
    r_galway = _answer(None, parse_question("Why was application 2660494 refused?"))
    assert r_galway["type"] == "application"
    assert r_galway["application"]["has_appeal_tracking"] is True
    assert r_galway["application"]["has_geometry"] is True
    assert r_galway["application"]["has_decision_reasons"] is True
    assert [i["text"] for i in r_galway["items"]] == ["Galway reason 1."]

    # Tier 1 (Clare): returns honest "not in our records" path, flags False, no crash
    r_clare = _answer(None, parse_question("Why was Clare application 60540 refused?"))
    assert r_clare["type"] == "application"
    assert r_clare["application"]["has_appeal_tracking"] is False
    assert r_clare["application"]["has_geometry"] is False
    assert r_clare["application"]["has_decision_reasons"] is False
    assert r_clare["items"] == []
    assert NOT_IN_RECORDS in r_clare["message"]
    assert r_clare["note"]
