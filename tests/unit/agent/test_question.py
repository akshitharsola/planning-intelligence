from datetime import date

import pytest

from src.agent.llm import make_ollama_interpreter, merge_llm_filters
from src.agent.question import CITY, COUNTY, parse_question, resolve_date_range


def test_long_number_is_a_reference():
    q = parse_question("Why was application 2660494 refused?")
    assert q.refs == ["2660494"]
    assert q.decision == "REFUSED" and q.wants_reasons


def test_year_is_not_a_reference_unless_marked():
    assert parse_question("refusals in 2025").refs == []
    assert parse_question("refusals in 2025").year == 2025
    assert parse_question("application 2021").refs == ["2021"]
    assert parse_question("status of ref 268").refs == ["268"]


def test_council_words():
    assert parse_question("city application 22179").authority == CITY
    assert parse_question("County application 2447").authority == COUNTY
    assert parse_question("application 2447").authority is None


def test_place_and_topic_groups():
    q = parse_question("Conditions about flooding in Oughterard")
    assert q.place == "Oughterard"
    assert q.decision == "CONDITIONAL" and q.wants_conditions
    assert q.topic_terms == ["flooding"]
    assert q.topic_groups == [["flood", "flooding"]]


def test_filler_words_are_not_topics():
    q = parse_question("how many refusals mention road safety")
    assert q.wants_count
    assert q.topic_terms == ["road", "safety"]


def test_time_unit_words_are_not_topics():
    # Regression (confirmed live 2026-12-03): "weeks"/"days" were missing from STOPWORDS, so
    # "how many granted in the last 2 weeks?" picked up topic_terms=["weeks"] and wrongly
    # routed a plain count into the reasons-text search branch.
    assert parse_question("how many granted in the last 2 weeks?").topic_terms == []
    assert parse_question("refusals in the past 10 days").topic_terms == []


def test_statistics_breakdown_summary_trigger_wants_count_and_are_not_topics():
    # "statistics"/"stats"/"breakdown"/"summary" are the stats-question phrasing from
    # docs/superpowers/plans/2026-12-03-export-and-charts.md Part B -- they must set
    # wants_count (so the answer is the decision breakdown, not a reasons-text search) and
    # must not leak into topic_terms (same STOPWORDS-leak class as week/day above).
    for text in ["statistics of last month", "give me a breakdown of last month",
                 "stats for 2026", "summary of decisions in 2026"]:
        q = parse_question(text)
        assert q.wants_count is True, text
        assert q.topic_terms == [], text


def test_generic_filler_words_are_not_topics_even_when_unmasked():
    # Phase 3 (defense in depth, on top of Task 2's masking): a generic filler word that no
    # other extractor claims a span for -- so it reaches the topic-term loop as real residual
    # text, not a masking bug -- must still not become a topic term. Before this change,
    # "matter"/"thing"/"issue"/"kind"/"really"/"whole" were real English words that passed the
    # length/character-class check and weren't yet in STOPWORDS, so they'd have been accepted.
    assert parse_question("how many refused last 4 months regarding this matter").topic_terms == []
    assert parse_question("tell me about refusals, any kind of issue really").topic_terms == []
    assert parse_question("refusals about the whole thing").topic_terms == []


def test_genuine_planning_vocabulary_still_extracted_as_topic():
    # The filler-word tightening above must not become so broad it swallows real topics.
    q = parse_question("refusals about parking and heritage")
    assert q.topic_terms == ["parking", "heritage"]


def test_help():
    assert parse_question("help").is_help


def test_llm_merge_only_fills_gaps_and_validates():
    q = parse_question("anything refused near the sea in 2026")
    merged = merge_llm_filters(q, {"decision": "CONDITIONAL", "year": 1999, "place": "Spiddal; DROP TABLE",
                                   "council": "county", "topic": ["coastal", "x", 5], "count": True})
    assert merged.decision == "REFUSED"          # rules win
    assert merged.year == 2026                   # rules win
    assert merged.place is None                  # invalid place rejected
    assert merged.authority == COUNTY
    assert merged.wants_count is True


def test_llm_merge_adds_topic_when_the_word_is_in_the_question_text():
    q = parse_question("refusals about wastewater 2026")
    merged = merge_llm_filters(q, {"topic": ["Wastewater"]})
    assert merged.topic_terms == ["wastewater"]
    assert "septic" in merged.topic_groups[0]


