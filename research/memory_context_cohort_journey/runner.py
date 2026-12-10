"""Compare cohort decisions for 256 scoped workers against independent expectations."""
import argparse
import asyncio
import json
from collections import Counter
from dataclasses import asdict
from pathlib import Path
import sys
import tempfile

from ..memory_required_context_journey import runner as prior
from ..memory_native_tool.server import ENROLLMENT_SCHEMA

op, race = prior.operator, prior.race
MAIN, PEER = race.MAIN, race.PEER
wire, sha, need = race.CANONICAL, race.SHA, race.need
PROBE = "research.memory_context_cohort_journey.probe"
CONTEXT = "research.memory_required_context.cli"
COHORT = "og.memory-context-cohort.enrollment/v1"
BEFORE, AFTER = 41, 42
DECISION_COUNTS = {"corrected": 64, "optional": 32, "expiry": 32, "west": 128}
CASES = {
    "corrected": (MAIN, "SUPERSEDED_REQUIRED_DEPENDENCY"),
    "optional": (MAIN, None),
    "expiry": (MAIN, "MISSING_REQUIRED_CLAIM"),
    "west": (PEER, None),
}
SOURCE_25 = "Café cargo ceiling 25."
SOURCE_15 = "Café cargo ceiling 15."
SOURCE_90 = "Café cargo ceiling 90."
UNCHANGED = "REQUIRED_UNCHANGED"
UNAVAILABLE = "OBSERVATION_UNAVAILABLE"
QUEUED = "INVALIDATION_QUEUED"
PENDING = "INVALIDATION_PENDING"
ACKED = "INVALIDATION_ACKNOWLEDGED"


def writer_event(scope, arrival, key, kind, body, *, requires=(), target=None, until=None):
    raw = body.encode()
    return race.Event(scope, race.PRODUCER, arrival, key, kind, body, race.Span(0, len(raw), sha(raw)),
                      effective_until=until, target_arrival_id=target, requires=requires)


def names():
    return [(role, f"{role}-{i:03d}") for role, count in DECISION_COUNTS.items() for i in range(count)]


def apply_initial(db, scope):
    with race.writer(db, scope) as svc:
        def insert(arrival, key, kind, body, **facts):
            event = writer_event(scope, arrival, key, kind, body, **facts)
            need(svc.ingest(event).status == "APPLIED", "fixture failed initial source write")

        insert("cap-old", "cargo-cap", "source", SOURCE_25 if scope == MAIN else SOURCE_90)
        insert("road-old", "route-log", "source", "Fictional approved road routing.")
        insert("lease-old", "route-lease", "source", "Fictional depot lease valid through tick 41.", until=AFTER)
        insert("team-old", "shared-plan", "decision", "Fictional layered base plan.", requires=("cap-old",))
        for role, name in names():
            if CASES[role][0] != scope:
                continue
            if role == "corrected":
                refs = ("team-old",) if int(name[-3:]) % 2 else ("cap-old",)
            elif role == "optional":
                refs = ("road-old",)
            elif role == "expiry":
                refs = ("lease-old",)
            else:
                refs = ("cap-old",)
            insert(name, name, "decision", f"Fictional review {name}.", requires=refs)
        return race.frontier(svc, scope)


def correct(db):
    with race.writer(db, MAIN) as svc:
        event = writer_event(MAIN, "cap-new", "cargo-cap", "revision", SOURCE_15, target="cap-old")
        need(svc.ingest(event).status == "APPLIED", "fixture failed corrective source write")
        return race.frontier(svc, MAIN)


