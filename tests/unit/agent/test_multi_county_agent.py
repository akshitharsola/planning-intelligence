"""Multi-county question parsing, span-masking, scoping, and neutral-copy tests."""

import pytest

from src.agent import data as data_module
from src.agent import demo_app, llm
from src.agent.agent import _answer
from src.agent.question import CITY, COUNTY, parse_question

CLARE = "Clare County Council"


@pytest.mark.parametrize("text", [
    "Refused applications in Clare County Council",
    "Refused applications in Clare County",
    "Refused applications in County Clare",
    "Refused applications in Co. Clare",
    "Refused applications in Co Clare",
    "Refused applications in Clare",
    "In Clare, refused applications in 2026",
    "Clare County Council application 26323",
])
def test_clare_council_names_resolve_to_clare_county_council(text):
    q = parse_question(text)
    assert q.authority == CLARE
    assert q.evidence.get("authority") == "explicit"


@pytest.mark.parametrize("text,expected", [
    ("Refused applications in Galway City Council", CITY),
    ("Refused applications in Galway City", CITY),
    ("Refused applications in City of Galway", CITY),
    ("city application 22179", CITY),
    ("Refused applications in Galway County Council", COUNTY),
    ("Refused applications in Galway County", COUNTY),
    ("Refused applications in County Galway", COUNTY),
    ("Refused applications in Co. Galway", COUNTY),
    ("County application 2447", COUNTY),
    # Bare "Galway" is ambiguous between Galway City and Galway County -> None
    ("Show granted applications in Galway", None),
])
def test_galway_city_and_county_phrasing_regressions(text, expected):
    assert parse_question(text).authority == expected


def test_council_name_does_not_leak_into_topic_terms_or_place():
    # Without span-masking, "clare" is not in STOPWORDS so it would leak into
    # q.topic_terms (and into q.place on "in Clare" / "in County Clare").
    q1 = parse_question("In Clare, refusals about wastewater")
    assert q1.authority == CLARE
    assert q1.place is None
    assert q1.topic_terms == ["wastewater"]

    q2 = parse_question("Refusals about flooding in County Clare in 2026")
    assert q2.authority == CLARE
    assert q2.place is None
    assert q2.year == 2026
    assert q2.topic_terms == ["flooding"]

    q3 = parse_question("Reasons for applications refused in March in Clare County")
    assert q3.authority == CLARE
    assert q3.place is None
    assert q3.month == 3
    assert q3.topic_terms == []


def test_council_name_alongside_real_place_preserves_both():
    q1 = parse_question("Refused applications in Ennis in Clare")
    assert q1.authority == CLARE
    assert q1.place == "Ennis"
    assert q1.topic_terms == []

    q2 = parse_question("Refused applications in Clare near Ennis")
    assert q2.authority == CLARE
    assert q2.place == "Ennis"
    assert q2.topic_terms == []

    q3 = parse_question("Refused applications in Ennis, Co. Clare")
    assert q3.authority == CLARE
    assert q3.place == "Ennis"
    assert q3.topic_terms == []


def test_clare_prefix_inside_town_name_does_not_false_match_council():
    # "Clarecastle" is a town in Co. Clare -- word boundaries prevent matching "Clare".
    q = parse_question("Refused applications in Clarecastle in 2026")
    assert q.authority is None
    assert q.place == "Clarecastle"
    assert q.topic_terms == []


def test_data_filters_scope_clare_authority_sql():
    where, params = data_module._filters(
        authority=CLARE, year=2026, decision="REFUSED", place=None
    )
    assert "a.planning_authority = :auth" in where
    assert params["auth"] == CLARE


