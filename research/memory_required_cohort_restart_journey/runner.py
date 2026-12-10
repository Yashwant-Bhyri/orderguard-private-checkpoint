"""Independently verify real per-inbox resume after cohort CLI process loss."""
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
from ..memory_required_context_journey import runner as prior
from . import fixture as f
from . import witness

race, op = prior.race, prior.operator
wire, sha, need = race.CANONICAL, race.SHA, race.need
COHORT = "research.memory_context_cohort.cli"
INBOX = "research.memory_required_context.cli"
WITNESS = "research.memory_required_cohort_restart_journey.witness"
SCHEMA = "og.memory-required-cohort-restart.journey/v1"
EVENT = "og.memory-required-context.event/v1"
STAGE_PLAN = "6e47e2a8b46b3b00d71fd3d21bbdd8a8eb1c7bc201efa39d84cd77858e272743"


def intact(path):
    info = path.stat()
    return info.st_dev, info.st_ino, info.st_mtime_ns, sha(path.read_bytes())


def report_safe(result):
    raw = wire(result)
    need(result.get("authorizes_action") is result.get("authorizes_reuse") is False
         and b'"quote"' not in raw and b'"packet"' not in raw
         and all(x.encode() not in raw for x in (f.OLD, f.NEW, f.OTHER)), "read returned evidence or authority")


async def stock(work, module, *args, write=False):
    async with prior.child(work, ["-m", module, *args], write=write) as proc:
        out, err = await asyncio.wait_for(proc.communicate(), 15)
        need(proc.returncode == 0 and out and not err, f"stock {args[0]} failed")
    result = json.loads(out)
    report_safe(result)
    return result


async def setup(work):
    (work / "home").mkdir()
    predicted = work / "forecast.sqlite"
    f.seed(predicted, f.A)
    future = f.correct(predicted)
    live = work / "writers"
    live.mkdir(mode=0o700)
    paths, original, flags = {}, {}, []
    for scope, shard in f.BOOKS.items():
        dest = live / shard
        dest.mkdir()
        db = dest / "writer.sqlite"
        pub = dest / "publication.json"
        paths[scope] = db, pub
        original[scope] = f.seed(db, scope)
        allowed = [original[scope], future] if scope == f.A else [original[scope]]
        config = wire({"schema": ENROLLMENT_SCHEMA, "scope": asdict(scope), "producer": race.PRODUCER,
                       "effective_tick": f.TICK, "roots": ["rack-release"], "query": "",
                       "byte_budget": 4096, "optional_limit": 0, "publications": allowed})
        (dest / "enrollment.json").write_bytes(config)
        flags += ["--book", f"{shard}:{shard}:{sha(config)}"]
    layout = live / "layout.json"
    selected = ["--layout", str(layout)]
    prep = await op.ok(work, "prepare", selected + flags, "PREPARED", write=True)
    pin = prep["layout_sha256"]
    per_scope = {scope: [*selected, "--layout-sha256", pin, "--shard", shard]
                 for scope, shard in f.BOOKS.items()}
    published = {s: await prior.published(work, per_scope[s], value) for s, value in original.items()}
    return paths, future, layout, pin, per_scope[f.A], published[f.A]


def enroll(work, paths, layout_pin):
    root = work / "inboxes"
    root.mkdir(mode=0o700)
    declarations, subscriptions, flags, dbs = [], {}, {}, {}
    receipts = set()
    for name, scope, key, optional, affected in f.ROLES:
        with race.writer(paths[scope][0], scope) as svc:
            receipt = svc.read_current(f.TICK, (key,), "prism" if optional else "", byte_budget=4096,
                                       optional_limit=int(optional), archive=True)
        need(receipt["status"] == "RESOLVED" and receipt["cut"]["scope"] == asdict(scope)
             and receipt["receipt_sha256"] not in receipts, "expected independent enrolled archive receipt")
        receipts.add(receipt["receipt_sha256"])
        required = {row["arrival_id"]: row["quote"] for row in receipt["required"]}
        advice = {row["arrival_id"]: row["quote"] for row in receipt["optional"]}
        if optional:
            need(advice == {f.OLD_EVENT: f.OLD} and f.OLD_EVENT not in required, "expected optional-only source")
        else:
            need(not advice and required[f.OLD_EVENT] == (f.OLD if affected else f.OTHER),
                 "expected exact pinned source in the correct book")
        if key == "rack-transfer":
            need("rack-release-1" in required and f.OLD_EVENT in required, "transitive control not independently present")
        sub, db = root / f"{name}.json", root / f"{name}.sqlite"
        declaration = {"schema": "og.memory-required-context.subscription/v1", "consumer": name,
                       "shard": f.BOOKS[scope], "layout_sha256": layout_pin,
                       "prior_receipt_sha256": receipt["receipt_sha256"]}
        raw = wire(declaration)
        sub.write_bytes(raw)
        declarations.append({"subscription": sub.name, "subscription_sha256": sha(raw), "inbox": db.name})
        subscriptions[name], dbs[name] = declaration, db
        flags[name] = ["--subscription", str(sub), "--subscription-sha256", sha(raw), "--inbox", str(db)]
    roster = root / "roster.json"
    raw = wire({"schema": "og.memory-context-cohort.enrollment/v1", "layout_sha256": layout_pin,
                "consumers": declarations})
    roster.write_bytes(raw)
    return ["--cohort", str(roster), "--cohort-sha256", sha(raw)], subscriptions, flags, dbs


