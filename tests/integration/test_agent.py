"""Agent answers from the DB only. Synthetic applications and notice text."""

from datetime import date, timedelta

import pytest
import sqlalchemy as sa

from src.agent import data
from src.agent.agent import NOT_IN_RECORDS, answer_question
from src.core.db.session import SessionLocal, engine
from src.core.models.decision_document import DecisionDocument
from src.core.models.decision_item import DecisionItem
from src.core.models.dhlgh_application import DHLGHApplication

COUNTY, CITY = "Galway County Council", "Galway City Council"
REFS = ("99999901", "99999902", "99999903", "99999904")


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


def _app(s, ref, decision, authority=COUNTY, when=date(2026, 3, 1)):
    a = DHLGHApplication(planning_authority=authority, source_entity="TEST", application_ref=ref,
                         development_description="of a synthetic test shed", site_address="Testtown, Co. Galway",
                         planning_status_current="DECIDED", decision=decision, application_type="PERMISSION",
                         date_received=date(2025, 12, 1), decision_date=when, source_system="dhlgh")
    s.add(a); s.flush()
    return a


def _doc(s, app, doc_id, status, items, kind):
    d = DecisionDocument(planning_authority=app.planning_authority, application_ref=app.application_ref,
                         dhlgh_application_id=app.id, council_doc_id=doc_id, doc_type="notification_of_decision",
                         source_url=f"https://example.invalid/{doc_id}", content_sha256="0" * 64, page_count=1,
                         extraction_method="pdftotext", raw_text="SYNTHETIC", parser_version="2", status=status,
                         stated_count=len(items), target_count=len(items), parsed_count=len(items))
    s.add(d); s.flush()
    for n, (text, reason) in enumerate(items, 1):
        s.add(DecisionItem(document_id=d.id, item_no=n, kind=kind, text=text, reason_text=reason))
    return d


def test_refused_application_returns_verbatim_reasons_with_source():
    s = SessionLocal()
    try:
        a = _app(s, REFS[0], "REFUSED")
        _doc(s, a, "800001", "validated", [("The quokkas habitat would be harmed.", None), ("Second synthetic reason.", None)], "refusal_reason")
        s.commit()
    finally:
        s.close()
    with engine.connect() as c:
        r = answer_question(c, f"Why was {REFS[0]} refused?")
    assert r["type"] == "application"
    assert [i["text"] for i in r["items"]] == ["The quokkas habitat would be harmed.", "Second synthetic reason."]
    assert r["source"]["source_url"] == "https://example.invalid/800001"
    assert "2 reasons for refusal" in r["message"]


def test_latest_validated_document_is_used_and_unvalidated_never_shown():
    s = SessionLocal()
    try:
        a = _app(s, REFS[1], "CONDITIONAL")
        _doc(s, a, "800010", "validated", [("Old condition.", "Old reason.")], "condition")
        _doc(s, a, "800011", "validated", [("New condition.", "In the interest of clarity.")], "condition")
        _doc(s, a, "800012", "count_mismatch", [("Unchecked condition.", None)], "condition")
        s.commit()
    finally:
        s.close()
    with engine.connect() as c:
        r = answer_question(c, f"conditions for {REFS[1]}")
    assert [i["text"] for i in r["items"]] == ["New condition."]
    assert r["items"][0]["reason_text"] == "In the interest of clarity."


def test_no_validated_document_says_not_in_records():
    s = SessionLocal()
    try:
        a = _app(s, REFS[2], "REFUSED")
        _doc(s, a, "800020", "count_mismatch", [("Unchecked reason.", None)], "refusal_reason")
        s.commit()
    finally:
        s.close()
    with engine.connect() as c:
        r = answer_question(c, f"why was {REFS[2]} refused")
    assert r["items"] == []
    assert NOT_IN_RECORDS in r["message"]
    assert "count" in r["note"]
    assert "Unchecked" not in str(r)


def test_same_ref_in_city_and_county_asks_which():
    s = SessionLocal()
    try:
        _app(s, REFS[3], "REFUSED", COUNTY)
        _app(s, REFS[3], "CONDITIONAL", CITY)
        s.commit()
    finally:
        s.close()
    with engine.connect() as c:
        r = answer_question(c, f"application {REFS[3]}")
        assert r["type"] == "clarify"
        r2 = answer_question(c, f"City application {REFS[3]}")
        assert r2["type"] == "application" and r2["application"]["planning_authority"] == CITY


def test_topic_search_finds_synthetic_reason():
    s = SessionLocal()
    try:
        a = _app(s, REFS[0], "REFUSED")
        _doc(s, a, "800030", "validated", [("The quokkas habitat would be harmed.", None)], "refusal_reason")
        s.commit()
    finally:
        s.close()
    with engine.connect() as c:
        r = answer_question(c, "refusals about quokkas")
    assert r["type"] == "search" and r["total"] == 1
    assert r["results"][0]["application_ref"] == REFS[0]
    assert "<<quokkas>>" in r["results"][0]["snippet"]


