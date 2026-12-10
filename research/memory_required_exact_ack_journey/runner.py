"""Non-author exact event ACK lifecycle over unchanged stock local commands."""
import argparse
import asyncio
from collections import Counter
from dataclasses import asdict
from hashlib import sha256
import json
from pathlib import Path
import sys
import tempfile

from ..memory_native_tool.server import ENROLLMENT_SCHEMA
from ..memory_required_context_journey import runner as prior
from . import fixture as f

race, op = prior.race, prior.operator
wire, sha, need = race.CANONICAL, race.SHA, race.need
COHORT = "research.memory_context_cohort.cli"
INBOX = "research.memory_required_context.cli"
COHORT_SCHEMA = "og.memory-context-cohort.result/v1"
INBOX_SCHEMA = "og.memory-required-context.result/v1"
SCHEMA = "og.memory-required-exact-ack.journey/v1"
PLAN = "e1a9585514da33a3e05136d05c1eed3629246058317297b638d4c4300bb081b4"
A, B = f.PRIMARY, f.SIBLING
PENDING, ACKNOWLEDGED = "PENDING", "ACKNOWLEDGED"
UNCHANGED, QUEUED, STILL_PENDING = "REQUIRED_UNCHANGED", "INVALIDATION_QUEUED", "INVALIDATION_PENDING"
ACK = "INVALIDATION_ACKNOWLEDGED"


def metadata(path):
    stat = path.stat()
    return stat.st_dev, stat.st_ino, stat.st_mtime_ns, sha(path.read_bytes())


async def setup(work, scenario):
    (work / "home").mkdir()
    plan_path = work / "forecast.sqlite"
    f.seed(plan_path, scenario)
    advanced = [f.revision(plan_path, scenario, step) for step in (1, 2)]
    root = work / "live"
    root.mkdir(mode=0o700)
    folder = root / scenario.book
    folder.mkdir(mode=0o700)
    db, pub = folder / "writer.sqlite", folder / "publication.json"
    initial = f.seed(db, scenario)
    config = {"schema": ENROLLMENT_SCHEMA, "scope": asdict(scenario.scope), "producer": race.PRODUCER,
              "effective_tick": scenario.tick, "roots": [f.ROOTS[A]], "query": "", "byte_budget": 4096,
              "optional_limit": 0, "publications": [initial, *advanced]}
    raw = wire(config)
    (folder / "enrollment.json").write_bytes(raw)
    layout = root / "layout.json"
    args = ["--layout", str(layout)]
    found = await op.ok(work, "prepare", args + ["--book", f"{scenario.book}:{scenario.book}:{sha(raw)}"],
                        "PREPARED", write=True)
    lookup = [*args, "--layout-sha256", found["layout_sha256"], "--shard", scenario.book]
    pinned = await prior.published(work, lookup, initial)
    return db, pub, initial, advanced, args, lookup, found["layout_sha256"], pinned


def enrollment(work, db, scenario, pin, expected_cut):
    folder = work / "inboxes"
    folder.mkdir(mode=0o700)
    roster, found, subargs, paths = [], {}, {}, {}
    for name in scenario.order:
        with race.writer(db, scenario.scope) as svc:
            packet = svc.read_current(scenario.tick, (f.ROOTS[name],), "", byte_budget=4096,
                                      optional_limit=0, archive=True)
        need(packet["status"] == "RESOLVED" and packet["cut"] == {
             "scope": asdict(scenario.scope), **expected_cut, "effective_tick": scenario.tick},
             "archive scope, exact cut, or current observation differed")
        required = {span["arrival_id"]: span["quote"] for span in packet["required"]}
        source = ("index-v0", scenario.values[0]) if name == A else ("spine-v0", scenario.values[3])
        other = "spine-v0" if name == A else "index-v0"
        need(not packet["optional"] and required.get(source[0]) == source[1] and other not in required,
             "source closure not independent between the two consumers")
        conf = {"schema": "og.memory-required-context.subscription/v1", "consumer": name, "shard": scenario.book,
                "layout_sha256": pin, "prior_receipt_sha256": packet["receipt_sha256"]}
        raw = wire(conf)
        sub, bank = folder / f"{name}.json", folder / f"{name}.sqlite"
        sub.write_bytes(raw)
        roster.append({"subscription": sub.name, "subscription_sha256": sha(raw), "inbox": bank.name})
        found[name], paths[name] = conf, bank
        subargs[name] = ["--subscription", str(sub), "--subscription-sha256", sha(raw), "--inbox", str(bank)]
    need(found[A]["prior_receipt_sha256"] != found[B]["prior_receipt_sha256"], "archive receipts were not distinct")
    cohort = folder / "roster.json"
    raw = wire({"schema": "og.memory-context-cohort.enrollment/v1", "layout_sha256": pin, "consumers": roster})
    cohort.write_bytes(raw)
    return ["--cohort", str(cohort), "--cohort-sha256", sha(raw)], subargs, paths, found


