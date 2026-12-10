"""Offline two-source operator display, not a current-authorization surface."""
import argparse
from dataclasses import asdict
from pathlib import Path
import sqlite3

from ..decision_memory_routes import routes
from ..memory_book_shards import entrypoints, registry
from ..memory_native_tool import server as native
from ..memory_required_context import inbox

SCHEMA = "og.memory-complete-evidence.offline-view/v1"
PIN_SCHEMA = "og.memory-complete-evidence.synthetic-host/v1"
ERRORS = (OSError, sqlite3.Error, ValueError, TypeError, KeyError, UnicodeError, routes.Gap)


def _expect(condition):
    if not condition:
        raise ValueError("invalid synthetic display binding")


def _event(subscription, event, frontier, tick, state):
    if event is None:
        return False
    identity = routes.sha(routes.raw_json({
        "schema": inbox.EVENT, "consumer": subscription.consumer, "shard": subscription.shard,
        "prior_receipt_sha256": subscription.prior_receipt_sha256,
        "scope_layout_sha256": subscription.layout_sha256, "frontier": asdict(frontier),
    }))
    return (event["schema"] == inbox.EVENT and event["event_id"] == identity
            and event["invalidated_frontier"] == asdict(frontier)
            and event["observed_effective_tick"] == tick and event["delivery_state"] == state)


def _fresh(read, scope, latest, tick, root_key, leaf_key, producer):
    _expect(read["schema"] == native.READ_SCHEMA and read["authorizes_action"] is False
            and read["status"] == "RESOLVED")
    packet = read["packet"]
    _expect(packet["schema"] == routes.SCHEMA and packet["status"] == "RESOLVED"
            and packet["authorizes_action"] is False and packet["roots"] == [root_key]
            and packet["cut"] == {**asdict(latest), "scope": asdict(scope), "effective_tick": tick}
            and packet["optional"] == [] and len(packet["required"]) == 2)
    digest = packet["receipt_sha256"]
    _expect(digest == routes.sha(routes.raw_json({k: v for k, v in packet.items() if k != "receipt_sha256"})))
    leaf, root = packet["required"]
    _expect(leaf["claim_key"] == leaf_key and root["claim_key"] == root_key
            and type(leaf["seq"]) is int and type(root["seq"]) is int
            and 1 <= leaf["seq"] < root["seq"] <= latest.committed_seq
            and leaf["arrival_id"] != root["arrival_id"]
            and leaf["kind"] in ("source", "revision") and root["kind"] == "decision"
            and leaf["source_sha256"] != root["source_sha256"])
    result = []
    for role, span in (("required dependency", leaf), ("root", root)):
        fragment = span["quote"].encode("utf-8")
        _expect(span["producer"] == producer and routes.token(span["arrival_id"])
                and span["kind"] in ("source", "revision", "decision")
                and registry._proof(span["source_sha256"])
                and type(span["start"]) is int and type(span["end"]) is int
                and 0 <= span["start"] < span["end"]
                and span["end"] - span["start"] == len(fragment)
                and routes.sha(fragment) == span["span_sha256"])
        result.append({"role": role, **{k: span[k] for k in (
            "arrival_id", "claim_key", "seq", "producer", "source_sha256", "span_sha256", "start", "end", "quote")}})
    return {"status": "verified for this read", "cut": packet["cut"], "receipt_sha256": digest,
            "spans": result}

def view(args):
    result = {"schema": SCHEMA, "synthetic_offline": True, "authorizes_action": False,
              "atomic_observation": False, "notice": None,
              "current": {"status": "current evidence unavailable"}}
    try:
        pin, pin_sha = native._json_file(args.pin, 8192)
        _expect(pin_sha == args.pin_sha256 and pin["schema"] == PIN_SCHEMA)
        scope = routes.Scope(**pin["scope"])
        _expect(scope == routes.Scope(args.tenant, args.book, args.generation)
                and args.review == pin["review"])
        layout = registry.load_layout(args.layout, pin["layout_sha256"])
        subscription = inbox.load_subscription(args.subscription, pin["subscription_sha256"])
        shard = pin["shard"]
        _expect(subscription.layout_sha256 == layout.sha256 and subscription.shard == shard
                and subscription.prior_receipt_sha256 == pin["prior_receipt_sha256"]
                and subscription.consumer == pin["consumer"])
        binding = registry.resolve(layout, shard)
        old, latest = (native.Frontier(**pin[name]) for name in ("earlier_cut", "later_cut"))
        tick = pin["effective_tick"]
        leaf_key = pin["required_dependency"]
        _expect(routes.token(leaf_key) and leaf_key != args.review)
        _expect(routes.valid_tick(tick) and binding.enrollment.scope == scope
                and binding.enrollment.roots == (args.review,) and binding.enrollment.effective_tick == tick
                and old in binding.enrollment.publications and latest in binding.enrollment.publications
                and old.committed_seq < latest.committed_seq)
    except ERRORS:
        return result

    try:
        events = inbox.list_events(args.inbox, subscription)["events"]
        selected = next((e for e in events if e["event_id"] == args.notice_id), None)
        prior = next((e for e in events if e.get("invalidated_frontier") == asdict(latest)), None)
        if _event(subscription, prior, latest, tick, "ACKNOWLEDGED") and _event(
                subscription, selected, old, tick, "PENDING"):
            result["notice"] = {"label": "historical and pending", "id": selected["event_id"],
                                "cut": {**asdict(old), "effective_tick": tick},
                                "historical_relative_to": asdict(latest), "authorizes_action": False}
    except ERRORS:
        pass

    try:
        result["current"] = _fresh(entrypoints.read_shard(layout, shard), scope, latest, tick,
                                   args.review, leaf_key, binding.enrollment.producer)
    except ERRORS:
        pass
    return result


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    for name in ("pin", "layout", "subscription", "inbox"):
        parser.add_argument("--" + name, type=Path, required=True)
    for name in ("pin-sha256", "tenant", "book", "generation", "review", "notice-id"):
        parser.add_argument("--" + name, required=True)
    result = view(parser.parse_args(argv))
    print(routes.raw_json(result).decode("utf-8"))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
