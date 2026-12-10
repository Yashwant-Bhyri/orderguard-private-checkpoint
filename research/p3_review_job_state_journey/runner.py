"""Independent authentically pending C1 and exact-cut stock job-state replay."""
import argparse
import asyncio
from dataclasses import asdict
from hashlib import sha256
import json
from pathlib import Path
import sys
import tempfile

from ..decision_memory_routes import routes
from ..memory_book_shards import entrypoints, registry
from ..memory_native_tool import server as native
from ..memory_required_context import inbox
from ..memory_required_context_journey import runner as prior
from ..memory_source_intake.intake import Enrollment, Event, Intake, Span
from ..p3_review_job_state import state

CLI = "research.p3_review_job_state.state"
AUDIT = "research.p3_review_job_state_journey.audit"
INBOX = "research.memory_required_context.cli"
SCOPE = routes.Scope("fictional-conservatory", "fern-cabinet", "g2")
LEAF, ROOT, SIBLING, OTHER_LEAF = "hinge-gap", "hinge-alignment", "label-legibility", "legend-contrast"
OWNER, TICK = "conservatory-fixture-keeper", 131
JOB, PEER = "hinge-alignment-task", "label-legibility-task"
C1_REASON, CHANGE = "SUPERSEDED_REQUIRED_DEPENDENCY", "REQUIRED_EVIDENCE_CHANGED"
ORACLE = (("c1_first", "c1", "HISTORICAL_PENDING"), ("c1_repeat", "c1", "HISTORICAL_PENDING"),
          ("c2_completed_exact", "c2", "DUPLICATE_COMPLETED"), ("same_sequence_other_head", "b", "WITHHELD_UNVERIFIED"),
          ("verified_c3", "c3", "REOPENED_PENDING"), ("c3_repeat", "c3", "DUPLICATE_PENDING"))
op, race, need = prior.operator, prior.race, prior.need


def wire(value):
    return json.dumps(value, sort_keys=True, ensure_ascii=False, separators=(",", ":"), allow_nan=False).encode()


def sha(data):
    return sha256(data).hexdigest()


def stamp(path, data):
    content = wire(data)
    with path.open("xb") as fd:
        fd.write(content)
    return sha(content)


def stage(db, phase, *, archive=False):
    with Intake(db, Enrollment(SCOPE, OWNER)) as svc:
        def add(ident, key, kind, body, quote, *, supersedes=None, requires=()):
            raw, literal = body.encode(), quote.encode()
            start = raw.index(literal)
            x = Event(SCOPE, OWNER, ident, key, kind, body, Span(start, start + len(literal), sha(literal)),
                      target_arrival_id=supersedes, requires=requires)
            need(svc.ingest(x).status == "APPLIED", "independent fixture operation did not apply")

        if phase == 0:
            add("hinge-0", LEAF, "source", "Étain: [hinge gap 8 mm].", "hinge gap 8 mm")
            add("primary-0", ROOT, "decision", "Étain: [keep plate A].", "keep plate A", requires=("hinge-0",))
            add("labels-only", OTHER_LEAF, "source", "Pot labels passed contrast review.", "passed contrast")
            add("peer-0", SIBLING, "decision", "Keep the bold label.", "bold label", requires=("labels-only",))
        elif phase == 1:
            add("hinge-1", LEAF, "revision", "Relevé: [hinge gap 6 mm].", "hinge gap 6 mm", supersedes="hinge-0")
            # Deliberately do not rebind the older decision; C1 is distinct.
        elif phase == 2:
            add("primary-2", ROOT, "decision", "Relevé: [use plate B].", "use plate B",
                supersedes="primary-0", requires=("hinge-1",))
        elif phase == 3:
            add("hinge-3", LEAF, "revision", "Gravé: [hinge gap 3 mm].", "hinge gap 3 mm", supersedes="hinge-1")
            add("primary-3", ROOT, "decision", "Gravé: [use plate C].", "use plate C",
                supersedes="primary-2", requires=("hinge-3",))
        else:
            raise ValueError("invalid fixture phase")
        cut = svc.store.capture(SCOPE, TICK)
        receipts = {key: svc.read_current(TICK, (key,), "", 4096, 0, archive=True)
                    for key in (ROOT, SIBLING)} if archive else None
    return {"committed_seq": cut.committed_seq, "head_sha256": cut.head_sha256}, receipts


