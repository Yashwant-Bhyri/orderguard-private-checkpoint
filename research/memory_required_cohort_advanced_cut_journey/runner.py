"""Retry an interrupted stock cohort after a separate producer cut advances."""
import argparse
import asyncio
from dataclasses import asdict
from hashlib import sha256
import json
from pathlib import Path
import signal
import sys
import tempfile

from ..memory_native_tool.server import ENROLLMENT_SCHEMA
from ..memory_required_cohort_restart_journey import witness
from ..memory_required_context_journey import runner as prior
from . import fixture as f

race, op = prior.race, prior.operator
wire, sha, need = race.CANONICAL, race.SHA, race.need
COHORT = "research.memory_context_cohort.cli"
INBOX = "research.memory_required_context.cli"
AUDIT = "research.memory_required_cohort_advanced_cut_journey.audit"
WITNESS = "research.memory_required_cohort_restart_journey.witness"
EVENT = "og.memory-required-context.event/v1"
RESULT = "og.memory-required-cohort-advanced-cut.journey/v1"
PLAN = "4bb73326c478fad733de2b108f456b737ae898d8dcb589c1b09ff691c47ace83"


def storage(path):
    status = path.stat()
    return (status.st_dev, status.st_ino, status.st_mtime_ns, sha(path.read_bytes()))


def unchanged(saved):
    return all(storage(path) == metadata for path, metadata in saved.items())


def inert(result):
    raw = wire(result)
    need(result.get("authorizes_action") is result.get("authorizes_reuse") is False
         and b'"quote"' not in raw and b'"packet"' not in raw and all(s.encode() not in raw for s in f.VALUES),
         "cohort worker exposed source bytes or authority")


async def stock(work, module, args, *, write=False, partial=False, audit=False):
    async with prior.child(work, ["-m", module, *args], write=write) as proc:
        out, err = await asyncio.wait_for(proc.communicate(), 15)
        need(proc.returncode == (2 if partial else 0) and out and bool(err) is audit,
             "unexpected result of actual stock command")
    body = json.loads(out)
    inert(body)
    return body, json.loads(err) if audit else None


async def setup(work):
    (work / "home").mkdir()
    author_path = work / "forecast.sqlite"
    f.seed(author_path, f.A)
    future = [f.advance(author_path, index) for index in range(2)]
    root = work / "writers"
    root.mkdir(mode=0o700)
    paths, initial, options = {}, {}, []
    for scope, shard in f.BOOKS.items():
        folder = root / shard
        folder.mkdir()
        db, pub = folder / "writer.sqlite", folder / "publication.json"
        initial[scope] = f.seed(db, scope)
        exact = [initial[scope], *future] if scope == f.A else [initial[scope]]
        cfg = wire({"schema": ENROLLMENT_SCHEMA, "scope": asdict(scope), "producer": race.PRODUCER,
                    "effective_tick": f.INITIAL_TICK, "roots": ["admit-worktable"], "query": "",
                    "byte_budget": 4096, "optional_limit": 0, "publications": exact})
        (folder / "enrollment.json").write_bytes(cfg)
        paths[scope] = db, pub
        options += ["--book", f"{shard}:{shard}:{sha(cfg)}"]
    layout = root / "layout.json"
    opts = ["--layout", str(layout)]
    prep = await op.ok(work, "prepare", opts + options, "PREPARED", write=True)
    pin = prep["layout_sha256"]
    selected = {s: [*opts, "--layout-sha256", pin, "--shard", shard] for s, shard in f.BOOKS.items()}
    published = {s: await prior.published(work, selected[s], cut) for s, cut in initial.items()}
    return paths, initial, future, layout, pin, selected[f.A], published[f.A]