async def prepare(work):
    predicted = work / "preflight.sqlite"
    apply_initial(predicted, MAIN)
    next_a = correct(predicted)
    live = work / "live"
    live.mkdir()
    shards = {MAIN: "east", PEER: "west"}
    paths, original, opts = {}, {}, []
    for scope, shard in shards.items():
        folder = live / shard
        folder.mkdir()
        db = folder / "writer.sqlite"
        paths[scope] = (db, folder / "publication.json")
        original[scope] = apply_initial(db, scope)
        roots = ["corrected-000" if scope == MAIN else "west-000"]
        allowed = [original[scope], next_a] if scope == MAIN else [original[scope]]
        config = wire({"schema": ENROLLMENT_SCHEMA, "scope": asdict(scope), "producer": race.PRODUCER,
                       "effective_tick": BEFORE, "roots": roots, "query": "",
                       "byte_budget": 4096, "optional_limit": 0, "publications": allowed})
        (folder / "enrollment.json").write_bytes(config)
        opts += ["--book", f"{shard}:{shard}:{sha(config)}"]
    layout = live / "layout.json"
    layout_args = ["--layout", str(layout)]
    setup = await op.ok(work, "prepare", layout_args + opts, "PREPARED", write=True)
    selected = {scope: layout_args + ["--layout-sha256", setup["layout_sha256"], "--shard", shard]
                for scope, shard in shards.items()}
    prev = await prior.published(work, selected[MAIN], original[MAIN])
    await prior.published(work, selected[PEER], original[PEER])
    return layout, setup["layout_sha256"], shards, paths, original, next_a, selected[MAIN], prev


def enroll(work, layout_pin, shards, paths):
    host = work / "host"
    host.mkdir(mode=0o700)
    consumers, raw_sub_flags, remembered = [], {}, set()
    check_roles = set()
    for scope in shards:
        with race.writer(paths[scope][0], scope) as svc:
            for role, name in names():
                if CASES[role][0] != scope:
                    continue
                optional = role == "optional"
                receipt = svc.read_current(BEFORE, (name,), "ceiling" if optional else "", byte_budget=4096,
                                           optional_limit=int(optional), archive=True)
                need(receipt["status"] == "RESOLVED" and receipt["cut"]["scope"] == asdict(scope)
                     and receipt["receipt_sha256"] not in remembered, "fixture did not archive a distinct exact receipt")
                if name == "corrected-001":
                    need({"cap-old", "team-old"} <= {r["arrival_id"] for r in receipt["required"]},
                         "transitive control did not archive both required predecessors")
                if role not in check_roles:
                    expected = {"corrected": "cap-old", "optional": "road-old", "expiry": "lease-old", "west": "cap-old"}
                    need(expected[role] in [r["arrival_id"] for r in receipt["required"]],
                         "role names did not correspond to archived required proof")
                    if optional:
                        need([item["arrival_id"] for item in receipt["optional"]] == ["cap-old"]
                             and all(item["arrival_id"] != "cap-old" for item in receipt["required"]),
                             "same source was not exclusively optional")
                    check_roles.add(role)
                remembered.add(receipt["receipt_sha256"])
                sub, inbox = host / f"{name}.json", host / f"{name}.sqlite"
                config = wire({"schema": "og.memory-required-context.subscription/v1", "consumer": name,
                               "shard": shards[scope], "layout_sha256": layout_pin,
                               "prior_receipt_sha256": receipt["receipt_sha256"]})
                sub.write_bytes(config)
                consumers.append({"subscription": sub.name, "subscription_sha256": sha(config), "inbox": inbox.name})
                raw_sub_flags[name] = ["--subscription", str(sub), "--subscription-sha256", sha(config),
                                       "--inbox", str(inbox)]
    cohort = host / "roster.json"
    raw = wire({"schema": COHORT, "layout_sha256": layout_pin, "consumers": consumers})
    cohort.write_bytes(raw)
    return cohort, sha(raw), raw_sub_flags


def safe(payload):
    raw = wire(payload)
    need(payload.get("authorizes_action") is payload.get("authorizes_reuse") is False
         and b'"quote"' not in raw and b'"packet"' not in raw
         and all(x.encode() not in raw for x in (SOURCE_25, SOURCE_15, SOURCE_90)),
         "cohort operation exposed evidence or authority")


