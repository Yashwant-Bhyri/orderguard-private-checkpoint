"""Redacted, bounded offline counters for the existing compact reply parser."""
import json

from ..memory_optional_action_fit import action_fit as action
from ..memory_optional_candidate_selection import selection
from ..memory_optional_compact_coverage import coverage
from ..memory_optional_context import router as r
from ..memory_optional_local_ranking import ranking as native

ATTEMPTS = "og.memory-optional-refusal-telemetry.attempts/v1"
RESULT = "og.memory-optional-refusal-telemetry.result/v1"
CLASSES = (
    "VALID_RANKED", "VALID_EMPTY", "OPERATIONAL_UNAVAILABLE", "REFUSED_SCHEMA",
    "REFUSED_VERSION", "REFUSED_COVERAGE", "REFUSED_RANK", "REFUSED_NATIVE",
)
PARSE_FAILURE = (ValueError, TypeError, KeyError, RecursionError)


def _scoped_ids(ids):
    # A bad admitted ID is an input failure, not a failure of the model.
    ids = tuple(ids)
    if not 0 < len(ids) <= native.MAX_CARDS or len(set(r._match(i) for i in ids)) != len(ids):
        raise r.Refused("invalid admitted parser scope")
    return ids


def _diagnose_refusal(content, ids):
    """Fixed stage precedence on a reply already rejected by the stock parser."""
    try:
        if type(content) is not str or not 0 < len(content.encode("utf-8")) <= action.MAX_REVIEW:
            return "REFUSED_SCHEMA"
        parsed = json.loads(content, object_pairs_hook=r._pairs)
        r._fields(parsed, "v eligibility ranked_ids")
    except PARSE_FAILURE:
        return "REFUSED_SCHEMA"
    if type(parsed["v"]) is not int or parsed["v"] != coverage.VERSION:
        return "REFUSED_VERSION"
    slots = parsed["eligibility"]
    if type(slots) is not dict or set(slots) != set(ids):
        return "REFUSED_COVERAGE"
    if any(type(value) is not str or value not in coverage.CODES for value in slots.values()):
        return "REFUSED_SCHEMA"
    # Earlier stages checked on the pinned parser contract; never salvage rank.
    return "REFUSED_RANK"


def classify_reply(content, scoped_ids):
    """Use existing parser as the sole acceptance decision. Return only an enum."""
    ids = _scoped_ids(scoped_ids)
    try:
        accepted = coverage.parse_compact(content, ids)
    except PARSE_FAILURE:
        return _diagnose_refusal(content, ids)
    return "VALID_RANKED" if accepted else "VALID_EMPTY"


def load_attempts(path, pin, pinned, consumers):
    obj = r._pinned(path, pin, 1024 * 1024)
    r._fields(obj, "schema corpus_sha256 enrollment_sha256 links_sha256 experiment_sha256 attempts")
    if obj["schema"] != ATTEMPTS or any(obj[key] != exact for key, exact in pinned.items()):
        raise r.Refused("attempt log not pinned to this invocation")
    names = {c.consumer for c in consumers}
    rows = {}
    for item in r._list(obj["attempts"], native.MAX_ROLES):
        r._fields(item, "consumer state content")
        consumer = r._match(item["consumer"])
        state, content = item["state"], item["content"]
        if consumer not in names or consumer in rows:
            raise r.Refused("attempt outside cohort or repeated")
        if state == "REPLY" and type(content) is str:
            rows[consumer] = state, content
        elif state in ("OPERATIONAL_UNAVAILABLE", "NATIVE_REFUSED") and content is None:
            rows[consumer] = state, None
        else:
            raise r.Refused("unexpected synthetic event state")
    if set(rows) != names:
        raise r.Refused("attempts must cover the exact cohort once")
    return rows


def summarize(corpus, consumers, seeds, arcs, arm, attempts):
    if not 0 < len(consumers) <= native.MAX_ROLES or arm not in ("recent", "linked"):
        raise r.Refused("invalid cohort or candidate arm")
    if set(attempts) != {c.consumer for c in consumers}:
        raise r.Refused("attempts do not cover exact cohort")
    counts = dict.fromkeys(CLASSES, 0)
    for cfg in consumers:
        state, content = attempts[cfg.consumer]
        if state == "OPERATIONAL_UNAVAILABLE" and content is None:
            counts["OPERATIONAL_UNAVAILABLE"] += 1
            continue
        eligible = r.eligible(corpus, cfg)
        recent, linked, _ = selection.candidate_pools(eligible, cfg, seeds[cfg.consumer], arcs)
        pool = recent if arm == "recent" else linked
        views = tuple(r.ScoringItem(item.id, item.topic, item.summary) for item in pool)
        if (not views or len(views) > native.MAX_CARDS
                or len(r.raw_json(native.cards(cfg.need, views))) > native.MAX_INPUT):
            raise r.Refused("reported parser outcome for an uninvokable shadow pool")
        if state == "NATIVE_REFUSED" and content is None:
            counts["REFUSED_NATIVE"] += 1
        elif state == "REPLY" and type(content) is str:
            counts[classify_reply(content, tuple(item.id for item in views))] += 1
        else:
            raise r.Refused("unexpected synthetic event state")
    return counts


def output(counts=None):
    return {"schema": RESULT, "status": "REFUSED" if counts is None else "REPORTED", "counts": counts}
