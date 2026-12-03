"""Rule-based question understanding. Deterministic, so the demo never guesses."""

from dataclasses import dataclass, field
from datetime import date
import re
from typing import Optional

COUNTY = "Galway County Council"
CITY = "Galway City Council"

# Words that are noise for topic-term extraction, but NOT removed from the question before
# the range regexes below run -- "last", "since", "between", "months" etc. carry real meaning
# for date-range parsing and must stay visible to RANGE_RE / SINCE_RE / SPAN_RE.
STOPWORDS = set(
    """a an the of for to in on at by with about and or is are was were be been being do does did
    what which who whom whose why how when where show me list give tell find any all some want wants
    there their this that these those it its i we you my our your please can could would should
    many much number count total planning application applications app apps ref reference
    permission permissions decision decisions decided status detail details info information
    describe description explain explanation statistics statistic stats breakdown summary
    galway county city council co year years since during between from than more most
    reason reasons refused refusal refusals rejected reject rejection turned down granted grant
    grants approved approval approve accepted accept conditions condition conditional
    near around within get got have has had give given also only just like such
    mention mentions mentioning apply applies applied relating related regarding concerning involving
    contain contains containing say says said mentioned recent latest
    january february march april may june july august september october november december
    jan feb mar apr jun jul aug sep sept oct nov dec month months last past tell
    week weeks day days
    s t""".split()
)

TOPIC_SYNONYMS = {
    "wastewater": ["wastewater", "septic", "percolation", "effluent", "treatment"],
    "sewage": ["sewage", "septic", "wastewater", "effluent"],
    "septic": ["septic", "percolation", "wastewater"],
    "flood": ["flood", "flooding"],
    "flooding": ["flood", "flooding"],
    "traffic": ["traffic", "road", "sightline", "sightlines"],
    "sightlines": ["sightline", "sightlines", "visibility"],
    "parking": ["parking", "car"],
    "heritage": ["heritage", "protected", "archaeological", "archaeology"],
    "archaeology": ["archaeological", "archaeology", "monument"],
    "landscape": ["landscape", "visual", "scenic"],
    "housing": ["housing", "dwelling", "house"],
    "ecology": ["ecology", "habitat", "bat", "bats", "species"],
}


@dataclass
class ParsedQuestion:
    text: str
    refs: list[str] = field(default_factory=list)
    authority: Optional[str] = None
    year: Optional[int] = None
    decision: Optional[str] = None  # "REFUSED" | "CONDITIONAL"
    decisions: list[str] = field(default_factory=list)  # set instead of `decision` when the
    # question asks for more than one decision at once ("refused and accepted applications")
    place: Optional[str] = None
    topic_terms: list[str] = field(default_factory=list)  # words as asked, for display
    topic_groups: list[list[str]] = field(default_factory=list)  # each word with its synonyms
    wants_count: bool = False
    wants_reasons: bool = False
    wants_conditions: bool = False
    month: Optional[int] = None
    asks_item_text: bool = False  # "why", "reasons", "conditions": show the wording, not just a list
    is_help: bool = False
    # Relative/open/span time phrase ("last 4 months", "since March", "between March and June
    # 2026"). Resolved to concrete (date_from, date_to) by resolve_date_range() once "now" is
    # known (see agent.py); left as a request here because this module has no DB access.
    date_range_request: Optional["DateRangeRequest"] = None
    date_from: Optional[str] = None  # "YYYY-MM-DD", inclusive, set once resolved
    date_to: Optional[str] = None    # "YYYY-MM-DD", exclusive, set once resolved
    unresolved_time_phrase: Optional[str] = None  # set if a time phrase was seen but could not be resolved
    carried_ref: bool = False     # true if refs came from `prior`, not from this question's own text
    carried_filters: list[str] = field(default_factory=list)  # field names filled in from `prior`

    def as_dict(self) -> dict:
        return {
            "refs": self.refs, "authority": self.authority, "year": self.year, "decision": self.decision,
            "decisions": self.decisions,
            "month": self.month, "place": self.place, "topic_terms": self.topic_terms, "wants_count": self.wants_count,
            "wants_reasons": self.wants_reasons, "wants_conditions": self.wants_conditions,
            "date_from": self.date_from, "date_to": self.date_to,
        }