def event_id(pin, frontier):
    return sha(wire({"schema": inbox.EVENT, "consumer": pin["consumer"], "shard": pin["shard"],
                     "prior_receipt_sha256": pin["prior_receipt_sha256"], "scope_layout_sha256": pin["layout_sha256"],
                     "frontier": frontier}))


def exact_packet(packet, cut, phase):
    expected = ([("hinge-1", LEAF, "Relevé: [hinge gap 6 mm].", "hinge gap 6 mm"),
                 ("primary-2", ROOT, "Relevé: [use plate B].", "use plate B")] if phase == 2 else
                [("hinge-3", LEAF, "Gravé: [hinge gap 3 mm].", "hinge gap 3 mm"),
                 ("primary-3", ROOT, "Gravé: [use plate C].", "use plate C")])
    need(packet["schema"] == routes.SCHEMA and packet["status"] == "RESOLVED"
         and packet["authorizes_action"] is False and packet["roots"] == [ROOT]
         and packet["cut"] == {**cut, "scope": asdict(SCOPE), "effective_tick": TICK}
         and packet["optional"] == [] and len(packet["required"]) == 2
         and packet["receipt_sha256"] == sha(wire({k: v for k, v in packet.items() if k != "receipt_sha256"})),
         "stock complete proof not independently exact")
    for row, (ident, key, body, quote) in zip(packet["required"], expected, strict=True):
        raw, span = body.encode(), quote.encode()
        offset = raw.index(span)
        need(row["arrival_id"] == ident and row["claim_key"] == key and row["producer"] == OWNER
             and row["source_sha256"] == sha(raw) and row["span_sha256"] == sha(span)
             and (row["start"], row["end"], row["quote"]) == (offset, offset + len(span), quote),
             "frozen exact stock source or UTF-8 span changed")