def test_llm_merge_rejects_a_topic_word_the_user_never_typed():
    # Confirmed live 2026-12-03: the LLM prompt's own example topic words ("road", "safety",
    # "wastewater") got echoed back as a hallucinated topic on a question that never mentioned
    # them at all ("Tell me all about refused and accepted application for last 2 months!" ->
    # topic ["wastewater","road","safety"]), wrongly routing a plain list request into a
    # reasons-text search with zero real matches for those words. A real topic question always
    # quotes words the user actually wrote.
    q = parse_question("refused 2026")
    merged = merge_llm_filters(q, {"topic": ["Wastewater"]})
    assert merged.topic_terms == []


def test_llm_merge_rejects_decision_vocabulary_as_topic():
    # Regression (confirmed live 2026-12-03): "how many refused in the last 4 months?" has no
    # real subject, but the small local model answered "topic": ["refused","recent","applications"]
    # for the prompt's "subject keywords" field anyway. Accepting that routed a plain count into
    # the reasons-text search branch, which returned a false "0 matches" instead of the real count.
    q = parse_question("how many refused in the last 4 months?")
    merged = merge_llm_filters(q, {"topic": ["refused", "recent", "applications"], "count": True})
    assert merged.topic_terms == []


def test_llm_merge_rejects_the_questions_own_place_as_topic():
    # Regression (confirmed live 2026-12-03): "how many were refused in Clifden?" has Clifden
    # as a place, not a topic, but the small local model answered "topic": ["clifden"] anyway.
    # Accepting that routed the plain place-filtered count into the reasons-text search branch
    # (searching reason text for the word "clifden"), returning a false "0 matches" instead of
    # the real count.
    q = parse_question("how many were refused in Clifden?")
    assert q.place == "Clifden"
    merged = merge_llm_filters(q, {"topic": ["clifden"], "count": True})
    assert merged.topic_terms == []


def test_llm_merge_never_fills_a_followups_unset_authority():
    from src.agent.question import Prior

    # Regression: a both-councils count ("refused last month") followed by "describe more
    # in detail" has no authority of its own -- that None means "both councils", carried
    # from the prior turn, not "unset, guess one". The LLM hallucinating a council here
    # (e.g. from "Galway" in its own prompt context) must not silently narrow the scope
    # the rules+prior merge deliberately left open.
    prior = Prior(date_from="2026-10-01", date_to="2026-12-01")
    q = parse_question("Can you describe more in detail, like what all were rejected and why?", prior=prior)
    assert q.carried_filters  # sanity: this really is a carried-scope follow-up
    merged = merge_llm_filters(q, {"council": "city", "decision": None, "year": None, "place": None, "topic": []})
    assert merged.authority is None


def test_ollama_interpreter_uses_json_response():
    calls = {}

    class Resp:
        def raise_for_status(self):
            pass

        def json(self):
            return {"response": '{"decision": "REFUSED", "place": "Clifden", "topic": [], "count": false}'}

    def fake_post(url, json=None, timeout=None):
        calls["url"], calls["body"] = url, json
        return Resp()

    interp = make_ollama_interpreter(base_url="http://ollama.test", model="m", post=fake_post)
    q = interp("what got turned down out west", parse_question("what got turned down out west"))
    assert calls["url"] == "http://ollama.test/api/generate"
    assert calls["body"]["format"] == "json"
    assert q.decision == "REFUSED" and q.place == "Clifden"


def test_month_is_not_a_place():
    q = parse_question("Tell me reasons for the applications refused in March in Galway county")
    assert q.month == 3 and q.place is None
    assert q.authority == COUNTY and q.decision == "REFUSED" and q.asks_item_text


@pytest.mark.parametrize("text,month", [("refusals in sept", 9), ("granted in May 2026", 5), ("refused in dec", 12)])
def test_month_forms(text, month):
    assert parse_question(text).month == month


def test_may_as_a_verb_is_not_a_month():
    q = parse_question("what may be refused in Tuam")
    assert q.month is None and q.place == "Tuam"


# --- relative/range date phrases ---

def test_last_n_months_is_detected_not_dropped():
    q = parse_question("tell me about refusals for last 4 months")
    assert q.date_range_request is not None
    assert q.date_range_request.kind == "last_n"
    assert q.date_range_request.n == 4 and q.date_range_request.unit == "month"
    # the old silent-drop behaviour this replaces: year/month both None
    assert q.year is None and q.month is None


@pytest.mark.parametrize("text,n,unit", [
    ("refusals in the last 2 weeks", 2, "week"),
    ("granted in the past 3 years", 3, "year"),
    ("refused in the last day", 1, "day"),
    ("refusals in the last ten months", 10, "month"),
])
def test_last_n_forms(text, n, unit):
    req = parse_question(text).date_range_request
    assert req.kind == "last_n" and req.n == n and req.unit == unit