@dataclass
class Prior:
    """What the client resends from the previous turn's answer, so the server stays
    stateless (no session id, no server-side store) while still supporting a follow-up like
    "what about its conditions?" or "and in 2025?". Built from the previous answer's own
    `parsed` dict and, when that turn named exactly one application, its ref/authority."""
    ref: Optional[str] = None
    authority: Optional[str] = None
    decision: Optional[str] = None
    decisions: list[str] = field(default_factory=list)
    year: Optional[int] = None
    month: Optional[int] = None
    date_from: Optional[str] = None
    date_to: Optional[str] = None
    place: Optional[str] = None
    topic_terms: list[str] = field(default_factory=list)
    topic_groups: list[list[str]] = field(default_factory=list)


# Cues that this question depends on the previous turn rather than standing alone. Checked
# against the *whole* question, not word-by-word, since "it" alone is too common a word to
# treat as a pronoun cue without this context (e.g. it would wrongly fire on "is it granted
# in Clifden", which already names its own place and decision).
PRONOUN_CUE_RE = re.compile(
    r"^\s*(?:and\s+|but\s+|so\s+)?"
    r"(?:what about|how about|and what about|what's|whats|and\s)?\s*"
    r"(?:its?\b|that one\b|this one\b)"
    r"|\bthe same (?:one|application)\b", re.I
)
CONTINUATION_PREFIX_RE = re.compile(
    r"^\s*(?:and|but|also|what about|how about)\b"
    r"|\b(?:more (?:detail|details|info|information)|in detail|tell me more|describe more|"
    r"elaborate|can you (?:describe|explain|tell me) more)\b",
    re.I,
)


@dataclass
class DateRangeRequest:
    """An unresolved relative/open/span time phrase, found by parse_question but not yet
    turned into concrete dates (that needs "now", which this module does not know)."""
    kind: str  # "last_n" | "since" | "span"
    phrase: str  # the matched text, for an honest error message if resolution fails
    n: Optional[int] = None
    unit: Optional[str] = None  # "day" | "week" | "month" | "year"
    since_year: Optional[int] = None
    since_month: Optional[int] = None
    span_from_month: Optional[int] = None
    span_from_year: Optional[int] = None
    span_to_month: Optional[int] = None
    span_to_year: Optional[int] = None


REF_CONTEXT_RE = re.compile(r"\b(?:ref(?:erence)?|application|app|file|no\.?|number|#)\s*[:#]?\s*(\d{3,8})\b", re.I)
NUMBER_RE = re.compile(r"(?<![\d/])(\d{3,8})(?![\d/])")
YEAR_RE = re.compile(r"\b(20[0-3]\d)\b")
MONTHS = {name: i for i, names in enumerate([
    ("january", "jan"), ("february", "feb"), ("march", "mar"), ("april", "apr"), ("may",),
    ("june", "jun"), ("july", "jul"), ("august", "aug"), ("september", "sep", "sept"),
    ("october", "oct"), ("november", "nov"), ("december", "dec")], start=1) for name in names}
MONTH_RE = re.compile(r"\b(" + "|".join(sorted(MONTHS, key=len, reverse=True)) + r")\b", re.I)
PLACE_RE = re.compile(r"\b(?:in|at|near|around)\s+([A-Za-zÁÉÍÓÚáéíóú'’\-]+(?:\s+[A-Z][A-Za-zÁÉÍÓÚáéíóú'’\-]+)?)")

UNIT_WORDS = {"day": "day", "days": "day", "week": "week", "weeks": "week",
              "month": "month", "months": "month", "year": "year", "years": "year"}
