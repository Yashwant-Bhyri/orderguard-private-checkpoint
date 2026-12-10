"""One bounded CLI check: real expiry, partial groups and reference equality."""
from dataclasses import asdict
import json
from pathlib import Path
import subprocess
import sys
import tempfile

from ..decision_memory_routes import routes
from ..memory_book_shards import entrypoints, registry
from ..memory_native_tool import server as native
from ..memory_required_context import inbox
from ..memory_source_intake.intake import Enrollment, Event, Intake
from ..memory_source_intake.verify import require, selected
from . import cohort


def scenario(root):
    host, live = root / "host", root / "live"
    host.mkdir(mode=0o700)
    live.mkdir()
    layout_path = live / "layout.json"
    roster_path = host / "cohort.json"
    books, receipts = {}, {}
    for name, until in (("east", 7), ("west", None)):
        book = live / name
        book.mkdir()
        scope, producer = routes.Scope("synthetic", name, "g1"), "fictional-producer"
        writer = book / registry.WRITER
        story, line = "Fictional exact sunflower allowance.", "Fictional short review."
        with Intake(writer, Enrollment(scope, producer)) as intake:
            for e in (
                Event(scope, producer, "source", "material", "source", story,
                      selected(story, story), effective_until=until),
                Event(scope, producer, "review", "review", "decision", line, selected(line, line),
                      requires=("source",)),
            ):
                require(intake.ingest(e).status == "APPLIED", "source not written")
            prior = intake.read_current(3, ("review",), "", optional_limit=0, archive=True)
        cut = prior["cut"]
        frontier = native.Frontier(cut["committed_seq"], cut["head_sha256"])
        enrolled = {"schema": native.ENROLLMENT_SCHEMA, "scope": asdict(scope), "producer": producer,
                    "effective_tick": 3, "roots": ["review"], "query": "", "optional_limit": 0,
                    "byte_budget": 16384, "publications": [asdict(frontier)]}
        raw = routes.raw_json(enrolled)
        (book / registry.ENROLLMENT).write_bytes(raw)
        (book / registry.LOCK).touch(mode=0o600)
        books[name] = (name, routes.sha(raw))
        receipts[name] = (prior, frontier, writer)
    raw = routes.raw_json(registry.make_layout(live, books))
    layout_path.write_bytes(raw)
    layout_pin = routes.sha(raw)
    layout = registry.load_layout(layout_path, layout_pin)

    members = []
    labels = [("one", "east"), ("two", "west"), ("three", "east"), ("four", "west")]
    for consumer, shard in labels:
        config = {"schema": inbox.SUBSCRIPTION, "consumer": consumer, "shard": shard,
                  "layout_sha256": layout_pin, "prior_receipt_sha256": receipts[shard][0]["receipt_sha256"]}
        raw = routes.raw_json(config)
        sub_name, in_name = consumer + ".subscription.json", consumer + ".inbox.sqlite"
        (host / sub_name).write_bytes(raw)
        members.append({"subscription": sub_name, "subscription_sha256": routes.sha(raw), "inbox": in_name})
    raw = routes.raw_json({"schema": cohort.ENROLLMENT, "layout_sha256": layout_pin, "consumers": members})
    roster_path.write_bytes(raw)
    pin = routes.sha(raw)

    def run(tick, status, code=0, roster_pin=pin):
        cli = subprocess.run([sys.executable, "-B", "-m", "research.memory_context_cohort.cli", "observe",
                              "--layout", str(layout_path), "--cohort", str(roster_path),
                              "--cohort-sha256", roster_pin, "--effective-tick", str(tick)],
                             capture_output=True, timeout=30)
        require(cli.returncode == code and not cli.stderr, f"unexpected cohort exit {cli.returncode}")
        out = json.loads(cli.stdout)
        require(out["status"] == status and out["authorizes_action"] is out["authorizes_reuse"] is False
                and all(text not in cli.stdout for text in (b"Fictional", b'"packet"', b'"quote"')),
                "wrong status or exposed evidence")
        return out

    def publish(shard):
        answer = entrypoints.publish_shard(layout, shard, receipts[shard][1], expected_previous_sha256=None, initialize=True)
        require(answer.status == "PUBLISHED", "selected fixture frontier not published")

    _ = run(3, "REFUSED", 2, "1" * 64)
    require(not list(host.glob("*.sqlite")), "wrong cohort authorization created inbox")
    publish("east")
    partial = run(3, "COHORT_PARTIAL", 2)
    require(partial["prefix_scans"] == 1
            and [(x["shard"], x["prefix_scans"], x["status"]) for x in partial["groups"]] ==
            [("east", 1, "GROUP_OBSERVED"), ("west", 0, "GROUP_UNAVAILABLE")]
            and not (host / members[1]["inbox"]).exists() and not (host / members[3]["inbox"]).exists(),
            "unpublished group was read or created an inbox")
    publish("west")
    initial = run(3, "COHORT_OBSERVED")
    require(initial["prefix_scans"] == 2 and all(x["status"] == "REQUIRED_UNCHANGED" for x in initial["consumers"]),
            "initial published groups were not separated")
    expired = run(7, "COHORT_OBSERVED")
    replay = run(7, "COHORT_OBSERVED")
    notices = []
    for n, item in enumerate(expired["consumers"]):
        require((item["consumer"], item["shard"]) == labels[n], "result order changed")
        original = members[n]
        sub = inbox.load_subscription(host / original["subscription"], original["subscription_sha256"])
        shadow = inbox.observe(host / (sub.consumer + ".shadow.sqlite"), sub, layout_path, 7)
        require(item["status"] == shadow["status"] and item.get("event") == shadow.get("event"),
                "different result from single-subscription reference")
        if item["shard"] == "east":
            notice = item["event"]
            require(notice["observed_effective_tick"] == 7
                    and notice["invalidated_frontier"] == asdict(receipts["east"][1])
                    and notice["reason"] == "MISSING_REQUIRED_CLAIM" and notice["delivery_state"] == "PENDING"
                    and replay["consumers"][n]["status"] == "INVALIDATION_PENDING"
                    and replay["consumers"][n]["event"] == notice, "clock-only notice missing or duplicated")
            notices.append(notice["event_id"])
        else:
            require(item["status"] == "REQUIRED_UNCHANGED", "false dependency in another book")
    require(len(set(notices)) == 2 and expired["prefix_scans"] == replay["prefix_scans"] == 2,
            "consumer event identity or grouped scan count diverged")
    return {"schema": "og.memory-context-cohort.local-observation/v1", "subscriptions": len(members),
            "scan_counts_partial_initial_expiry_retry": [x["prefix_scans"] for x in (partial, initial, expired, replay)],
            "unpublished_group_scanned_or_created_inbox": False, "entire_cohort_matches_single_observations": True,
            "deduplicated_distinct_consumer_notices": len(notices), "effective_time_only_notices": True,
            "same_claim_foreign_book_not_interrupted": True, "wrong_pin_no_inbox": True}


if __name__ == "__main__":
    with tempfile.TemporaryDirectory(prefix="og-memory-context-cohort-") as folder:
        print(json.dumps(scenario(Path(folder).resolve()), sort_keys=True, indent=2))