def expected_event(decl, frontier):
    # Independent canonical ID derivation. No production observation or event
    # helper provides the identifier or expected delivery classification.
    subject = {"schema": EVENT, "consumer": decl["consumer"], "shard": decl["shard"],
               "prior_receipt_sha256": decl["prior_receipt_sha256"],
               "scope_layout_sha256": decl["layout_sha256"], "frontier": frontier}
    raw = json.dumps(subject, sort_keys=True, ensure_ascii=False, separators=(",", ":"),
                     allow_nan=False).encode()
    return {"schema": EVENT, "event_id": sha256(raw).hexdigest(), "reason": f.CURRENT_REASON,
            "invalidated_frontier": frontier, "observed_effective_tick": f.TICK, "delivery_state": "PENDING"}


async def run(work):
    need(sys.platform == "darwin" and Path("/usr/bin/sandbox-exec").is_file(), "macOS sandbox required")
    need(sha(wire(f.plan())) == STAGE_PLAN, "independently frozen roles or expectations changed")
    paths, future, layout, pin, select, publication = await setup(work)
    enrollment, declarations, flags, dbs = enroll(work, paths, pin)
    argv = ["observe", "--layout", str(layout), *enrollment, "--effective-tick", str(f.TICK)]
    names = list(declarations)
    first, second = names[:2]
    events = {name: expected_event(declarations[name], future) for name in names[:2]}
    need(events[first]["event_id"] != events[second]["event_id"], "independent event pins collided")

    inbox_reads = 0

    async def list_one(name):
        nonlocal inbox_reads
        reply = await stock(work, INBOX, "inbox", *flags[name])
        inbox_reads += 1
        need(reply["schema"] == "og.memory-required-context.result/v1" and reply["status"] == "INBOX",
             "fresh stock inbox returned the wrong status")
        return reply["events"]

    async def listed(want):
        for name in names:
            got = await list_one(name)
            need(got == ([want[name]] if name in want else []), f"fresh inbox differs for enrolled role {name}")

    stages = {}

    async def batch(label, want):
        result = await stock(work, COHORT, *argv, write=True)
        need(result["schema"] == "og.memory-context-cohort.result/v1" and result["status"] == "COHORT_OBSERVED"
             and result["prefix_scans"] == 2 and [row["consumer"] for row in result["consumers"]] == names,
             "wrong cohort completion, book scope, or ordering")
        goal = f.SHADOW[label]
        for row, name, state in zip(result["consumers"], names, goal, strict=True):
            need(row["shard"] == declarations[name]["shard"] and row["status"] == state and row["event"] == want.get(name),
                 f"{label}: changed expected event or state for {name}")
        stages[label] = list(goal)

    await batch("baseline", {})
    await listed({})
    before_inboxes = {name: intact(p) for name, p in dbs.items()}

    need(f.correct(paths[f.A][0]) == future, "actual correction missed fixture-pinned frontier")
    await prior.published(work, select, future, publication)
    sources = {p: intact(p) for pair in paths.values() for p in pair}

    async with prior.child(work, ["-m", WITNESS, "--first", first, "--", *argv]) as proc:
        marker = await asyncio.wait_for(proc.stderr.readline(), 12)
        need(marker == witness.MARKER and proc.returncode is None, "did not witness live child before next inbox")
        await listed({first: events[first]})
        first_barrier = intact(dbs[first])
        need(first_barrier[:2] == before_inboxes[first][:2] and first_barrier[3] != before_inboxes[first][3]
             and all(intact(dbs[name]) == before_inboxes[name] for name in names[1:]),
             "unexpected change before stock cohort frame resumed")
        proc.kill()
        stdout, stderr = await asyncio.wait_for(proc.communicate(), 5)
        need(proc.returncode == -signal.SIGKILL and not stdout and not stderr,
             "killed child was not reaped cleanly or produced success output")
    await listed({first: events[first]})
    need(intact(dbs[first]) == first_barrier, "process kill changed the independently witnessed inbox")
    await batch("fresh_replay", events)
    await listed(events)
    await batch("repeat", events)
    await listed(events)

    explicit = {**events[first], "delivery_state": "ACKNOWLEDGED"}
    ack = await stock(work, INBOX, "ack", *flags[first], "--event-id", events[first]["event_id"], write=True)
    need(ack["status"] == "INVALIDATION_ACKNOWLEDGED" and ack["event"] == explicit,
         "exact supported ACK control did not acknowledge the selected event only")
    after_ack = events | {first: explicit}
    await batch("after_explicit_ack", after_ack)
    await listed(after_ack)
    need(all(intact(p) == snapshot for p, snapshot in sources.items()),
         "observer, replay, or local ACK touched publication or source")
    # No process IDs, file identities, layout hashes or event IDs are published;
    # the two exact event hashes were compared in memory at every phase.
    return {"schema": SCHEMA, "synthetic_only": True, "authorizes_action": False, "authorizes_reuse": False,
            "fixture_plan_sha256": STAGE_PLAN, "roles": ["direct", "transitive", "optional_only", "foreign_book"],
            "same_effective_tick": f.TICK, "post_write_barrier": "STOCK_RECORD_RETURNED",
            "witnessed_pending_during_barrier": 1, "witnessed_pending_after_sigkill": 1,
            "unwritten_inboxes_byte_and_identity_unchanged": 3,
            "reaped_real_sigkill_without_success_stdout": True,
            "baseline_and_replays_via_stock_cli": len(stages), "fresh_stock_inbox_process_reads": inbox_reads,
            "explicit_local_ack_control_calls": 1, "verified_distinct_exact_ids": 2,
            "optional_or_foreign_notices": 0, "source_and_publication_storage_unchanged": True,
            "stages_in_enrollment_order": stages}


def main():
    argparse.ArgumentParser(description=__doc__).parse_args()
    with tempfile.TemporaryDirectory(prefix="og-cohort-restart-jny-") as tmp:
        receipt = asyncio.run(run(Path(tmp).resolve()))
    print(json.dumps(receipt, sort_keys=True, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