async def fixture(work):
    (work / "home").mkdir(mode=0o700)
    forecast = work / "forecast.sqlite"
    expected_cuts = [stage(forecast, i)[0] for i in range(4)]
    source = work / "memory"
    source.mkdir(mode=0o700)
    book = source / "cabinet"
    book.mkdir()
    db, pub = book / registry.WRITER, book / registry.PUBLICATION
    zero, receipts = stage(db, 0, archive=True)
    need(zero == expected_cuts[0] and all(r["status"] == "RESOLVED" for r in receipts.values()),
         "initial fixture archives differ")
    enrollment_pin = stamp(book / registry.ENROLLMENT, {
        "schema": native.ENROLLMENT_SCHEMA, "scope": asdict(SCOPE), "producer": OWNER, "effective_tick": TICK,
        "roots": [ROOT], "query": "", "byte_budget": 4096, "optional_limit": 0, "publications": expected_cuts})
    layout = source / "layout.json"
    lay_opts = ["--layout", str(layout)]
    layout_pin = (await op.ok(work, "prepare", [*lay_opts, "--book", f"bench:cabinet:{enrollment_pin}"],
                              "PREPARED", write=True))["layout_sha256"]
    select = [*lay_opts, "--layout-sha256", layout_pin, "--shard", "bench"]
    previous = await prior.published(work, select, zero)
    host = work / "observed-inputs"
    host.mkdir(mode=0o700)
    subscriptions, config, wires, inbox_opts = {}, {}, {}, {}
    for key, name in ((ROOT, "hinge-recipient"), (SIBLING, "label-recipient")):
        conf = {"schema": inbox.SUBSCRIPTION, "consumer": name, "shard": "bench", "layout_sha256": layout_pin,
                "prior_receipt_sha256": receipts[key]["receipt_sha256"]}
        path, box = host / f"{name}.json", host / f"{name}.sqlite"
        sub_pin = stamp(path, conf)
        subscriptions[key] = inbox.load_subscription(path, sub_pin)
        config[key], wires[key] = conf, box
        inbox_opts[key] = {"subscription": path, "subscription-sha256": sub_pin, "inbox": box}

    proofs, observed = {}, []
    for phase in (1, 2, 3):
        cut, _ = stage(db, phase)
        need(cut == expected_cuts[phase], "synthetic publication did not match independent oracle")
        previous = await prior.published(work, select, cut, previous)
        got = inbox.observe(wires[ROOT], subscriptions[ROOT], layout, TICK)  # setup only
        row = {"schema": inbox.EVENT, "event_id": event_id(config[ROOT], cut),
               "reason": C1_REASON if phase == 1 else CHANGE, "invalidated_frontier": cut,
               "observed_effective_tick": TICK, "delivery_state": "PENDING"}
        need(got["status"] == "INVALIDATION_QUEUED" and got["event"] == row, "unexpected authentic inbox state")
        peer = inbox.observe(wires[SIBLING], subscriptions[SIBLING], layout, TICK)  # setup only
        need(peer["status"] == "REQUIRED_UNCHANGED" and peer["event"] is None,
             "setup changed unrelated cue target")
        observed.append(row)
        bound = registry.load_layout(layout, layout_pin)
        packet = entrypoints.read_shard(bound, "bench")
        if phase == 1:
            need(packet["status"] == "REQUIRED_UNAVAILABLE" and packet["packet"]["reason"] == C1_REASON,
                 "C1 did not actually have the frozen supersession-gap reason")
            continue
        need(packet["status"] == "RESOLVED", "C2/C3 current proof not resolved during fixture setup")
        proof = packet["packet"]
        exact_packet(proof, cut, phase)
        proofs[phase] = proof
        if phase == 2:
            with native.ReadOnlyStore(db) as view, view._transaction():
                cut2 = routes.Cut(SCOPE, cut["committed_seq"], TICK, cut["head_sha256"])
                sibling = view._route(routes.Request(cut2, (SIBLING,), "", 4096, 0))
            need(sibling["status"] == "RESOLVED" and [v["claim_key"] for v in sibling["required"]]
                 == [OTHER_LEAF, SIBLING], "actual sibling C2 source-backed completion unavailable")
    with native.ReadOnlyStore(db) as view, view._transaction():
        cut3 = routes.Cut(SCOPE, expected_cuts[3]["committed_seq"], TICK, expected_cuts[3]["head_sha256"])
        prefix = view._prefix(cut3)
        for cut in expected_cuts[1:]:
            need(prefix[cut["committed_seq"] - 1]["head"] == cut["head_sha256"],
                 "C3 does not independently preserve the actual C1/C2 writer history")
    host_pin = {"schema": state.PIN_SCHEMA, "scope": asdict(SCOPE), "review": ROOT, "dependency": LEAF,
                "effective_tick": TICK, "shard": "bench", "consumer": config[ROOT]["consumer"],
                "prior_receipt_sha256": config[ROOT]["prior_receipt_sha256"], "layout_sha256": layout_pin,
                "subscription_sha256": inbox_opts[ROOT]["subscription-sha256"], "job_id": JOB, "sibling_id": PEER,
                "completed_receipt_sha256": proofs[2]["receipt_sha256"]}
    cues = {f"c{i}": {"notice_id": r["event_id"], "frontier": r["invalidated_frontier"]}
            for i, r in enumerate(observed, 1)}
    host_pin.update(cues)
    pin_path = host / "host-pin.json"
    pin_hash = stamp(pin_path, host_pin)
    allowed = work / "disposable"
    allowed.mkdir(mode=0o700)
    jobs = allowed / "only-jobs.sqlite"
    state.initialize(jobs, host_pin, pin_hash, proofs[2], sibling)
    fake = cues["c2"]["frontier"] | {"head_sha256": sha(b"fern alternate independently unverified head B")}
    need(fake != cues["c2"]["frontier"], "fake cut collided with exact C2")
    cues["b"] = {"notice_id": event_id(config[ROOT], fake), "frontier": fake}
    need(cues["b"]["notice_id"] not in {x["event_id"] for x in observed}, "unverified head already enrolled")
    return {"cues": cues, "events": observed, "proof": proofs, "sibling": sibling, "jobs": jobs, "pin": pin_hash,
            "inventory": inbox_opts,
            "args": {"layout": layout, "subscription": inbox_opts[ROOT]["subscription"], "inbox": wires[ROOT],
                     "pin": pin_path, **asdict(SCOPE), "review": ROOT, "job-id": JOB, "jobs": jobs, "pin-sha256": pin_hash}}


