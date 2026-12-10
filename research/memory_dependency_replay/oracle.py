"""Full-replay dependency oracle for a bounded, complete synthetic stream.

This deliberately contains no incremental planner, ranker, or runtime reader.
The equality operator concerns the exact fixture's result/dependency set, not
semantic similarity, production publication freshness, or action authority.
"""
import argparse
from base64 import b64encode
from dataclasses import dataclass
from hashlib import sha256
import json
from pathlib import Path


def canonical(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")


def digest(raw):
    return sha256(raw).hexdigest()


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def tick(value):
    return type(value) is int and value >= 0


def identifier(value):
    return type(value) is str and 0 < len(value) <= 160 and value.isascii() and value.strip() == value


@dataclass(frozen=True)
class Event:
    seq: int
    scope: str
    key: str
    occurrence: str
    valid_from: int
    expires_at: int
    body: str

    @classmethod
    def parse(cls, e):
        require(type(e) is dict and e.keys() == cls.__annotations__.keys(), "invalid event shape")
        require(tick(e["seq"]) and e["seq"] > 0, "invalid commit sequence")
        require(all(identifier(e[k]) for k in ("scope", "key", "occurrence")), "invalid event identity")
        require(tick(e["valid_from"]) and tick(e["expires_at"]) and e["valid_from"] < e["expires_at"],
                "invalid effective interval")
        require(type(e["body"]) is str, "invalid source")
        require(0 < len(e["body"].encode("utf-8")) <= 2048, "invalid source length")
        return cls(**e)

    def evidence(self):
        body = self.body.encode("utf-8")
        return {"commit_seq": self.seq, "occurrence": self.occurrence,
                "valid_from": self.valid_from, "expires_at": self.expires_at,
                "source_utf8_base64": b64encode(body).decode("ascii"), "source_sha256": digest(body)}


@dataclass(frozen=True)
class Query:
    scope: str
    key: str

    def __post_init__(self):
        require(identifier(self.scope) and identifier(self.key), "invalid query")

    def wire(self):
        return {"scope": self.scope, "key": self.key}


class FullReplay:
    """Treat no active match as an exact negative fact only in this closed test world."""

    def __init__(self, records):
        require(isinstance(records, (list, tuple)) and len(records) <= 10_000, "invalid bounded stream")
        self.events = tuple(Event.parse(row) for row in records)
        require(all(e.seq == i for i, e in enumerate(self.events, start=1)), "non-contiguous commit stream")
        require(len({(e.scope, e.occurrence) for e in self.events}) == len(self.events), "duplicate scoped occurrence")

    def receipt(self, query, *, known_through, effective_at):
        require(isinstance(query, Query), "invalid query")
        require(tick(known_through) and known_through <= len(self.events), "invalid pinned commit cut")
        require(tick(effective_at), "invalid effective point")
        matches = []
        # Replay the complete committed prefix for every query, even a prior EMPTY.
        for event in self.events[:known_through]:
            if ((event.scope, event.key) == (query.scope, query.key) and
                    event.valid_from <= effective_at < event.expires_at):
                matches.append(event.evidence())
        result = {"query": query.wire(), "status": "RESOLVED" if matches else "EMPTY", "active_evidence": matches}
        # Exclude evaluation clocks from material equality. Persist both clocks in the distinct receipt.
        envelope = {"schema": "og.memory.synthetic-replay-receipt/v1", "world": "complete_fixture",
                    "known_through": known_through, "effective_at": effective_at, "result": result,
                    "result_sha256": digest(canonical(result))}
        return envelope


def compare(prior, now):
    """Return the exact active-set difference; a later evaluation cut alone is not invalidation."""
    require(prior["result"]["query"] == now["result"]["query"], "incomparable query")
    require(prior["known_through"] <= now["known_through"] and
            prior["effective_at"] <= now["effective_at"], "incomparable cuts")
    for row in (prior, now):
        require(row["result_sha256"] == digest(canonical(row["result"])), "material result digest disagrees")
    left = {m["occurrence"]: m for m in prior["result"]["active_evidence"]}
    right = {m["occurrence"]: m for m in now["result"]["active_evidence"]}
    return {"invalidate": prior["result_sha256"] != now["result_sha256"],
            "from": prior["result"]["status"], "to": now["result"]["status"],
            "added": sorted(right.keys() - left.keys()), "removed": sorted(left.keys() - right.keys()),
            "replaced": sorted(k for k in left.keys() & right.keys() if left[k] != right[k])}


def run(fixture):
    require(type(fixture) is dict and fixture.keys() == {"events", "queries", "cuts"}, "invalid fixture")
    require(type(fixture["queries"]) is dict and fixture["queries"].keys() == {"target", "unrelated"}, "invalid queries")
    require(type(fixture["cuts"]) is list and len(fixture["cuts"]) > 1, "invalid fixture cuts")
    queries = {name: Query(**spec) for name, spec in fixture["queries"].items()}
    corpus = FullReplay(fixture["events"])
    first = fixture["cuts"][0]
    # Capture early bytes from just the then-existing committed prefix, before future rows are seen.
    prior_prefix = FullReplay(fixture["events"][:first["known_through"]])
    cut = lambda frame: {"known_through": frame["known_through"], "effective_at": frame["effective_at"]}
    originals = {name: canonical(prior_prefix.receipt(query, **cut(first))) for name, query in queries.items()}
    previous = {name: json.loads(raw) for name, raw in originals.items()}
    steps = []
    for frame in fixture["cuts"][1:]:
        require(identifier(frame["label"]), "invalid frame")
        latest = {name: corpus.receipt(query, **cut(frame)) for name, query in queries.items()}
        steps.append({"label": frame["label"], **cut(frame), "changes": {
            name: compare(previous[name], latest[name]) for name in queries
        }, "receipts": latest})
        previous = latest
    replay = {name: canonical(corpus.receipt(query, **cut(first))) for name, query in queries.items()}
    require(replay == originals, "archived prior bytes changed")
    return {"schema": "og.memory.synthetic-dependency-replay/v1", "initial": {
        name: {"receipt": json.loads(raw), "receipt_sha256": digest(raw)}
        for name, raw in originals.items()
    }, "steps": steps, "archive_replay_byte_identical": True}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--fixture", type=Path, default=Path(__file__).with_name("fixture.json"))
    args = parser.parse_args()
    print(canonical(run(json.loads(args.fixture.read_bytes()))).decode("utf-8"))


if __name__ == "__main__":
    main()