LAST_N_RE = re.compile(
    r"\b(?:last|past)\s+(\d+|a|an|one|two|three|four|five|six|seven|eight|nine|ten|twelve)?\s*"
    r"(day|days|week|weeks|month|months|year|years)\b", re.I
)
WORD_NUMBERS = {"a": 1, "an": 1, "one": 1, "two": 2, "three": 3, "four": 4, "five": 5,
                "six": 6, "seven": 7, "eight": 8, "nine": 9, "ten": 10, "twelve": 12}
SINCE_YEAR_RE = re.compile(r"\bsince\s+(20[0-3]\d)\b", re.I)
SINCE_MONTH_RE = re.compile(
    r"\bsince\s+(" + "|".join(sorted(MONTHS, key=len, reverse=True)) + r")\b(?:\s+(20[0-3]\d))?", re.I
)
BETWEEN_RE = re.compile(
    r"\bbetween\s+("
    + "|".join(sorted(MONTHS, key=len, reverse=True))
    + r")\s*(?:(\d{4}))?\s+and\s+("
    + "|".join(sorted(MONTHS, key=len, reverse=True))
    + r")\s*(?:(\d{4}))?", re.I
)


def _extract_date_range_request(t: str) -> Optional[DateRangeRequest]:
    """Detect (but do not resolve -- that needs "now") a relative, open-ended, or span time
    phrase. Tried most-specific first so "between March and June 2026" isn't also read as a
    bare "since"/"last N" match on a sub-phrase."""
    m = BETWEEN_RE.search(t)
    if m:
        from_name, from_year, to_name, to_year = m.groups()
        return DateRangeRequest(
            kind="span", phrase=m.group(0),
            span_from_month=MONTHS[from_name.lower()], span_from_year=int(from_year) if from_year else None,
            span_to_month=MONTHS[to_name.lower()], span_to_year=int(to_year) if to_year else None,
        )

    m = SINCE_YEAR_RE.search(t)
    if m:
        return DateRangeRequest(kind="since", phrase=m.group(0), since_year=int(m.group(1)))

    m = SINCE_MONTH_RE.search(t)
    if m:
        month_name, year = m.group(1), m.group(2)
        return DateRangeRequest(
            kind="since", phrase=m.group(0),
            since_month=MONTHS[month_name.lower()], since_year=int(year) if year else None,
        )

    m = LAST_N_RE.search(t)
    if m:
        n_word, unit_word = m.groups()
        if not n_word:
            n = 1
        elif n_word.isdigit():
            n = int(n_word)
        else:
            n = WORD_NUMBERS.get(n_word.lower(), 1)
        return DateRangeRequest(kind="last_n", phrase=m.group(0), n=n, unit=UNIT_WORDS[unit_word.lower()])

    return None