async def batch(work, layout, cohort, pin, tick, code=0):
    args = ["-m", PROBE, "observe", "--layout", str(layout), "--cohort", str(cohort),
            "--cohort-sha256", pin, "--effective-tick", str(tick)]
    async with prior.child(work, args) as proc:
        out, err = await asyncio.wait_for(proc.communicate(), 120)
        need(proc.returncode == code and out, f"cohort exit {proc.returncode}: {out[:200]!r} {err[:300]!r}")
    actual, instrumentation = json.loads(out), json.loads(err)
    safe(actual)
    need(actual["schema"] == "og.memory-context-cohort.result/v1", "wrong cohort protocol")
    return actual, instrumentation


async def run(work):
    need(sys.platform == "darwin" and Path("/usr/bin/sandbox-exec").is_file(), "macOS kernel sandbox required")
    (work / "home").mkdir()
    layout, layout_pin, shards, paths, original, a1, a_selected, a_pub = await prepare(work)
    cohort, cohort_pin, flags = enroll(work, layout_pin, shards, paths)
    samples = [f"{role}-001" for role in DECISION_COUNTS]
    classified = {name: role for role, name in names()}
    counts_by_shard = Counter(shards[CASES[role][0]] for role, _ in names())
    notice_by_name, evidence = {}, {}
    ack_name = samples[0]

    async def individual(name, action, *extra, shadow=False, status=None):
        selected = list(flags[name])
        if shadow:
            selected[-1] = str(Path(selected[-1]).with_name(f"shadow-{name}.sqlite"))
        reply = await prior.cli(work, ["-m", CONTEXT, action, *selected, *extra], write=action != "inbox")
        safe(reply)
        if status is not None:
            need(reply["status"] == status, f"reference/agent {name} returned {reply['status']} expected {status}")
        return reply

    async def compare_refs(rows, tick):
        for name in samples:
            observed = rows[name]
            ref = await individual(name, "observe", "--layout", str(layout), "--effective-tick", str(tick),
                                   shadow=True, status=observed["status"])
            need(ref.get("event") == observed.get("event"), f"exact single-worker reference disagreed for {name}")

    async def stage(label, tick, plan, a_frontier, *, lag=False, compare=False):
        result, measured = await batch(work, layout, cohort, cohort_pin, tick, code=2 if lag else 0)
        need(result["status"] == ("COHORT_PARTIAL" if lag else "COHORT_OBSERVED"), f"wrong batch status for {label}")
        rows = result["consumers"]
        need([item["consumer"] for item in rows] == list(flags), f"{label} lost, duplicated or reordered enrollment")
        groups = {item["shard"]: item for item in result["groups"]}
        need(set(groups) == set(counts_by_shard) and len(result["groups"]) == 2, "wrong cohort scope set")
        for scope, shard in shards.items():
            group = groups[shard]
            unavailable = scope == MAIN and lag
            expected_cut = None if unavailable else a_frontier if scope == MAIN else original[PEER]
            need(group["subscriptions"] == counts_by_shard[shard]
                 and group["prefix_scans"] == int(not unavailable)
                 and group["observed_frontier"] == expected_cut
                 and group["status"] == ("GROUP_UNAVAILABLE" if unavailable else "GROUP_OBSERVED"),
                 f"{label}/{shard} produced the wrong shared source observation")
        n_prefixes = 1 if lag else 2
        need(result["prefix_scans"] == measured["prefix_calls"] == n_prefixes
             and measured["source_snapshot_begins"] == measured["source_connection_opens"] == 2,
             f"{label} did not share a real SQLite snapshot and prefix per book")
        for row in rows:
            name = row["consumer"]
            role = classified[name]
            scope, invalidation_reason = CASES[role]
            status = plan.get(name, plan.get(role, UNCHANGED))
            event = row.get("event")
            need(row["shard"] == shards[scope] and row["status"] == status, f"{label}/{name} incorrectly targeted")
            if status == QUEUED:
                need(event["reason"] == invalidation_reason and event["invalidated_frontier"] == a_frontier
                     and event["observed_effective_tick"] == tick and event["delivery_state"] == "PENDING"
                     and name not in notice_by_name, f"{label}/{name} got a duplicate or misbound event")
                notice_by_name[name] = event
            elif status in (PENDING, ACKED):
                saved = notice_by_name[name]
                need(event == {**saved, "delivery_state": "ACKNOWLEDGED" if status == ACKED else "PENDING"},
                     f"{label}/{name} lost exact durable event or changed its frontier")
            else:
                need(event is None, f"{label}/{name} received unearned notice")
        rows_by_name = {row["consumer"]: row for row in rows}
        if compare:
            await compare_refs(rows_by_name, tick)
        evidence[label] = {"effective_tick": tick, "statuses": dict(sorted(Counter(r["status"] for r in rows).items())),
                           "east_committed_seq": None if lag else a_frontier["committed_seq"],
                           "west_committed_seq": original[PEER]["committed_seq"], **measured}
        return rows_by_name

    west_db, west_pub = paths[PEER]
    west_before = (sha(west_db.read_bytes()), sha(west_pub.read_bytes()))
    await stage("initial", BEFORE, {}, original[MAIN])
    need(correct(paths[MAIN][0]) == a1, "actual quiet correction did not reach expected frontier")
    await stage("unpublished_east", BEFORE, {role: UNAVAILABLE for role in ("corrected", "optional", "expiry")},
                a1, lag=True)
    await prior.published(work, a_selected, a1, a_pub)
    a_db, a_pub_path = paths[MAIN]
    east_after_publish = (sha(a_db.read_bytes()), sha(a_pub_path.read_bytes()))

    first = await stage("published_correction", BEFORE, {"corrected": QUEUED}, a1, compare=True)
    expected = first[ack_name]["event"]
    arrived = await individual(ack_name, "inbox", status="INBOX")
    need(arrived["events"] == [expected], "fresh recipient did not see one exact queued cohort event")
    actual = await individual(ack_name, "ack", "--event-id", expected["event_id"], status=ACKED)
    reference = await individual(ack_name, "ack", "--event-id", expected["event_id"], shadow=True, status=ACKED)
    need(actual["event"] == reference["event"] == {**expected, "delivery_state": "ACKNOWLEDGED"},
         "cohort recipient acknowledgement differed from the independent observer")
    decisions = {"corrected": PENDING, ack_name: ACKED}
    await stage("same_frontier_retry", BEFORE, decisions, a1)
    await stage("clock_only_expiry", AFTER, {**decisions, "expiry": QUEUED}, a1, compare=True)
    await stage("same_clock_retry", AFTER, {**decisions, "expiry": PENDING}, a1)
    expiry = await individual(samples[2], "inbox", status="INBOX")
    need(expiry["events"] == [notice_by_name[samples[2]]], "expiry retry duplicated or lost durable notice")
    need((sha(a_db.read_bytes()), sha(a_pub_path.read_bytes())) == east_after_publish
         and (sha(west_db.read_bytes()), sha(west_pub.read_bytes())) == west_before,
         "cohort observation, acknowledgement, or clock-only expiry wrote producer or publication bytes")
    total_expected = DECISION_COUNTS["corrected"] + DECISION_COUNTS["expiry"]
    need(len(notice_by_name) == len({notice["event_id"] for notice in notice_by_name.values()}) == total_expected,
         "delivery IDs not unique across exact targeted consumers")

    return {"schema": "og.memory-context-cohort.journey/v1", "synthetic_only": True,
            "consumer_receipts": len(flags), "distinct_prior_receipts": True, "roles": DECISION_COUNTS,
            "expected_distinct_notices": total_expected,
            "single_observer_exact_checks": len(samples) * 2,
            "verified_lifecycle": ["queued", "pending", "acknowledged", "same_frontier_deduplicated"],
            "source_bytes_unchanged_during_clock_only_expiry": True,
            "stages": evidence, "authorizes_action": False, "authorizes_reuse": False}


def main():
    argparse.ArgumentParser(description=__doc__, allow_abbrev=False).parse_args()
    with tempfile.TemporaryDirectory(prefix="og-memory-cohort-use-") as temp:
        value = asyncio.run(run(Path(temp).resolve()))
    print(json.dumps(value, sort_keys=True, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
