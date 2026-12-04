"""The genuine-miss fallthrough in `_answer()` logs the question for later review -- but the
explicit help/greeting response and any successfully-parsed question must not."""

import json

from src.agent import agent as agent_module
from src.agent import data as data_module
from src.agent.agent import _answer
from src.agent.question import parse_question


def _read_lines(path):
    if not path.exists():
        return []
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]


def test_genuine_miss_logs_the_question(tmp_path, monkeypatch):
    log_path = tmp_path / "agent_misses.jsonl"
    monkeypatch.setattr(agent_module, "MISSES_LOG", log_path)

    q = parse_question("the a an of")
    result = _answer(None, q)

    assert result["type"] == "help"
    assert result["message"].startswith("I couldn't tell what you're looking for")
    lines = _read_lines(log_path)
    assert len(lines) == 1
    assert lines[0]["question"] == "the a an of"
    assert "ts" in lines[0]


def test_explicit_help_greeting_does_not_log(tmp_path, monkeypatch):
    log_path = tmp_path / "agent_misses.jsonl"
    monkeypatch.setattr(agent_module, "MISSES_LOG", log_path)

    q = parse_question("help")
    result = _answer(None, q)

    assert result["type"] == "help"
    assert result["message"].startswith("Ask about a Galway planning application")
    assert _read_lines(log_path) == []


def test_empty_question_does_not_log(tmp_path, monkeypatch):
    log_path = tmp_path / "agent_misses.jsonl"
    monkeypatch.setattr(agent_module, "MISSES_LOG", log_path)

    q = parse_question("")
    _answer(None, q)

    assert _read_lines(log_path) == []


def test_successfully_parsed_question_does_not_log(tmp_path, monkeypatch):
    log_path = tmp_path / "agent_misses.jsonl"
    monkeypatch.setattr(agent_module, "MISSES_LOG", log_path)
    # Stub the DB call this parsed path reaches, so this stays a unit test with no real
    # connection -- what matters here is that `_answer` doesn't treat a matched topic-term
    # question as a miss, not the search results themselves.
    monkeypatch.setattr(data_module, "search_items", lambda *a, **k: (2, [{"text": "stub"}]))

    q = parse_question("Refusals about wastewater in 2026")
    result = _answer(None, q)

    assert result["type"] != "help"
    assert _read_lines(log_path) == []