def test_clare_scoped_query_only_returns_clare_rows_and_does_not_exclude_galway(monkeypatch):
    fake_rows = [
        {"planning_authority": CLARE, "application_ref": "26/323", "decision": "REFUSED", "decision_date": "2026-11-23"},
        {"planning_authority": COUNTY, "application_ref": "26/601", "decision": "REFUSED", "decision_date": "2026-11-23"},
    ]
    seen_authorities = []

    def fake_list_applications(conn, authority=None, year=None, decision=None, place=None, **kwargs):
        seen_authorities.append(authority)
        matched = [r for r in fake_rows if authority is None or r["planning_authority"] == authority]
        return len(matched), matched

    monkeypatch.setattr(data_module, "list_applications", fake_list_applications)

    r_clare = _answer(None, parse_question("Refused applications in Clare in 2026"))
    assert r_clare["type"] == "list"
    assert r_clare["total"] == 1
    assert [row["planning_authority"] for row in r_clare["results"]] == [CLARE]
    assert "(Clare County Council)" in r_clare["message"]
    assert "Galway" not in r_clare["message"]

    r_galway = _answer(None, parse_question("Refused applications in Galway County in 2026"))
    assert r_galway["type"] == "list"
    assert r_galway["total"] == 1
    assert [row["planning_authority"] for row in r_galway["results"]] == [COUNTY]

    r_all = _answer(None, parse_question("Refused applications in 2026"))
    assert r_all["type"] == "list"
    assert r_all["total"] == 2
    assert "(all councils)" in r_all["message"]
    assert "Galway" not in r_all["message"]

    assert seen_authorities == [CLARE, COUNTY, None]


def test_clarify_names_actual_matched_councils_dynamically(monkeypatch):
    monkeypatch.setattr(
        data_module,
        "find_applications",
        lambda conn, ref, auth=None: [
            {"planning_authority": CLARE, "application_ref": ref},
            {"planning_authority": COUNTY, "application_ref": ref},
        ],
    )

    r = _answer(None, parse_question("application 26601"))
    assert r["type"] == "clarify"
    assert f"both {CLARE} and {COUNTY}" in r["message"]
    assert r["suggestions"] == [f"{CLARE} application 26601", f"{COUNTY} application 26601"]
    # Each generated suggestion must parse back cleanly to its target authority.
    assert parse_question(r["suggestions"][0]).authority == CLARE
    assert parse_question(r["suggestions"][1]).authority == COUNTY


def test_clarify_handles_three_or_more_councils(monkeypatch):
    monkeypatch.setattr(
        data_module,
        "find_applications",
        lambda conn, ref, auth=None: [
            {"planning_authority": CLARE, "application_ref": ref},
            {"planning_authority": CITY, "application_ref": ref},
            {"planning_authority": COUNTY, "application_ref": ref},
        ],
    )

    r = _answer(None, parse_question("application 26601"))
    assert r["type"] == "clarify"
    assert "multiple councils" in r["message"]
    assert CLARE in r["message"] and CITY in r["message"] and COUNTY in r["message"]
    assert len(r["suggestions"]) == 3


def test_neutral_copy_across_agent_demo_app_and_llm(monkeypatch):
    assert "Galway" not in demo_app.app.title
    assert "Galway" not in llm.PROMPT

    monkeypatch.setattr(data_module, "find_applications", lambda *a, **k: [])
    r_nf = _answer(None, parse_question("application 999999"))
    assert r_nf["type"] == "not_found"
    assert "Galway" not in r_nf["message"]

    monkeypatch.setattr(data_module, "count_by_decision", lambda *a, **k: {"REFUSED": 4})
    r_cnt = _answer(None, parse_question("How many applications were refused in 2026?"))
    assert "Galway" not in r_cnt["message"]
    assert "across all councils" in r_cnt["message"]

    monkeypatch.setattr(data_module, "search_items", lambda *a, **k: (0, []))
    r_zero = _answer(None, parse_question("Refusals about wastewater in 2026"))
    assert "Galway" not in r_zero["message"]
    assert "Galway" not in (r_zero.get("note") or "")
    r_tcnt = _answer(None, parse_question("How many refusals mention wastewater in 2026?"))
    assert "Galway" not in (r_tcnt.get("note") or "")

    monkeypatch.setattr(data_module, "items_for_scope", lambda *a, **k: (5, 2, []))
    r_reasons = _answer(None, parse_question("Reasons for applications refused in 2026"))
    assert "Galway" not in r_reasons["message"]
    assert "Galway" not in (r_reasons.get("note") or "")
