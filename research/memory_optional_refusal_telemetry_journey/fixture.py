"""Fresh synthetic raw responses for telemetry and exact old-parser parity."""
from dataclasses import asdict
import json

from ..memory_publication_race import runner as race

IDS = ("cand-lantern-alpha", "cand-spindle-beta")
OTHER = "cand-offsite-zeta"
MARKERS = ("RAW_CANARY_mauve_lever", "fixture://screened/ink-canary",
           "HOST_PRIVATE_fixture-tenant-lilac", "DUPLICATE_BODY_lens")

# The malformed responses use fictional canaries, never real account records.
# Every case independently fixes whether a transport exists and an old parser
# could yield exact ranked identifiers; none substitutes for real model output.
def compact(eligibility, ranks, **extra):
    return json.dumps({"v": 1, "eligibility": eligibility, "ranked_ids": ranks} | extra,
                      separators=(",", ":"), ensure_ascii=False)


def frozen():
    a, b = IDS
    both = {a: "D11", b: "T11"}
    none = {a: "N00", b: "U10"}
    cases = [
        ("ranked-two-order", IDS, compact(both, [b, a]), "ranked", (b, a), None),
        ("ranked-one-padded", IDS, " \t" * 43 + compact({a: "D11", b: "N00"}, [a]), "ranked", (a,), None),
        ("true-empty", IDS, compact(none, []), "empty", (), None),
        ("true-empty-padded", IDS, compact(none, []) + "\r\n " * 201, "empty", (), None),
        ("absent-backend", IDS, None, "unavailable", (), None),
        ("native-refused", IDS, None, "native_refused", (), None),
        ("coverage-missing", IDS, compact({a: "D11"}, [a]), "refused", (), "coverage"),
        ("coverage-foreign", IDS, compact({a: "D11", OTHER: "N00"}, [a]), "refused", (), "coverage"),
        ("coverage-nonobject", IDS, compact([[a, "N00"]], []), "refused", (), "coverage"),
        ("coverage-bad-code", IDS, compact({a: "D11", b: MARKERS[0]}, [a]), "refused", (), "schema"),
        ("contradiction-omits-positive", IDS, compact(both, [a]), "refused", (), "rank"),
        ("contradiction-ranks-ineligible", IDS, compact(none, [b]), "refused", (), "rank"),
        ("rank-foreign", IDS, compact(both, [a, OTHER]), "refused", (), "rank"),
        ("rank-repeat", IDS, compact(both, [a, a]), "refused", (), "rank"),
        ("duplicate-json-key", IDS,
         '{"v":1,"eligibility":{"%s":"N00","%s":"%s","%s":"U10"},"ranked_ids":[]}'
         % (a, a, MARKERS[3], b), "refused", (), "schema"),
        ("wrong-version", IDS, compact(none, [], v=3), "refused", (), "version"),
        ("bool-version", IDS, compact(none, [], v=True), "refused", (), "version"),
        ("wrong-json-shape", IDS, json.dumps([MARKERS[1], MARKERS[2]]), "refused", (), "schema"),
        ("malformed-unicode-json", IDS, '{ "é": "' + MARKERS[0] + "Ω" * 27, "refused", (), "schema"),
        ("oversized-json", IDS, compact(none, []) + "\t" * 8192, "refused", (), "schema"),
    ]
    return [{"case": name, "ids": tuple(ids), "content": payload, "kind": kind,
             "expected_ranked": tuple(ranks), "failure_family": defect}
            for name, ids, payload, kind, ranks, defect in cases]


CONSUMER = "fixture-conservation-reviewer"
SOURCES = ("fixture://screened/chronicle-north", "fixture://screened/chronicle-east")
PINNABLE = {
    "corpus": "og.memory-optional-context.corpus/v1",
    "enrollment": "og.memory-optional-context.enrollment/v1",
    "links": "og.memory-optional-candidate-selection.links/v1",
    "experiment": "og.memory-optional-local-ranking.experiment/v1",
    "attempts": "og.memory-optional-refusal-telemetry.attempts/v1",
}
TICK = 305

def record(ident, ref, at, *, scope=race.MAIN):
    return {"id": ident, "scope": asdict(scope), "channel": "artifact",
            "topic": "fictional lens storage maintenance", "summary": MARKERS[2],
            "source_ref": ref, "available_from": at, "expires_at": None}


def corpus():
    a, b = IDS
    return {"schema": PINNABLE["corpus"], "items": [
        record(OTHER, "fixture://screened/offsite", TICK, scope=race.PEER),
        record(b, SOURCES[1], TICK - 1), record(a, SOURCES[0], TICK),
        record("future-shadow-bolt", "fixture://screened/future", TICK + 1)]}


def enrollment(corpus_sha):
    return {"schema": PINNABLE["enrollment"], "corpus_sha256": corpus_sha, "consumers": [
        {"consumer": CONSUMER, "scope": asdict(race.MAIN), "channels": ["artifact"],
         "need": "Inspect a fictional optical rack at end of season.", "pull_terms": ["rack"],
         "as_of_tick": TICK, "candidate_limit": 2, "feed_limit": 2, "feed_byte_budget": 180}]}


def links(corpus_sha, enrollment_sha):
    return {"schema": PINNABLE["links"], "corpus_sha256": corpus_sha, "enrollment_sha256": enrollment_sha,
            "seeds": [{"consumer": CONSUMER, "seed_ids": []}], "edges": []}


def experiment(corpus_sha, enrollment_sha, links_sha):
    return {"schema": PINNABLE["experiment"], "corpus_sha256": corpus_sha, "enrollment_sha256": enrollment_sha,
            "links_sha256": links_sha, "arm": "recent", "model": None}


def attempt(case):
    states = {"unavailable": "OPERATIONAL_UNAVAILABLE", "native_refused": "NATIVE_REFUSED"}
    return {"consumer": CONSUMER, "state": states.get(case["kind"], "REPLY"), "content": case["content"]}


def attempts(pins, cases):
    return {"schema": PINNABLE["attempts"], **{f"{tag}_sha256": pin for tag, pin in pins.items()},
            "attempts": [attempt(case) for case in cases]}