def subscribe(work, paths, layout_pin):
    folder = work / "private-inboxes"
    folder.mkdir(mode=0o700)
    seen, rows, pins, files, args = set(), [], {}, {}, {}
    for who, scope, key, role in f.ROLES:
        optional = role == "optional_only"
        with race.writer(paths[scope][0], scope) as svc:
            doc = svc.read_current(f.INITIAL_TICK, (key,), "stencil" if optional else "", byte_budget=4096,
                                   optional_limit=int(optional), archive=True)
        need(doc["status"] == "RESOLVED" and doc["cut"]["scope"] == asdict(scope)
             and doc["receipt_sha256"] not in seen, "fixture did not have a distinct exact archived receipt")
        seen.add(doc["receipt_sha256"])
        req = {x["arrival_id"]: x["quote"] for x in doc["required"]}
        opts = {x["arrival_id"]: x["quote"] for x in doc["optional"]}
        if optional:
            need(opts == {f.OLD_ID: f.VALUES[0]} and f.OLD_ID not in req, "source not exclusively optional")
        else:
            need(not opts and req[f.OLD_ID] == f.VALUES[0 if scope == f.A else 3], "wrong authorized source span")
        if role == "transitive":
            need("worktable-1" in req and f.OLD_ID in req, "missing transitive ancestry")
        target, path = folder / f"{who}.sqlite", folder / f"{who}.json"
        payload = {"schema": "og.memory-required-context.subscription/v1", "consumer": who,
                   "shard": f.BOOKS[scope], "layout_sha256": layout_pin, "prior_receipt_sha256": doc["receipt_sha256"]}
        raw = wire(payload)
        path.write_bytes(raw)
        rows.append({"subscription": path.name, "subscription_sha256": sha(raw), "inbox": target.name})
        pins[who], files[who] = payload, target
        args[who] = ["--subscription", str(path), "--subscription-sha256", sha(raw), "--inbox", str(target)]
    roster = folder / "clerk.json"
    raw = wire({"schema": "og.memory-context-cohort.enrollment/v1", "layout_sha256": layout_pin, "consumers": rows})
    roster.write_bytes(raw)
    return ["--cohort", str(roster), "--cohort-sha256", sha(raw)], pins, files, args


def expect_event(config, frontier):
    subject = {"schema": EVENT, "consumer": config["consumer"], "shard": config["shard"],
               "prior_receipt_sha256": config["prior_receipt_sha256"],
               "scope_layout_sha256": config["layout_sha256"], "frontier": frontier}
    canonical = json.dumps(subject, sort_keys=True, ensure_ascii=False, separators=(",", ":"), allow_nan=False).encode()
    return {"schema": EVENT, "event_id": sha256(canonical).hexdigest(), "reason": f.REASON,
            "invalidated_frontier": frontier, "observed_effective_tick": f.OBSERVED_TICK,
            "delivery_state": "PENDING"}