def test_count_response_has_the_shape_the_chart_renders_from():
    # Contract test, not a visual one (chart rendering is client-side JS in demo.html, hard to
    # unit test meaningfully without a browser harness -- see
    # docs/superpowers/plans/2026-12-03-export-and-charts.md Part B). The chart reads `counts`
    # as a flat {DECISION: int} dict with 2+ non-zero entries when it should draw bars, and a
    # single-key dict ("matching applications") when it should draw nothing -- this locks that
    # shape so a future change to agent.py can't silently break demo.html's countChart().
    s = SessionLocal()
    try:
        _app(s, REFS[0], "REFUSED")
        _app(s, REFS[1], "CONDITIONAL")
        s.commit()
    finally:
        s.close()
    with engine.connect() as c:
        multi = answer_question(c, "statistics for applications in Testtown")
        assert multi["type"] == "count"
        assert isinstance(multi["counts"], dict)
        assert set(multi["counts"]) >= {"REFUSED", "CONDITIONAL"}
        assert all(isinstance(v, int) for v in multi["counts"].values())

        single = answer_question(c, "how many refusals mention road safety")
        assert single["type"] == "count"
        assert list(single["counts"].keys()) == ["matching applications"]


def test_refused_and_accepted_returns_a_combined_list_not_a_bogus_zero_result():
    # Confirmed live 2026-12-03: "refused and accepted applications" used to fall through to
    # decision=None with "accepted"/"want" leaking into topic_terms, producing a false
    # "No checked reasons or conditions mention..." zero-result search answer instead of a
    # combined list of both decisions.
    s = SessionLocal()
    try:
        _app(s, REFS[0], "REFUSED")
        _app(s, REFS[1], "CONDITIONAL")
        s.commit()
    finally:
        s.close()
    with engine.connect() as c:
        r = answer_question(c, "I want list of refused and accepted applications in Testtown")
    assert r["type"] == "list"
    assert r["total"] == 2
    assert {row["application_ref"] for row in r["results"]} == {REFS[0], REFS[1]}
    assert {row["decision"] for row in r["results"]} == {"REFUSED", "CONDITIONAL"}
    assert r["next_prior"]["decisions"] == ["REFUSED", "CONDITIONAL", "UNCONDITIONAL"]


def test_unknown_reference_and_unknown_place():
    with engine.connect() as c:
        assert answer_question(c, "why was 99999909 refused")["type"] == "not_found"
        assert answer_question(c, "refusals in Zzyzxville")["type"] == "not_found"


def test_reasons_for_a_month_lists_applications_with_their_items():
    s = SessionLocal()
    try:
        a = _app(s, REFS[0], "REFUSED", when=date(2031, 3, 15))
        _doc(s, a, "800040", "validated", [("Synthetic March reason.", None)], "refusal_reason")
        _app(s, REFS[1], "REFUSED", when=date(2031, 3, 20))  # no checked text
        s.commit()
    finally:
        s.close()
    with engine.connect() as c:
        r = answer_question(c, "Tell me reasons for applications refused in March 2031 in Galway county")
    assert r["type"] == "reasons_list"
    assert r["total"] == 2
    assert [x["application_ref"] for x in r["results"]] == [REFS[0]]
    assert r["results"][0]["items"][0]["text"] == "Synthetic March reason."
    assert "available for 1 of them" in r["message"]


def test_last_n_months_narrows_to_a_window_instead_of_returning_everything():
    # The real DB may already hold other applications with their own decision_date values,
    # and the anchor for "last N months" is the latest decision_date in the WHOLE table (see
    # data.latest_decision_date), not wall-clock "now". So this test can't hardcode its own
    # dates -- it reads the anchor first and places its synthetic rows relative to it.
    #
    # `anchor_row` is planted explicitly at the pre-existing anchor (or today(), on an empty
    # DB) so this test's own rows never themselves become the new max -- they are always
    # safely BEFORE the anchor the feature resolves against. Without it, on an empty DB,
    # `inside` would become the new max and the next read's anchor would land exactly on
    # `inside` itself, making `inside < date_to` fail since date_to is exclusive (a real bug
    # caught while writing this test).
    with engine.connect() as c:
        anchor = data.latest_decision_date(c) or date.today()
    inside = anchor - timedelta(days=10)       # within "last 2 months" of `anchor`
    outside = anchor - timedelta(days=200)     # well before it
    s = SessionLocal()
    try:
        _app(s, REFS[0], "REFUSED", when=inside)
        _app(s, REFS[1], "REFUSED", when=outside)
        _app(s, REFS[2], "REFUSED", when=anchor)  # anchor_row: keeps `anchor` the DB's actual max
        s.commit()
    finally:
        s.close()
    with engine.connect() as c:
        r = answer_question(c, "how many applications were refused in the last 2 months")
    date_from, date_to = date.fromisoformat(r["parsed"]["date_from"]), date.fromisoformat(r["parsed"]["date_to"])
    # Check the resolved window directly against the two dates we planted, rather than via
    # list_applications' own limit/ordering -- a dev DB loaded with real DHLGH data (as CI's
    # and a local dev DB both can be) may have far more than `limit` refusals in this window,
    # crowding the synthetic rows out of a bounded list even though the window logic is right.
    assert date_from <= inside < date_to     # REFS[0]'s date falls inside the resolved window
    assert not (date_from <= outside < date_to)  # REFS[1]'s date correctly falls outside it
    assert "Showing" in (r.get("note") or "")