def parse_question(text: str, prior: Optional[Prior] = None) -> ParsedQuestion:
    q = ParsedQuestion(text=text.strip())
    t = q.text
    low = t.lower()

    if re.fullmatch(r"\s*(help|\?|what can you do\??|hi|hello)\s*", low):
        q.is_help = True
        return q

    if re.search(r"\bcity\b", low) and not re.search(r"\bcounty\b", low):
        q.authority = CITY
    elif re.search(r"\bcounty\b", low):
        q.authority = COUNTY

    # References: explicit ("ref 2447", "application 268") always count; bare numbers
    # count when 5+ digits, or 3-4 digits that cannot be a year.
    refs = [m.group(1) for m in REF_CONTEXT_RE.finditer(t)]
    for m in NUMBER_RE.finditer(t):
        num = m.group(1)
        if num in refs:
            continue
        if len(num) >= 5 or (len(num) <= 4 and not YEAR_RE.fullmatch(num)):
            refs.append(num)
    q.refs = list(dict.fromkeys(refs))

    years = [int(y) for y in YEAR_RE.findall(t) if y not in q.refs]
    if years:
        q.year = years[0]

    wants_refused = bool(re.search(r"\brefus|\breject|\bturned down|\bdenied", low))
    wants_granted = bool(re.search(r"\bgrant|\bapprov|\baccept|\bpermitted\b", low))
    wants_conditional_only = bool(re.search(r"\bcondition", low)) and not wants_granted
    if wants_refused and wants_granted:
        # Both decision vocabularies named together ("refused and accepted applications",
        # "refused or granted") -- a real request for both, not one cancelling the other.
        q.decisions = ["REFUSED", "CONDITIONAL", "UNCONDITIONAL"]
    elif wants_refused:
        q.decision = "REFUSED" if not wants_conditional_only else None
    elif wants_granted or wants_conditional_only:
        q.decision = "CONDITIONAL"
    elif re.search(r"\bwhy\b", low):
        q.decision = "REFUSED"
    q.wants_reasons = bool(re.search(r"\bwhy\b|\breasons?\b|\brefus|\breject", low))
    q.wants_conditions = bool(re.search(r"\bconditions?\b", low))
    q.wants_count = bool(re.search(
        r"\bhow many\b|\bnumber of\b|\bcount\b|\btotal\b|\bstatistics?\b|\bstats\b|\bbreakdown\b|\bsummary\b", low))

    q.asks_item_text = bool(re.search(r"\bwhy\b|\breasons?\b|\bconditions?\b", low))

    for m in MONTH_RE.finditer(t):
        word = m.group(1)
        if word.lower() == "may":
            # "may" is usually a verb: accept "May" capitalised, "in/of/during may", or "may 2026"
            before, after = t[:m.start()].lower().rstrip(), t[m.end():]
            if not (word == "May" or re.search(r"\b(in|of|during|since)$", before) or re.match(r"\s+20\d\d", after)):
                continue
        q.month = MONTHS[word.lower()]
        break

    q.date_range_request = _extract_date_range_request(t)
    if q.date_range_request and q.date_range_request.kind == "span":
        # A resolved span is a concrete range, not a single year/month: don't let the plain
        # year/month extraction above also narrow the query to one point inside that range.
        q.year = None
        q.month = None

    for m in PLACE_RE.finditer(t):
        place = m.group(1).strip(" '’-")
        first = place.split()[0].lower() if place else ""
        if (place.lower() in STOPWORDS or first in MONTHS or first in STOPWORDS
                or YEAR_RE.fullmatch(place) or place.isdigit()):
            continue
        q.place = place
        break

    words = re.findall(r"[a-zA-Z][a-zA-Z\-]+", low)
    place_words = set((q.place or "").lower().split())
    for w in words:
        if w in STOPWORDS or w in place_words or len(w) < 3 or w in q.topic_terms:
            continue
        q.topic_terms.append(w)
        q.topic_groups.append(TOPIC_SYNONYMS.get(w, [w]))

    if prior is not None:
        _apply_prior(q, t, prior)
    return q


def _apply_prior(q: ParsedQuestion, t: str, prior: Prior) -> None:
    """Fill in only what THIS question leaves unstated, and only when the question reads as
    a follow-up ("its conditions?", "what about 2025?"), never for an unrelated new question
    that happens to omit a field (plan: "never silently carry over a topic the user didn't
    restate when they clearly moved to a new subject"). Mirrors llm.py's merge_llm_filters:
    this question's own reading always wins; prior only fills gaps.
    """
    is_pronoun_cue = bool(PRONOUN_CUE_RE.search(t))
    is_continuation = is_pronoun_cue or bool(CONTINUATION_PREFIX_RE.match(t))

    # The application reference is the one thing that NEEDS an explicit pronoun ("it", "that
    # one") -- a bare continuation prefix like "and in 2025?" after an application answer
    # should re-run as a scoped list/count question, not silently re-target the same ref.
    if not q.refs and is_pronoun_cue and prior.ref:
        q.refs = [prior.ref]
        q.authority = q.authority or prior.authority
        q.carried_ref = True
        return  # a carried reference answers about that one application; other filters don't apply

    if not is_continuation or q.refs:
        return

    if q.decision is None and not q.decisions and (prior.decision or prior.decisions):
        q.decision, q.decisions = prior.decision, list(prior.decisions)
        q.carried_filters.append("decision")
    if q.year is None and q.month is None and q.date_range_request is None and not (q.date_from or q.date_to):
        if prior.date_from or prior.date_to:
            q.date_from, q.date_to = prior.date_from, prior.date_to
            q.carried_filters.append("date_range")
        elif prior.year:
            q.year = prior.year
            q.carried_filters.append("year")
        elif prior.month:
            q.month = prior.month
            q.carried_filters.append("month")
    if q.place is None and prior.place:
        q.place = prior.place
        q.carried_filters.append("place")
    if not q.topic_terms and prior.topic_terms:
        q.topic_terms, q.topic_groups = list(prior.topic_terms), [list(g) for g in prior.topic_groups]
        q.carried_filters.append("topic")