async def run(work):
    need(sys.platform == "darwin" and Path("/usr/bin/sandbox-exec").is_file(), "macOS sandbox fixture required")
    need(sha(wire(f.plan())) == PLAN, "freeze drifted")
    paths, initial, recent, layout, pin, selected, pub0 = await setup(work)
    cohort_args, configs, files, individual = subscribe(work, paths, pin)
    common = ["observe", "--layout", str(layout), *cohort_args]
    at = lambda tick: [*common, "--effective-tick", str(tick)]
    who = tuple(configs)
    first, second = who[:2]
    old_first, old_unwritten = (expect_event(configs[x], recent[0]) for x in (first, second))
    latest = {name: expect_event(configs[name], recent[1]) for name in (first, second)}
    expected_remote = {first: [old_first, latest[first]], second: [latest[second]]}
    possible = [old_first, old_unwritten, latest[first], latest[second]]
    need(len({row["event_id"] for row in possible}) == len(possible), "gold event identity collision")
    inbox_count = 0

    async def inboxes(oracle):
        nonlocal inbox_count
        for name in who:
            receipt, _ = await stock(work, INBOX, ["inbox", *individual[name]])
            inbox_count += 1
            need(receipt["status"] == "INBOX" and receipt["events"] == oracle.get(name, []),
                 f"stock inbox does not match independent oracle for {name}")

    phases = {}

    async def observe(label, frontier_a, claimed, *, tick=f.OBSERVED_TICK):
        partial = label in ("ahead_lag", "clock_rewind")
        audit = label == "ahead_lag"
        found, trace = await stock(work, AUDIT if audit else COHORT, at(tick), write=True, partial=partial, audit=audit)
        expected_rows = f.EXPECTED[label]
        need(found["status"] == ("COHORT_PARTIAL" if partial else "COHORT_OBSERVED")
             and found["prefix_scans"] == (1 if audit else 2)
             and [x["consumer"] for x in found["consumers"]] == list(who)
             and len(found["groups"]) == 2, "actual batch and scan counts differ from oracle")
        for record, name, desired in zip(found["consumers"], who, expected_rows, strict=True):
            need(record["status"] == desired and record.get("event") == claimed.get(name)
                 and record["shard"] == configs[name]["shard"], "actual row differs from exact oracle")
        for group, frontier, size in zip(found["groups"], (frontier_a, initial[f.B]), (3, 1), strict=True):
            wanted = ("GROUP_PARTIAL" if label == "clock_rewind" else
                      "GROUP_UNAVAILABLE" if frontier is None else "GROUP_OBSERVED")
            need(group["observed_frontier"] == frontier and group["status"] == wanted
                 and group["prefix_scans"] == int(frontier is not None) and group["subscriptions"] == size,
                 "wrong current group, commit frontier, or lag")
        phases[label] = {"statuses": expected_rows, "effective_tick": tick, "prefix_scans": found["prefix_scans"]}
        return trace

    await observe("initial", initial[f.A], {})
    await inboxes({})
    initial_inboxes = {p: storage(p) for p in files.values()}

    need(f.advance(paths[f.A][0], 0) == recent[0], "first actual revision differs from preregistered cut")
    pub1 = await prior.published(work, selected, recent[0], pub0)
    all_sources = [path for pair in paths.values() for path in pair]
    at_n1 = {path: storage(path) for path in all_sources}
    async with prior.child(work, ["-m", WITNESS, "--first", first, "--", *at(f.OBSERVED_TICK)]) as child:
        line = await asyncio.wait_for(child.stderr.readline(), 12)
        need(line == witness.MARKER and child.returncode is None, "did not reach actual first completed write")
        await inboxes({first: [old_first]})
        surviving = storage(files[first])
        need(surviving[:2] == initial_inboxes[files[first]][:2]
             and surviving[3] != initial_inboxes[files[first]][3]
             and unchanged({p: v for p, v in initial_inboxes.items() if p != files[first]}),
             "another inbox changed before the first returned")
        child.kill()
        out, err = await asyncio.wait_for(child.communicate(), 5)
        need(child.returncode == -signal.SIGKILL and not out and not err, "unclean kill or false cohort reply")
    await inboxes({first: [old_first]})
    need(storage(files[first]) == surviving and unchanged(at_n1),
         "kill/reap changed the observed first row or a published source")

    need(f.advance(paths[f.A][0], 1) == recent[1] and storage(paths[f.A][1]) == at_n1[paths[f.A][1]],
         "later producer cut did not advance independently of the old pointer")
    pre_lag = {path: storage(path) for path in [*files.values(), *all_sources]}
    trace = await observe("ahead_lag", None, {})
    await inboxes({first: [old_first]})
    need(unchanged(pre_lag), "lagging observation or read caused persistent fixture changes")
    peer_only = trace.get(who[-1], {})
    need(set(trace) == {who[-1]} and peer_only.get("record_calls") == 1 and set(peer_only)
         <= {"record_calls", "begin", "commit", "update"} and not peer_only.get("insert"),
         "unavailable book ran inbox writes or other book emitted a notice")

    await prior.published(work, selected, recent[1], pub1)
    at_n2 = {path: storage(path) for path in all_sources}
    await observe("newest_restart", recent[1], latest)
    await inboxes(expected_remote)
    await observe("newest_repeat", recent[1], latest)
    await inboxes(expected_remote)
    pre_rewind = {path: storage(path) for path in files.values()}
    await observe("clock_rewind", recent[1], {}, tick=f.OBSERVED_TICK - 1)
    await inboxes(expected_remote)
    need(unchanged(pre_rewind) and unchanged(at_n2), "observer modified sources or the rewind changed an inbox")

    return {"schema": RESULT, "synthetic_only": True, "authorizes_action": False, "authorizes_reuse": False,
            "fixture_plan_sha256": PLAN, "scoped_roles": ["direct", "transitive", "optional_only", "foreign_book"],
            "stock_cohort_invocations": len(phases) + 1, "fresh_stock_inbox_reads": inbox_count,
            "actual_sigkill_reaped_without_success": True, "prior_inbox_exact_after_kill": True,
            "lag_no_persistent_changes": True, "lag_record_calls_on_unavailable_scope": 0,
            "lag_healthy_peer_statement_counts": peer_only,
            "after_newest_pending_events_per_role": [2, 1, 0, 0], "unwritten_prior_notice_not_synthesized": True,
            "exact_distinct_event_ids": 3, "ack_calls": 0, "latest_retry_exact": True,
            "clock_rewind_no_persistent_writes": True, "source_files_unchanged_during_observation": True,
            "observations": phases}


def main():
    argparse.ArgumentParser(description=__doc__).parse_args()
    with tempfile.TemporaryDirectory(prefix="og-cohort-advanced-jny-") as temp:
        result = asyncio.run(run(Path(temp).resolve()))
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