def identity(path):
    info = path.lstat()
    return (info.st_dev, info.st_ino, info.st_mode, info.st_mtime_ns,
            sha(path.read_bytes()) if path.is_file() else "DIRECTORY")


def snapshot(root, exclude=()):
    return {p: identity(p) for p in root.rglob("*") if p not in exclude}


def flags(x):
    return [arg for k, v in x.items() for arg in ("--" + k, str(v))]


async def read_cli(work, module, args):
    async with prior.child(work, ["-m", module, *args], write=False) as child:
        stdout, stderr = await asyncio.wait_for(child.communicate(), 15)
        need(child.returncode == 0 and stdout and not stderr, "isolated read-only stock/author subprocess failed")
    return json.loads(stdout)


async def present(work, jobs, args, *, write):
    rule, env = race.props(work, "reader")
    if write:
        allowed = [str(jobs), str(jobs) + "-journal", str(jobs) + "-wal", str(jobs) + "-shm"]
        rule += "(allow file-write* " + " ".join("(literal " + json.dumps(x) + ")" for x in allowed) + ")"
    child = await asyncio.create_subprocess_exec(
        "/usr/bin/sandbox-exec", "-p", rule, sys.executable, "-B", "-m", AUDIT,
        str(jobs), str(int(write)), "present", *args, cwd=race.REPO, env=env,
        stdin=asyncio.subprocess.DEVNULL, stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.PIPE)
    try:
        stdout, stderr = await asyncio.wait_for(child.communicate(), 15)
        need(child.returncode == 0 and stdout and stderr, "isolated actual state CLI failed")
        return json.loads(stdout), json.loads(stderr)
    finally:
        if child.returncode is None:
            child.kill()
            await child.wait()


