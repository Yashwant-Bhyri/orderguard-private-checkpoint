"""Optional, shadow-only preselection from a separate host-pinned metadata fixture."""
from dataclasses import asdict, dataclass

from ..memory_optional_action_fit import action_fit as prior
from ..memory_optional_candidate_selection import selection
from ..memory_optional_compact_coverage import coverage
from ..memory_optional_context import router as r
from ..memory_optional_local_ranking import ranking as native

ENROLLMENT = "og.memory-optional-source-applicability.enrollment/v1"
RESULT = "og.memory-optional-source-applicability.result/v1"
MATCH = "VERIFIED_MATCH"
MISMATCH = "VERIFIED_MISMATCH"
UNKNOWN = "UNKNOWN"
ARMS = ("baseline", "treatment")
NO_CANDIDATES = ("LOCAL_UNAVAILABLE", "NO_CANDIDATES", (), False)


@dataclass(frozen=True)
class Coordinate:
    dimension: str
    value: str


def _coordinate(row):
    # Exact typed comparison, not inference from source prose, task prose or IDs.
    return Coordinate(r._match(row["dimension"]), r._match(row["value"]))


def load_applicability(path, pin, corpus, consumers, corpus_pin, enrollment_pin):
    """Independently pinned exact assertion/ref binding within already enrolled data."""
    obj = r._pinned(path, pin, 512 * 1024)
    r._fields(obj, "schema corpus_sha256 enrollment_sha256 requests assertions")
    if (obj["schema"], obj["corpus_sha256"], obj["enrollment_sha256"]) != (
            ENROLLMENT, corpus_pin, enrollment_pin):
        raise r.Refused("applicability does not bind exact corpus and enrollment")
    enrolled = {cfg.consumer for cfg in consumers}
    items = {item.id: item for item in corpus}
    requests, assertions = {}, {}
    for row in r._list(obj["requests"], r.MAX_CONSUMERS):
        r._fields(row, "consumer dimension value")
        key = r._match(row["consumer"])
        if key not in enrolled or key in requests:
            raise r.Refused("unscoped or duplicate applicability request")
        requests[key] = _coordinate(row)
    for row in r._list(obj["assertions"], r.MAX_ITEMS):
        r._fields(row, "id source_ref dimension value")
        key = r._match(row["id"])
        ref = r._match(row["source_ref"], r.SOURCE_REF)
        item = items.get(key)
        if item is None or item.channel not in r.CHANNELS or item.source_ref != ref or key in assertions:
            raise r.Refused("unscoped or ambiguous applicability assertion")
        assertions[key] = _coordinate(row)
    return requests, assertions


def classify(query, source):
    """Non-comparable domains stay unknown and can still suggest an analogy."""
    if query is None or source is None or query.dimension != source.dimension:
        return UNKNOWN
    return MATCH if query.value == source.value else MISMATCH


def _arm(ranker, model, consumer, pool):
    # Only the existing reduced cards reach inference; pins, scope and sidecar do not.
    views = tuple(r.ScoringItem(item.id, item.topic, item.summary) for item in pool)
    verdict = ranker(model, consumer.need, views) if views else NO_CANDIDATES
    return prior._redact(verdict, {item.id: item for item in pool}, consumer)


def compare(corpus, consumers, seeds, arcs, arm, model, requests, assertions,
            ranker=coverage.compact_rank, *, call_order="baseline-first"):
    if len(consumers) > native.MAX_ROLES or arm not in ("recent", "linked"):
        raise r.Refused("invalid role count or candidate pool")
    if call_order not in ("baseline-first", "treatment-first"):
        raise r.Refused("unsupported call order")
    order = ARMS if call_order == "baseline-first" else ARMS[::-1]
    out, admitted = [], {}
    for consumer in consumers:
        eligible = r.eligible(corpus, consumer)
        recent, linked, _ = selection.candidate_pools(eligible, consumer, seeds[consumer.consumer], arcs)
        baseline = recent if arm == "recent" else linked
        query = requests.get(consumer.consumer)
        states = {item.id: classify(query, assertions.get(item.id)) for item in baseline}
        treatment = tuple(item for item in baseline if states[item.id] != MISMATCH)
        pools = {"baseline": baseline, "treatment": treatment}
        verdicts = {name: _arm(ranker, model, consumer, pools[name]) for name in order}
        out.append({"consumer": consumer.consumer, "scope": asdict(consumer.scope), "arm": arm,
                    "candidate_ids": list(states), "treatment_candidate_ids": [i.id for i in treatment],
                    "applicability": states, **verdicts})
        admitted[consumer.consumer] = frozenset(item.id for item in eligible)
    return out, admitted


def annotate(results, admitted, path, pin, corpus_pin, enrollment_pin):
    gold = r.load_gold(admitted, path, pin, corpus_pin, enrollment_pin)
    for row in results:
        truth = gold[row["consumer"]]
        row["metrics"] = {key: (r.comparison_metrics(row[key]["feed_ids"], truth)
                                if row[key]["status"] in prior.VALID else None) for key in ARMS}
    return results


def output(status, rows=(), model=None, *, call_order=None):
    return {**native.output(status, rows, model), "schema": RESULT, "call_order": call_order}