def test_since_year():
    req = parse_question("refusals since 2026").date_range_request
    assert req.kind == "since" and req.since_year == 2026 and req.since_month is None


def test_since_month_without_year():
    req = parse_question("refusals since September").date_range_request
    assert req.kind == "since" and req.since_month == 9 and req.since_year is None


def test_since_month_with_year():
    req = parse_question("refusals since September 2025").date_range_request
    assert req.kind == "since" and req.since_month == 9 and req.since_year == 2025


def test_between_span_with_year():
    q = parse_question("refused applications between March and June 2026")
    req = q.date_range_request
    assert req.kind == "span"
    assert req.span_from_month == 3 and req.span_to_month == 6 and req.span_to_year == 2026
    # a resolved span suppresses the plain single-year/month fields
    assert q.year is None and q.month is None


def test_between_span_without_year():
    req = parse_question("refused applications between March and June").date_range_request
    assert req.kind == "span" and req.span_from_year is None and req.span_to_year is None


def test_in_detail_is_not_parsed_as_a_place():
    # "describe more in detail" must not match PLACE_RE's "in <word>" pattern.
    q = parse_question("Can you describe more in detail, like what all were rejected and why?")
    assert q.place is None
    assert q.decision == "REFUSED"


def test_describe_more_in_detail_is_a_continuation_cue():
    from src.agent.question import Prior

    prior = Prior(date_from="2026-10-01", date_to="2026-12-01")
    q = parse_question("Can you describe more in detail, like what all were rejected and why?", prior=prior)
    assert q.date_from == "2026-10-01" and q.date_to == "2026-12-01"
    assert "date_range" in q.carried_filters


def test_bare_year_and_month_unaffected_by_range_detection():
    q = parse_question("refusals in 2025")
    assert q.date_range_request is None and q.year == 2025
    q = parse_question("refusals in March")
    assert q.date_range_request is None and q.month == 3


# --- resolving a DateRangeRequest to concrete dates ---

def test_resolve_last_n_months():
    req = parse_question("refusals in the last 4 months").date_range_request
    date_from, date_to, err = resolve_date_range(req, date(2026, 11, 20))
    assert err is None
    assert date_from == "2026-07-01" and date_to == "2026-11-20"


def test_resolve_last_n_weeks_and_days():
    req = parse_question("refusals in the last 2 weeks").date_range_request
    date_from, date_to, err = resolve_date_range(req, date(2026, 11, 20))
    assert date_from == "2026-11-06" and date_to == "2026-11-20"


def test_resolve_since_year():
    req = parse_question("refusals since 2026").date_range_request
    date_from, date_to, err = resolve_date_range(req, date(2026, 11, 20))
    assert date_from == "2026-01-01" and date_to == "2026-11-20"


def test_resolve_since_month_with_explicit_year():
    req = parse_question("refusals since September 2025").date_range_request
    date_from, date_to, err = resolve_date_range(req, date(2026, 11, 20))
    assert date_from == "2025-09-01" and date_to == "2026-11-20"


def test_resolve_since_month_no_year_rolls_back_when_month_not_yet_reached():
    # Asked in March for "since September": there is no September yet this year, so it
    # must mean last September, not a backward (date_from > date_to) range.
    req = parse_question("refusals since September").date_range_request
    date_from, date_to, err = resolve_date_range(req, date(2026, 3, 15))
    assert err is None
    assert date_from == "2025-09-01" and date_to == "2026-03-15"
    assert date_from < date_to


def test_resolve_since_month_no_year_uses_current_year_when_already_reached():
    req = parse_question("refusals since September").date_range_request
    date_from, date_to, err = resolve_date_range(req, date(2026, 11, 20))
    assert date_from == "2026-09-01" and date_to == "2026-11-20"


def test_resolve_span_with_explicit_year():
    req = parse_question("refused applications between March and June 2026").date_range_request
    date_from, date_to, err = resolve_date_range(req, date(2026, 1, 15))
    assert err is None
    assert date_from == "2026-03-01" and date_to == "2026-07-01"


def test_resolve_span_no_year_rolls_back_when_entirely_future():
    # Asked in January for "between March and June" with no year: that span hasn't
    # happened yet this calendar year, so it must mean last year's -- never a future,
    # necessarily-empty range for a decisions dataset.
    req = parse_question("refused applications between March and June").date_range_request
    date_from, date_to, err = resolve_date_range(req, date(2026, 1, 15))
    assert err is None
    assert date_from == "2025-03-01" and date_to == "2025-07-01"


def test_resolve_span_no_year_keeps_current_year_when_anchor_is_inside_span():
    req = parse_question("refused applications between March and June").date_range_request
    date_from, date_to, err = resolve_date_range(req, date(2026, 4, 15))
    assert date_from == "2026-03-01" and date_to == "2026-07-01"


