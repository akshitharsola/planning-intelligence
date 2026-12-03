# Implementation plan: rules-only parser upgrade (deprecate Ollama as default)

**Follows from:** `2026-12-03-llm-vs-rules-decision-brief.md`, which two independently-consulted
models (Gemini, and a second review) both converged on: **Option A — turn Ollama off by default,
extend the deterministic rules parser instead of training or further patching a model.** This
plan turns that agreed direction into concrete, buildable steps.

**Status:** Not started. This is a plan to review before building.

## What both outside reviews added beyond the original brief

The original brief's "Option A" was "write more regex as gaps are found" — correct direction,
but reactive. Both reviews independently proposed the same structural fix, described two ways:

- **Span-masking / consume-and-mask** (Gemini's term): extract high-confidence slots first
  (reference, date, council, place, decision), remove their matched text from the string, and
  only run topic extraction on what's left over. If nothing is left, topic is `None` by
  construction — not by an ever-growing exclusion list.
- **Evidence metadata** (second review's term): tag each extracted slot with *why* it was
  accepted (`explicit` — literally in the text, `synonym` — matched via an approved synonym
  dict, `context` — inherited from `prior`). This is the same underlying idea as span-masking,
  viewed as an audit trail rather than an extraction mechanism.

Both are right, and they're complementary, not competing: span-masking is *how* topic extraction
becomes structurally safe; evidence tags are *how* you can inspect and test that it is. This plan
adopts both.

Gemini's two other proposals — a DB-backed place gazetteer and a frozen local embedding model as
a topic escape-hatch — are **deferred**, with reasons in "What we are explicitly not doing" below.

## Why this matters (recap, one paragraph)

Every real bug that reached the running demo this session was the LLM inventing a value not
actually in the question (topic hallucination, 3 separate instances) — never the rules missing a
real phrasing. In a fact-bound system where every answer must trace to a real DB row and PDF, a
rules-only **false negative** ("I couldn't tell what you're looking for") is safe and legible. An
LLM **false positive** (silently returning "0 applications match 'wastewater'" when the user
never said wastewater) looks authoritative and is wrong. That asymmetry is why Option A wins.

## Scope

In scope:
1. Refactor `parse_question()` into an ordered extract-and-mask pipeline.
2. Make topic extraction operate only on unconsumed text, with explicit synonym-only matching
   (no more "any leftover word 3+ chars not in STOPWORDS").
3. Turn `AGENT_USE_OLLAMA` off by default (keep the flag and `src/agent/llm.py` as explicit
   opt-in — do not delete the file yet).
4. Add a proper regression suite: the existing `EXAMPLES`, deliberate rephrasings of each, and
   permanent negative-topic tests for the three historical hallucination cases.
5. Update `docs/agent-demo.md` to describe the rules-only default honestly.

Out of scope for this plan (see "What we are explicitly not doing"):
- A DB-backed place gazetteer with fuzzy matching.
- A local embedding-model topic escape hatch.
- Training a small classifier/tagger (Option B) — explicitly gated on real logged misses first.
- Any change to the data layer, export, or chart features already shipped.

## What we are explicitly not doing, and why

**DB-backed place gazetteer (Gemini's #2).** The idea is right in principle — the DHLGH table
is an authoritative source of real place names — but `site_address` is unstructured free text
("Dungory West, Bóthar na Mias, Kinvara"), not a clean place column. Building a real gazetteer
means extracting place tokens out of ~23,000 messy addresses first, which is its own small NLP
problem, not a `SELECT DISTINCT site_address`. The current `PLACE_RE` regex approach plus
`data.place_exists()` (which already validates a parsed place against the real data before
answering, returning an honest "not found" otherwise) already gets most of the safety benefit
Gemini wants from a gazetteer, without the extraction project. Worth doing later if place-name
coverage turns out to be a real, measured problem — not before.

**Fuzzy matching (rapidfuzz) and embedding-model escape hatch (bge-small/MiniLM via ONNX).**
Both add a new runtime dependency to solve a problem we have not yet observed (typo'd place
names, topic phrasing lexical synonyms can't cover). Adding infrastructure ahead of a measured
need is exactly the anti-pattern this whole brief is pushing back on with the LLM itself. If
Phase 6's logged-miss review (below) shows real demand, re-open this as its own small plan with
the actual miss patterns as a spec, not as a speculative "might need it" build now.

**Training a tagger (Option B).** Both outside reviews agree: do not train on synthetic data
labeled by the rules themselves — that just teaches a model to imitate the rules' own blind
spots. This is correctly gated on having a real corpus of logged, unsupported questions, which
this plan's Phase 5 starts collecting. Not before.

## Phase 1 — Turn Ollama off by default

- Change the default for `AGENT_USE_OLLAMA` in `src/agent/demo_app.py` from `"auto"` to `"0"`.
  Running with Ollama installed still works if a teammate explicitly sets
  `AGENT_USE_OLLAMA=1`/`true`/`yes` — nothing about the opt-in path changes.
- Restart the demo, confirm `/api/info`'s `llm` field is `false` and the page footer reads
  "Question understanding: rules" with no Ollama running.
- No code deletion yet (`src/agent/llm.py` stays, see Phase 5).

## Phase 2 — Span-masking refactor of `parse_question()`

Current `parse_question()` (`src/agent/question.py`) already runs its extractors in a sensible
order (authority → refs → years → decision words → month → date-range → place), but each
extractor independently re-scans the *original* text `t`/`low`, so a token already claimed by
one extractor (e.g. "Clifden" claimed by `PLACE_RE`) is still visible to the topic-term loop at
the bottom, which just filters by `STOPWORDS`/`place_words` membership — an exclusion list that
needs a new entry every time a real word turns out to need excluding (this is literally the bug
pattern fixed three times this session).

Change: track consumed spans as `(start, end)` index pairs as each extractor matches, in the
existing extraction order. Build the topic-term residual by removing every consumed span from
the text *before* running topic-word extraction, rather than by exclusion-matching words against
growing blocklists afterward.

```python
@dataclass
class ParsedQuestion:
    ...
    evidence: dict[str, str] = field(default_factory=dict)  # field name -> "explicit"|"synonym"|"context"
```

Rough shape (illustrative, not final — write this against the real function during
implementation):

```python
def parse_question(text, prior=None):
    q = ParsedQuestion(text=text.strip())
    t = q.text
    consumed = []  # list of (start, end)

    def claim(match):
        consumed.append((match.start(), match.end()))

    # ... existing extractors, each calling claim(m) on every regex match they accept ...

    residual = _mask(t, consumed)  # same text with consumed spans blanked out
    q.topic_terms, q.topic_groups = _extract_topics(residual)
    return q
```

`q.evidence[field] = "explicit"` is set at the same point each extractor accepts a value from
the question's own text; `"context"` is set in `_apply_prior()` wherever a field is filled from
`prior` instead (this already exists as `carried_filters`, which doubles as a coarser version of
evidence — keep `carried_filters` for backward compatibility with `is_followup`, add `evidence`
alongside it rather than replacing it).

**Why this fixes all three historical bugs structurally, not by patching:**
- "refused in the last 4 months" → "refused"/"last"/"4"/"months" are all consumed by the
  decision and date-range extractors; residual is empty; topic is `[]` by construction.
- "refused in Clifden" → "refused" consumed by decision, "Clifden" consumed by `PLACE_RE`;
  residual empty; no second "Clifden-as-topic" read is possible because the text is gone.
- "refused and accepted ... for last 2 months" → all of "refused", "accepted", "for last 2
  months" consumed; residual empty.

This also means the existing word-by-word `STOPWORDS` membership filter can shrink back to just
genuine noise words (the`a/an/the/of/for/...` boilerplate it already has) rather than needing
entries like "accepted" or "want" added reactively — those words get consumed structurally by
decision/intent extraction now, not excluded by name.

## Phase 3 — Strict, synonym-only topic extraction

Once topic extraction only sees residual (unconsumed) text, tighten what counts as a topic:

- A topic term is accepted only if (a) it appears in the residual text, **and** (b) it's either
  a real content word (current length/character-class check) or matches a `TOPIC_SYNONYMS` key
  or one of its listed synonyms. Reject single leftover filler words that aren't genuine
  planning vocabulary (e.g. "application", "recent") even if they slipped past masking due to an
  extractor not firing — defense in depth, not the primary mechanism.
- Expand `TOPIC_SYNONYMS` (already exists, already exactly this pattern) with more real planning
  vocabulary as genuine gaps are found — Gemini's suggestion to mine recurring terms from the
  2026 refusal/condition text corpus is a reasonable *data source* for this list, but do it as a
  one-off manual review of real extracted text (a `SELECT reason_text FROM decision_items`
  frequency pass), not as new infrastructure — you already have the text in Postgres.

## Phase 4 — Regression test suite

This is the highest-leverage phase relative to effort, per both outside reviews.

1. **Golden existing-example tests.** For every question in `EXAMPLES` (`src/agent/agent.py`),
   assert the parsed fields match what the current passing behavior already produces (locks in
   today's correctness as a floor).
2. **Rephrasing tests.** For each `EXAMPLES` entry, add 2-4 paraphrases (synonyms like "turned
   down"/"knocked back" for refused, "given the go-ahead" for granted, reordered clauses, a typo
   or two) and assert they parse to the *same* fields as the original. Only add a synonym to the
   decision/topic vocabulary after confirming it actually means what you think against real
   decision outcome values in the DB — don't guess.
3. **Permanent negative-topic tests**, one per historical bug, so this exact class can never
   regress silently:
   ```python
   NO_TOPIC_QUESTIONS = [
       "How many refused in the last 4 months?",
       "How many were refused in Clifden?",
       "Tell me all about refused and accepted applications for last 2 months!",
       "Show granted applications in Galway",
   ]

   @pytest.mark.parametrize("text", NO_TOPIC_QUESTIONS)
   def test_no_topic_hallucinated_on_pure_filter_questions(text):
       assert parse_question(text).topic_terms == []
   ```
4. **Multi-turn + date tests.** Freeze "now" by passing an explicit anchor date into
   `resolve_date_range()` (already supported — `answer_question` already passes
   `data.latest_decision_date(conn)` rather than wall-clock time, so tests already do this
   correctly; just make sure every new date test follows the same pattern rather than reading
   the system clock).

Acceptance bar for this phase: every `EXAMPLES` question and its rephrasings resolve to the
intended fields with Ollama off; all negative-topic tests pass; full existing suite (68 tests as
of the last session) still passes.

## Phase 5 — Deprecate, don't delete, the LLM path

- Update `docs/agent-demo.md`'s "An LLM is optional" line to state plainly that rules-only is
  the default and recommended mode, and that Ollama is an experimental opt-in with known
  failure modes (link this plan/brief).
- Leave `src/agent/llm.py` and the `AGENT_USE_OLLAMA` flag in place as an explicit, documented
  opt-in. Don't delete code that still has a legitimate (if narrow) use case for someone
  experimenting with Option B/C later.

## Phase 6 — Instrument real misses (groundwork for any future Option B)

- Every time `_answer()` falls through to `{"type": "help", ...}` (nothing matched), log the
  question text (already visible in `result["question"]`) somewhere reviewable — a simple
  append-only log file or DB table is enough for a demo; no need for new infrastructure.
- Review weekly (or whenever convenient); for a real, repeated miss, add the smallest rule that
  fixes it (synonym, regex alternative) plus a regression test, following the same
  plan-and-test pattern as this document.
- Only if misses stay high after a couple of rounds of this — both outside reviews suggest
  roughly 10% as a rough signal, not a hard target — treat that as the trigger to revisit Option
  B, using these real logged misses as the training/eval data, never synthetic templates.

## Rough effort estimate

Phases 1 and 5 are config/doc changes (well under an hour combined). Phase 2 (span-masking
refactor) is the real work — a moderate refactor of `parse_question()`'s internals without
changing its public `ParsedQuestion` contract beyond adding `evidence`; existing callers
(`agent.py`, `demo_app.py`, tests) need no changes beyond what Phase 4 adds. Phase 3 is small
once Phase 2 lands. Phase 4 is mostly writing tests, parallelizable with Phase 2/3. Total: a
single focused work session, similar in size to this session's export/charts feature.