def _add_months(year: int, month: int, delta: int) -> tuple[int, int]:
    total = (year * 12 + (month - 1)) + delta
    return total // 12, total % 12 + 1


def resolve_date_range(req: DateRangeRequest, today: date) -> tuple[Optional[str], Optional[str], Optional[str]]:
    """Resolve a DateRangeRequest to (date_from, date_to, error). date_to is exclusive.

    `today` is the caller's choice of "now" -- pass the latest decision_date actually in the
    data (see agent.answer_question), not wall-clock time, so "last 4 months" means the most
    recent 4 months the data actually covers rather than a window that's mostly empty because
    the feed lags behind real time. On error, (None, None, <message>) -- never guess a range.
    """
    if req.kind == "last_n":
        if req.unit == "day":
            from datetime import timedelta
            date_from = today - timedelta(days=req.n)
        elif req.unit == "week":
            from datetime import timedelta
            date_from = today - timedelta(weeks=req.n)
        elif req.unit == "month":
            y, m = _add_months(today.year, today.month, -req.n)
            date_from = date(y, m, 1)
        else:  # year
            date_from = date(today.year - req.n, today.month, 1)
        return date_from.isoformat(), today.isoformat(), None

    if req.kind == "since":
        if req.since_month is not None:
            year = req.since_year
            if year is None:
                # No year stated: "since September" means the most recent September up to
                # `today`, which is last year's if today's month hasn't reached September yet
                # -- never a month that would put date_from after today (a backward,
                # silently-empty range).
                year = today.year if req.since_month <= today.month else today.year - 1
            date_from = date(year, req.since_month, 1)
            if date_from > today:
                return None, None, f'"{req.phrase}" would start after the most recent data ({today.isoformat()}).'
            return date_from.isoformat(), today.isoformat(), None
        if req.since_year is not None:
            return date(req.since_year, 1, 1).isoformat(), today.isoformat(), None
        return None, None, f'Could not work out a date from "{req.phrase}".'

    if req.kind == "span":
        from_year = req.span_from_year or req.span_to_year or today.year
        to_year = req.span_to_year or req.span_from_year or today.year
        if req.span_from_month > req.span_to_month and from_year == to_year:
            return None, None, f'"{req.phrase}" has an end month before its start month.'
        date_from = date(from_year, req.span_from_month, 1)
        end_y, end_m = _add_months(to_year, req.span_to_month, 1)
        date_to = date(end_y, end_m, 1)
        if req.span_from_year is None and req.span_to_year is None and date_from > today:
            # No year stated and the whole span is still in the future relative to `today`:
            # decision dates are never in the future, so this must mean last year's
            # occurrence -- otherwise "between March and June" asked in January would
            # resolve to a not-yet-happened, data-less range.
            date_from = date(from_year - 1, req.span_from_month, 1)
            date_to = date(end_y - 1, end_m, 1)
        return date_from.isoformat(), date_to.isoformat(), None

    return None, None, f'Could not work out a date from "{req.phrase}".'