def test_unresolvable_time_phrase_does_not_silently_drop_the_filter():
    with engine.connect() as c:
        r = answer_question(c, "refused applications between June and March 2031")
    assert r["type"] == "not_found"
    assert "end month before its start month" in r["message"]


def test_followup_reuses_the_previous_turns_application():
    s = SessionLocal()
    try:
        a = _app(s, REFS[0], "CONDITIONAL")
        _doc(s, a, "800050", "validated", [("Followup test condition.", "Followup test reason.")], "condition")
        s.commit()
    finally:
        s.close()
    with engine.connect() as c:
        first = answer_question(c, f"status of application {REFS[0]}")
        assert first["type"] == "application"
        second = answer_question(c, "what about its conditions?", prior=_prior_from(first))
    assert second["type"] == "application"
    assert second["application"]["application_ref"] == REFS[0]
    assert second["items"][0]["text"] == "Followup test condition."
    assert second["is_followup"] is True


def test_followup_does_not_carry_scope_into_an_unrelated_new_question():
    s = SessionLocal()
    try:
        _app(s, REFS[0], "REFUSED", when=date(2031, 6, 1))
        s.commit()
    finally:
        s.close()
    with engine.connect() as c:
        first = answer_question(c, "refused applications in Testtown in 2031")
        assert first["type"] == "list"
        # A genuinely new, self-contained question right after -- must not inherit
        # "Testtown" or "2031" just because they were the last thing asked about.
        second = answer_question(c, "how many applications were granted with conditions", prior=_prior_from(first))
    assert second["is_followup"] is False
    assert second["parsed"]["place"] is None
    assert second["parsed"]["year"] is None


def test_followup_about_a_refused_apps_conditions_does_not_pollute_later_scope():
    # Regression (confirmed live 2026-12-03): asking "its conditions?" about a REFUSED
    # application sets q.decision="CONDITIONAL" purely to pick which item kind to show (it
    # has none, since it was refused) -- that must not leak into next_prior.decision and then
    # silently narrow an unrelated later question ("and what about 2025?") to "granted with
    # conditions" results.
    s = SessionLocal()
    try:
        _app(s, REFS[0], "REFUSED", when=date(2031, 6, 1))
        s.commit()
    finally:
        s.close()
    with engine.connect() as c:
        first = answer_question(c, f"why was application {REFS[0]} refused?")
        assert first["type"] == "application"
        second = answer_question(c, "what about its conditions?", prior=_prior_from(first))
        assert second["next_prior"]["decision"] is None
        third = answer_question(c, "and what about 2025?", prior=_prior_from(second))
    assert third["parsed"]["decision"] is None


def test_followup_describe_more_in_detail_carries_scope_and_lists_reasons():
    s = SessionLocal()
    try:
        a = _app(s, REFS[0], "REFUSED", when=date(2031, 10, 15))
        _doc(s, a, "800060", "validated", [("Detail followup test reason.", None)], "refusal_reason")
        s.commit()
    finally:
        s.close()
    with engine.connect() as c:
        first = answer_question(c, "how many applications were refused in October 2031")
        assert first["type"] == "count"
        # "describe more in detail" has neither a pronoun cue nor an "and"/"what about"
        # prefix, and "detail" must not be parsed as a place (regression: it was matching
        # PLACE_RE's "in <word>" pattern) -- this should read as a continuation of the
        # same (decision, date range) scope, now asking for the itemised reasons.
        second = answer_question(
            c, "Can you describe more in detail, like what all were rejected and why?", prior=_prior_from(first)
        )
    assert second["type"] == "reasons_list"
    assert second["is_followup"] is True
    assert second["parsed"]["place"] is None
    assert REFS[0] in [x["application_ref"] for x in second["results"]]


def _prior_from(result: dict) -> "Prior":
    from src.agent.question import Prior
    return Prior(**result["next_prior"])