def test_resolve_span_rejects_end_before_start_same_year():
    req = parse_question("refused applications between June and March 2026").date_range_request
    date_from, date_to, err = resolve_date_range(req, date(2026, 11, 20))
    assert date_from is None and date_to is None
    assert "end month before its start month" in err


def test_refused_and_accepted_sets_decisions_not_decision():
    # Confirmed live 2026-12-03: "refused and accepted" used to collapse to decision=None with
    # "accepted"/"want" leaking into topic_terms (STOPWORDS had no "accepted"/"want"), producing
    # a bogus zero-result full-text search instead of a combined refused+granted list.
    q = parse_question("Tell me all about refused and accepted application for last 2 months!")
    assert q.decision is None
    assert q.decisions == ["REFUSED", "CONDITIONAL", "UNCONDITIONAL"]
    assert q.topic_terms == []


def test_want_list_of_refused_and_accepted_does_not_leak_want_as_topic():
    q = parse_question("I want list of refused and accepted applications for last 2 months!")
    assert q.decisions == ["REFUSED", "CONDITIONAL", "UNCONDITIONAL"]
    assert q.topic_terms == []


def test_single_decision_wording_is_unaffected_by_decisions_support():
    assert parse_question("Why was application 2660494 refused?").decisions == []
    assert parse_question("What conditions apply to 2661255?").decisions == []
    assert parse_question("refused applications in Clifden in 2026").decision == "REFUSED"


def test_prior_decisions_carry_over_on_continuation():
    from src.agent.question import Prior

    prior = Prior(decisions=["REFUSED", "CONDITIONAL", "UNCONDITIONAL"], year=2026)
    q = parse_question("and what about applications in Clifden?", prior=prior)
    assert q.decisions == ["REFUSED", "CONDITIONAL", "UNCONDITIONAL"]
    assert q.place == "Clifden"


# --- span-masking mechanism (Phase 2): topic terms come from a residual with every
# consumed span blanked out, not from filtering the whole text against STOPWORDS after the
# fact. These lock in the three historical bugs the refactor exists to fix structurally.

def test_span_masking_fixes_refused_in_last_n_months_bug():
    # Historical bug: "refused"/"last"/"4"/"months" each independently re-read as a topic
    # word by the old STOPWORDS-filter approach. Now their spans are consumed by the decision
    # and date-range extractors before topic extraction ever runs, so there's no text left to
    # misread as a topic.
    q = parse_question("how many refused in the last 4 months?")
    assert q.topic_terms == []
    assert q.decision == "REFUSED" and q.wants_count
    assert q.date_range_request is not None and q.date_range_request.kind == "last_n"


def test_span_masking_fixes_refused_in_place_bug():
    # Historical bug: "Clifden" claimed by PLACE_RE but still visible to the topic loop,
    # since the old loop filtered against a `place_words` set built after the fact rather
    # than removing the place's own span from the text it scanned.
    q = parse_question("how many were refused in Clifden?")
    assert q.place == "Clifden"
    assert q.topic_terms == []
    assert q.decision == "REFUSED"


def test_span_masking_fixes_refused_and_accepted_for_months_bug():
    # Historical bug: "refused", "accepted", "for last 2 months" all leaked into topic_terms
    # because STOPWORDS had no entry for "accepted"/"want" yet.
    q = parse_question("Tell me all about refused and accepted application for last 2 months!")
    assert q.topic_terms == []
    assert q.decisions == ["REFUSED", "CONDITIONAL", "UNCONDITIONAL"]


def test_evidence_set_explicit_for_fields_read_from_question_text():
    q = parse_question("Conditions about flooding in Oughterard")
    assert q.evidence["place"] == "explicit"
    assert q.evidence["decision"] == "explicit"
    assert q.evidence["topic_terms"] == "explicit"


def test_evidence_set_context_for_fields_filled_from_prior():
    from src.agent.question import Prior

    prior = Prior(decisions=["REFUSED", "CONDITIONAL", "UNCONDITIONAL"], year=2026)
    q = parse_question("and what about applications in Clifden?", prior=prior)
    assert q.evidence["decisions" if "decisions" in q.evidence else "decision"] == "context"
    assert q.evidence["place"] == "explicit"  # Clifden is read from this question's own text


def test_evidence_context_for_carried_ref():
    from src.agent.question import Prior

    prior = Prior(ref="2447", authority=COUNTY)
    q = parse_question("what about its conditions?", prior=prior)
    assert q.refs == ["2447"]
    assert q.evidence["refs"] == "context"