def event(config, current, tick):
    ident = {"schema": f.EVENT, "scope_layout_sha256": config["layout_sha256"],
             "prior_receipt_sha256": config["prior_receipt_sha256"], "consumer": config["consumer"],
             "shard": config["shard"], "frontier": current}
    # Compute independently from the protocol, not from a stack event return.
    raw = json.dumps(ident, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()
    return {"schema": f.EVENT, "event_id": sha256(raw).hexdigest(), "reason": f.REASON,
            "invalidated_frontier": current, "observed_effective_tick": tick, "delivery_state": PENDING}


async def trial(work, scenario):
    work.mkdir(mode=0o700)
    db, pub, initial, advanced, layout_args, lookup, pin, pinned = await setup(work, scenario)
    chosen, flags, paths, conf = enrollment(work, db, scenario, pin, initial)
    cmd = ["observe", *layout_args, *chosen, "--effective-tick", str(scenario.tick)]
    observed = Counter()

    async def stock(module, operation, args, *, write=False, rc=0):
        async with prior.child(work, ["-m", module, operation, *args], write=write) as proc:
            out, err = await asyncio.wait_for(proc.communicate(), 15)
            need(proc.returncode == rc and out and not err, "stock lifecycle command failed")
        observed["cohort" if module == COHORT else operation] += 1
        reply = json.loads(out)
        raw = wire(reply)
        need(reply["authorizes_action"] is reply["authorizes_reuse"] is False
             and b'"quote"' not in raw and b'"packet"' not in raw
             and all(s.encode() not in raw for s in scenario.values), "action authority or source evidence escaped")
        return reply

    ea0, ea1, eb1 = (event(conf[name], cut, scenario.tick) for name, cut in ((A, advanced[0]), (A, advanced[1]),
                                                                            (B, advanced[1])))
    names = {e["event_id"]: key for e, key in ((ea0, f.OLD), (ea1, f.NEW), (eb1, f.PEER))}
    need(len(names) == 3, "independent exact event identity collision")
    receipts = {}

    async def records(label, expected):
        view = {}
        for who in (A, B):
            listed = await stock(INBOX, "inbox", flags[who])
            need(listed["schema"] == INBOX_SCHEMA and listed["status"] == "INBOX"
                 and listed["events"] == expected.get(who, []), f"unanticipated exact event or ACK for {label}/{who}")
            view["primary" if who == A else "sibling"] = [
                {"event_alias": names[e["event_id"]], "delivery_state": e["delivery_state"],
                 "observed_effective_tick": e["observed_effective_tick"],
                 "committed_seq": e["invalidated_frontier"]["committed_seq"], "reason": e["reason"]}
                for e in listed["events"]]
        receipts[label] = view

    async def observe(current, states, expected):
        result = await stock(COHORT, "observe", cmd[1:], write=True)
        need(result["schema"] == COHORT_SCHEMA and result["status"] == "COHORT_OBSERVED"
             and result["prefix_scans"] == 1 and [r["consumer"] for r in result["consumers"]] == list(scenario.order),
             "unexpected scoped cohort status/roster")
        for row in result["consumers"]:
            name = row["consumer"]
            need(row["shard"] == scenario.book and row["observed_frontier"] == current
                 and row["status"] == states[name] and row["event"] == expected.get(name),
                 "cohort latest-cut row differs from independent oracle")

    await observe(initial, {A: UNCHANGED, B: UNCHANGED}, {})
    await records("initial", {})
    need(f.revision(db, scenario, 1) == advanced[0], "first scheduled publication differed from plan")
    pinned = await prior.published(work, lookup, advanced[0], pinned)
    await observe(advanced[0], {A: QUEUED, B: UNCHANGED}, {A: ea0})
    await records("first_cut", {A: [ea0]})

    need(f.revision(db, scenario, 2) == advanced[1], "later scheduled publication differed from plan")
    await prior.published(work, lookup, advanced[1], pinned)
    source_storage = {p: metadata(p) for p in (db, pub)}
    await observe(advanced[1], {A: QUEUED, B: QUEUED}, {A: ea1, B: eb1})
    pending = {A: [ea0, ea1], B: [eb1]}
    await records("both_cuts_pending", pending)
    pending_storage = {who: metadata(p) for who, p in paths.items()}

    async def ack(ident, rc=0):
        return await stock(INBOX, "ack", [*flags[A], "--event-id", ident], write=True, rc=rc)

    absent = sha256(("fictional-not-enrolled:" + scenario.tag).encode()).hexdigest()
    need(absent not in names, "wrong-format negative collides with a real ID")
    for alias, ident in (("unknown_id_refused", absent), ("real_sibling_id_refused", eb1["event_id"])):
        refused = await ack(ident, rc=2)
        need(refused == {"schema": INBOX_SCHEMA, "status": "REFUSED",
                         "authorizes_action": False, "authorizes_reuse": False}, "unknown ACK leaked evidence")
        await records(alias, pending)
        need({who: metadata(p) for who, p in paths.items()} == pending_storage,
             "unknown or sibling ACK modified persistent inbox")

    exact = await ack(ea1["event_id"])
    acked = {**ea1, "delivery_state": ACKNOWLEDGED}
    need(exact == {"status": ACK, "schema": INBOX_SCHEMA, "event": acked,
                   "authorizes_action": False, "authorizes_reuse": False}, "one exact own ACK did not match")
    saved = {A: [ea0, acked], B: [eb1]}
    await records("after_primary_newest_ack", saved)
    after_storage = {who: metadata(p) for who, p in paths.items()}
    need(after_storage[B] == pending_storage[B] and after_storage[A][:2] == pending_storage[A][:2]
         and after_storage[A][3] != pending_storage[A][3], "valid ACK persisted outside designated own file")

    repeat = await ack(ea1["event_id"])
    need(repeat == exact, "repeated ACK no longer refers to exact same row")
    await records("after_ack_repeat", saved)
    need({who: metadata(p) for who, p in paths.items()} == after_storage,
         "same exact ACK retry wrote persistent bytes")
    await observe(advanced[1], {A: ACK, B: STILL_PENDING}, {A: acked, B: eb1})
    await records("after_current_cut_observe", saved)
    need({p: metadata(p) for p in source_storage} == source_storage,
         "local ACK or observation changed writer/publication input bytes")

    return {"fixture": scenario.tag, "scope_isolated": True, "stock_operation_counts": dict(observed),
            "exact_id_checks": len(names), "before_and_after_rows": receipts,
            "valid_ack_changed_only_newest_primary": True, "repeat_left_files_unchanged": True,
            "unknown_and_foreign_targets_left_files_unchanged": True,
            "current_cut_ack_not_a_backlog_summary": True}, frozenset(names)


async def run(work):
    need(sys.platform == "darwin" and Path("/usr/bin/sandbox-exec").is_file(), "macOS sandbox required")
    need(sha(wire(f.plan())) == PLAN, "independent fixture and expectation plan changed")
    receipts, unique, operations = [], set(), Counter()
    for scenario in f.cases():
        summary, ids = await trial(work / scenario.tag, scenario)
        need(not unique & ids, "separate fixture event identity collision")
        unique |= ids
        operations.update(summary["stock_operation_counts"])
        receipts.append(summary)
    return {"schema": SCHEMA, "fixture_plan_sha256": PLAN, "synthetic_only": True, "authorizes_action": False,
            "authorizes_reuse": False, "sends": 0, "fixtures": receipts, "separately_verified_exact_event_ids": len(unique),
            "stock_operation_totals": dict(operations), "publisher_retries": 0}


def main():
    argparse.ArgumentParser(description=__doc__).parse_args()
    with tempfile.TemporaryDirectory(prefix="og-exact-ack-nonauthor-") as temp:
        result = asyncio.run(run(Path(temp).resolve()))
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
