# Decision brief: should the planning assistant keep using an LLM at all?

**Purpose of this document:** a self-contained brief — for the project owner, a teammate, or
another model being asked for a second opinion — on whether to keep Ollama in the
question-understanding pipeline, replace it with something narrower, or drop it and extend the
existing rule-based parser. It explains the project, what the LLM is actually doing today, why
removing it is even on the table, and three concrete paths forward with their real costs.

## 1. Project scope (what this assistant has to do)

`planning-intelligence` is a multi-council Irish planning-data platform. The piece this brief is
about is a standalone demo (`src/agent/`, not the main web app) that answers natural-language
questions about Galway County/City planning applications: ~23,000 applications from the national
DHLGH register, plus verbatim refusal-reason and grant-condition text extracted from council PDF
decision notices (2026 decisions only, each validated against the council's own stated item
count before being trusted).

The assistant's job is narrow and fact-bound by design: every answer must come from the
database, never be generated or paraphrased by a model, and every quoted reason/condition must
link back to its source PDF. A question is really just **structured slot-filling** over a small,
fixed vocabulary:

- an application reference number
- a council (county/city)
- a decision outcome (refused / granted with conditions / granted unconditionally — or several
  at once, e.g. "refused and accepted")
- a year, month, or date range (exact, relative — "last 4 months" — or open/span — "since
  September", "between March and June")
- a place name
- a topic to full-text-search reasons/conditions for (e.g. "wastewater", "road safety")
- whether the user wants a count, a list, the quoted reason/condition text, or a follow-up to
  the previous turn ("what about its conditions?", "and since 2025?")

There is no open-ended generation task anywhere in this feature. The LLM, where it's used, never
writes an answer — it only ever proposes *candidate values* for the slots above, which get
validated before use.

## 2. Why an LLM is in the pipeline at all today

The parser (`src/agent/question.py`, ~400 lines) is almost entirely regex and dataclasses: it
extracts references, years, months, places, decisions, and date-range phrases with no ML
involved. It already handles exact years, month names, relative ranges ("last N days/weeks/
months/years"), open ranges ("since March", "since 2026"), and spans ("between March and June
2026"), plus a stateless multi-turn follow-up mechanism (pronoun cues like "its conditions?",
continuation cues like "and in 2025?").

`src/agent/llm.py` (~110 lines) is a thin optional layer on top: if Ollama is running locally
(`qwen2.5:3b`), the question text is sent to it with a prompt asking for up to 5 fields as JSON
(decision, year, place, council, topic). `merge_llm_filters()` then accepts an LLM-proposed value
for a field **only if the rules left that field empty** and the value passes format validation
(e.g. year must be 2000–2035, place must look like a place-shaped string). The design principle,
stated explicitly in the code, is "rules win, LLM only fills gaps." Without Ollama running, the
agent behaves identically, just with slightly fewer free-form phrasings understood.

The original reasoning for adding this layer: regex can't anticipate every way someone phrases
the same 7 slots in English, and a small local LLM is cheap/free to run and good at loose natural
language intent-matching, so it was added as a safety net for phrasing the rules didn't cover.

## 3. Why we are now reconsidering it

Across one extended working session fixing/extending this parser, every *new* bug that reached a
real user (caught by live-testing, never by the unit test suite) traced back to the LLM
inventing a value that was not actually in the question:

1. "How many refused in the last 4 months?" → LLM proposed `topic: ["refused","recent",
   "applications"]` (words already covered by decision/count vocabulary), which got accepted and
   wrongly routed a plain count into a reasons-text search, returning a false zero.
2. "How many were refused in Clifden?" → LLM separately proposed `topic: ["clifden"]` even
   though the rules had already correctly parsed `place="Clifden"` — got accepted and searched
   reason text for the word "clifden" instead of just filtering by place.
3. "Tell me all about refused and accepted application for last 2 months!" → LLM proposed
   `topic: ["wastewater","road","safety"]` — words that do not appear anywhere in the question
   and are literally the example topic words written into the LLM's own prompt
   (`"topic": up to 3 short keywords about the subject (e.g. ["wastewater"], ["road", "safety"])`).
   The model echoed its own instructions' examples back as if they were extracted from the
   user's text.

Each of these was fixed with a progressively more general guard (first: exclude STOPWORDS; then:
also exclude the question's own place; finally: require the proposed word to literally appear in
the question text). That last fix is the right invariant, but it also makes explicit that **the
LLM is now mostly being used to lose information and then being corrected for it** — a pattern of
diminishing returns where more rules are being written to contain a lossy, occasionally-wrong
component rather than to do new work.

Other costs, independent of accuracy:
- **Latency/availability.** The demo depends on a local Ollama daemon being up; when it's not,
  behavior silently degrades (which is good — no hard failure — but any environment where
  teammates run the demo without Ollama installed behaves differently, untested, from the
  owner's own machine).
- **Non-determinism.** The same question can get a different answer on different machines/days
  depending on model version, quantization, or sampling — directly in tension with this project's
  "facts from the DB only, deterministic" design goal stated in its own docs.
- **Opacity of failure.** A regex either matches or doesn't, and the reason is visible in the
  pattern. An LLM miss requires live-testing to even notice, because the output is always
  plausible-looking JSON — this is *why* three separate hallucination bugs made it to a running
  demo before being caught, none of them caught by the unit test suite.

So the live question is not "is the LLM broken" (it technically works) — it's "is a
probabilistic component, that needs an ever-growing set of hand-written guard rules to keep
trustworthy, earning its cost on a task that is fundamentally fixed-vocabulary slot-filling."

## 4. What "removing it" would actually require

To be concrete about scope: removing Ollama does **not** mean removing understanding of natural
language — the rules already do 95% of that. It means removing the *one* component that
free-associates. Three real options, in order of how different they are from today:

### Option A — Delete the LLM layer, extend the rules
Delete `src/agent/llm.py`'s call to Ollama (or just stop wiring it in `demo_app.py`); keep
`merge_llm_filters`'s *validation* logic as documentation of what "good" looks like, if useful.
Spend the effort instead on regex/vocabulary coverage: synonym lists for decision words
("accepted", "turned down", "given the go-ahead", "knocked back"), topic synonym groups
(`TOPIC_SYNONYMS` already exists and is exactly this pattern — just needs more entries), and
place/date-phrase coverage as real phrasing gaps are found.

- **Cost:** low. The rules infrastructure already exists and already does most of the work; this
  is addition, not a rewrite.
- **Benefit:** fully deterministic, fully testable (every new rule is a regex + a unit test, not
  a live-testing-only risk), zero runtime dependency, zero hallucination class of bug possible.
- **Limit:** will still miss phrasing nobody anticipated. The mitigation is the same as today's
  honest-failure design — "I couldn't tell what you're looking for" with suggested examples —
  which is already how the parser behaves when nothing matches, so this isn't a new failure mode,
  just a slightly larger one until more phrasings are covered.
- **This is the recommended default** given the actual bug history: every real bug this session
  was an LLM-injected false positive, never a rules-only false negative that leaving the LLM in
  prevented.

### Option B — A small, narrowly-trained extractor instead of a generative chat model
This is the "smaller model trained mostly on our data" idea. Concretely: a lightweight
classifier/sequence-tagging model (e.g. a small distilled transformer, or even a simpler
TF-IDF/CRF-based slot tagger) trained *only* to map a sentence to the same 7 fields the rules
already extract — not a general-purpose language model, not free-text generation.

- **Cost:** real and non-trivial. Needs: (1) a labeled training set — likely synthetic, generated
  by taking the rules' own output on hundreds/thousands of templated question variants as
  "ground truth" labels, since there's no existing corpus of real user questions with answers;
  (2) a training/eval pipeline; (3) versioning and retraining discipline as the vocabulary
  changes (e.g. adding a new council). This is a genuine ML project, not a code change.
- **Benefit:** bounded output space (it can only ever predict from the same fixed field set), so
  it structurally cannot "invent" a topic word the way a generative model can — closer to a
  classifier's "softmax over known labels" than free text. Could in principle be more robust to
  phrasing variation than hand-written regex, for the same reason an ML classifier generalizes
  better than a lookup table.
- **Limit:** still a probabilistic component that can be *wrong* (e.g. wrong decision label with
  high confidence), just wrong in a more bounded way — still needs validation logic and still
  needs monitoring for drift. Given the bug history is "the model confidently proposed something
  untrue," a classifier is better-behaved but doesn't make this failure mode impossible by itself;
  the groundedness-style checks already written for the LLM would likely still be worth keeping.
- **When this is worth it:** once Option A's rule coverage plateaus and you're repeatedly seeing
  real users phrase things in ways no reasonable number of regexes will cover — i.e. treat this
  as the second step, not the first, and only build it against real logged misses from Option A's
  honest-failure path (every "I couldn't tell what you're looking for" is a candidate training
  example and a signal of real demand for this).

### Option C — Keep a generative model, but constrain it structurally instead of patching bug-by-bug
If you don't want to lose Ollama's free-form phrasing coverage yet: instead of continuing to add
one exclusion rule per discovered hallucination, adopt one blanket policy up front — *any* LLM-
proposed value must be independently verifiable against the question's own text or the known
vocabulary (which is exactly the fix just shipped: a topic word must literally appear in the
question). This turns "LLM output" into "LLM as a suggestion extractor over a closed candidate
set," which is a smaller conceptual change than Option B but keeps the same non-determinism and
runtime-dependency costs described in Section 3.

- **Cost:** low (mostly done already — the groundedness check from today's fix is section 3's
  pattern 3 generalized).
- **Benefit:** keeps today's phrasing coverage without further one-off patching.
- **Limit:** doesn't solve latency/availability/non-determinism; still a dependency on a running
  Ollama daemon; still needs live-testing (not just unit tests) to catch future failure modes,
  since any new prompt wording or model upgrade can reintroduce a new flavor of the same bug.

## 5. Recommendation

Given the actual bug history (three hallucination bugs, zero missed-phrasing bugs reported this
session) and the project's own stated design principle ("facts from the DB only, no LLM-written
data," deterministic by default): **Option A is the right default.** Turn Ollama off
(`AGENT_USE_OLLAMA=0`, already a supported flag — this requires no code change to try) and see
how much real phrasing coverage is actually lost by running the existing example question set and
a deliberately varied set of rephrasings through the rules-only path. Where a real gap shows up,
add a rule (synonym, regex, `TOPIC_SYNONYMS` entry) with a unit test — the same pattern that
already fixed every bug this session, just applied proactively instead of reactively.

Revisit Option B only if, after a real round of rules-only testing, there's a backlog of genuine
phrasing misses that no reasonable number of hand-written patterns seems to converge on — and
build its training data from the actual logged misses, not synthetic guesses, so the model is
trained on the real failure distribution rather than an imagined one.

## 6. Concrete next steps to "get the questionnaire work done" without the LLM

1. Set `AGENT_USE_OLLAMA=0` in the demo's environment and restart it; confirm the footer says
   "Question understanding: rules" (no Ollama).
2. Run the full example set (`EXAMPLES` in `src/agent/agent.py`) plus at least one deliberate
   rephrasing of each (synonyms, reordered clauses, extra filler words) through `/api/ask` or the
   browser UI; record anything that returns `type: "help"` ("I couldn't tell what you're looking
   for") or a wrong-looking answer.
3. For each real miss, add the smallest rule that fixes it (a word to `STOPWORDS`, a synonym to
   `TOPIC_SYNONYMS`, a new alternative in an existing regex) plus one unit test asserting the
   fix, following the exact pattern already used for every bug fixed this session
   (`src/agent/question.py`, `tests/unit/agent/test_question.py`).
4. Once rules-only coverage feels solid against the real question set, treat the LLM path as
   officially deprecated (update `docs/agent-demo.md`'s "An LLM is optional" line to describe the
   rules-only default plainly) rather than removing the code outright immediately — keeping
   `AGENT_USE_OLLAMA` as an explicit opt-in means the fallback is still there if a teammate wants
   to experiment with Option B or C later, without it being the running default anyone has to
   reason about.