async def run(work):
    fixture_data = await fixture(work)
    d, jobs = fixture_data, fixture_data["jobs"]
    options = {"jobs": jobs, "pin-sha256": d["pin"]}
    baseline, reviewed, stopped = {}, {}, []
    read_counts = {"job_readbacks": 0, "stock_inventory": 0}
    aliases = {cue["notice_id"]: label.upper() for label, cue in d["cues"].items()}

    async def inventory():
        out = {}
        for root in (ROOT, SIBLING):
            r = await read_cli(work, INBOX, ["inbox", *flags(d["inventory"][root])])
            read_counts["stock_inventory"] += 1
            expected = d["events"] if root == ROOT else []
            need(r["schema"] == inbox.RESULT and r["status"] == "INBOX" and r["events"] == expected
                 and r["authorizes_action"] is r["authorizes_reuse"] is False, "stock inbox not exact")
            out[root] = [x | {"event_id": aliases[x["event_id"]]} for x in r["events"]]
        return out

    complete = {JOB: d["proof"][2], PEER: d["sibling"]}
    desired_completed = {job: {"sha256": sha(wire(receipt)), "receipt": receipt} for job, receipt in complete.items()}
    c3 = d["cues"]["c3"]
    one = {JOB: {"notice_id": c3["notice_id"], "sequence": c3["frontier"]["committed_seq"],
                 "writer_head": c3["frontier"]["head_sha256"], "evidence_receipt_sha256": d["proof"][3]["receipt_sha256"]}}

    async def job_view(expected):
        got = await read_cli(work, CLI, ["read-jobs", *flags(options)])
        read_counts["job_readbacks"] += 1
        need(got == {"schema": state.STATE_SCHEMA, "completed": desired_completed, "pending": expected},
             "actual distinct job readback changed immutable completion/sibling or wrong pending work")
        return {"completed": {name: {"seq": row["receipt"]["cut"]["committed_seq"], "receipt_hash": row["sha256"],
                                     "scope_exact": True} for name, row in got["completed"].items()},
                "pending": {name: row | {"notice_id": aliases[row["notice_id"]]} for name, row in got["pending"].items()}}

    baseline["jobs"] = await job_view({})
    baseline["stock_inventories"] = await inventory()
    initial_storage = snapshot(work, (jobs, jobs.parent))

    for case, cue, want in ORACLE:
        row = d["cues"][cue]
        offered = {"notice-id": row["notice_id"], "sequence": row["frontier"]["committed_seq"],
                   "writer-head": row["frontier"]["head_sha256"]}
        first_c3 = case == "verified_c3"
        prior_job = identity(jobs)
        got, count = await present(work, jobs, flags(d["args"] | offered), write=first_c3)
        want_reopen = int(first_c3)
        actual = got.get("status")
        need(got == {"status": actual, "reopened": want_reopen, "new_jobs": 0, "authorizes_action": False},
             f"{case}: unsafe response shape or unexpected reopen")
        if actual != want:
            stopped.append(case)
        need(count["disposable_job_write_connections"] == want_reopen
             and count["stock_current_reads"] == int(cue == "c3")
             and count["stock_inbox_inventory"] == int(cue != "b"),
             f"{case}: unexpected observer writes or current/inbox calls")
        if first_c3:
            need(identity(jobs)[:3] == prior_job[:3] and identity(jobs)[-1] != prior_job[-1],
                 "allowed transition did not persist in same disposable job file")
        else:
            need(identity(jobs) == prior_job, f"{case}: no-op changed disposable DB")
        after = await job_view(one if cue == "c3" else {})
        need(snapshot(work, (jobs, jobs.parent)) == initial_storage,
             f"{case}: non-job fixture bytes/identity/mtime changed")
        reviewed[case] = {"offered_alias": aliases[row["notice_id"]], "offered_frontier": row["frontier"],
                          "expected_status": want, "actual_operator_result": got, "audit": count,
                          "separate_job_readback": after}

    final = await inventory()
    need(final == baseline["stock_inventories"], "stock inbox delivery states changed")
    return {"schema": "og.review-job.independent-acceptance/v1", "synthetic_offline": True,
            "result": "ACCEPTANCE_MISMATCH" if stopped else "PASS", "mismatched_cases": stopped,
            "actual_present_invocations": len(reviewed), **read_counts,
            "immutable_non_job_storage_and_exact_inbox_unchanged": True,
            "c1_independently_enrolled_pending_reason": C1_REASON,
            "c3_full_stock_prefix_contains_c2_head": True, "observer_ack_or_transport_invocations": 0,
            "job_fixture_baseline": baseline, "actual_reviews_separate_job_reads": reviewed,
            "separate_stock_inventory_after": final, "atomic_cross_store_check": False}


def main():
    argparse.ArgumentParser(description=__doc__).parse_args()
    with tempfile.TemporaryDirectory(prefix="og-fern-job-independent-") as root:
        result = asyncio.run(run(Path(root).resolve()))
    print(json.dumps(result, ensure_ascii=False, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
