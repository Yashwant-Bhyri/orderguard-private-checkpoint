"""Independent raw-wire pins and new terrarium gauge fixture setup. No measured runtime."""
from dataclasses import asdict
from hashlib import sha256
import json
import sqlite3

from ..decision_memory_routes import routes
from ..memory_book_shards import entrypoints, registry
from ..memory_native_tool import server as native
from ..memory_required_context import inbox
from ..memory_required_context_journey import runner as setup
from ..memory_source_intake.intake import Enrollment, Event, Intake, Span
from ..p3_review_job_state import state

OWNER, ROOT, LEAF, TICK = "fixture-terrarium-keeper", "tap-calibration-review", "water-flow-reading", 507
PICKUP_ENROLL, ATTEST = "og.review-job-pickup.enrollment/v1", "og.review-job-pickup.frontier/v1"
RECEIVE_ENROLL, VIEW = "og.system-one-pickup-receive.enrollment/v1", "og.system-one-pickup-view/v1"
VERIFIED, UNAVAILABLE = "VERIFIED_PICKUP", "CURRENT_EVIDENCE_UNAVAILABLE"
MESSAGE = "current evidence unavailable"


def wire(x):
    return json.dumps(x, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False).encode("utf-8")


def pin(raw):
    return sha256(raw).hexdigest()


def emit(path, value):
    raw = wire(value)
    with path.open("xb") as out:
        out.write(raw)
    return pin(raw)


def expect(ok, msg):
    if not ok:
        raise AssertionError(msg)


def seed_rows(book, phase):
    volume = ["30 L", "18 L", "12 L", "08 L"][phase]
    decision = "calibrate north tap"
    return [
        ("flow" + str(phase), LEAF, "source" if phase == 0 else "revision",
         "🪴 Flow: " + volume + ". " + book + "-log-" + str(phase), 11, 15, volume),
        ("root" + str(phase), ROOT, "decision",
         "§ Plan: " + decision + ". " + book + "-worksheet-" + str(phase), 9, 28, decision),
    ]


def append(path, scope, phase, *, archive=False):
    with Intake(path, Enrollment(scope, OWNER)) as intake:
        for index, (arrival, key, kind, text, lo, hi, quote) in enumerate(seed_rows(scope.book, phase)):
            expect(text.encode()[lo:hi] == quote.encode(), "preregistered UTF-8 span differs")
            previous = ("flow" if index == 0 else "root") + str(phase - 1) if phase else None
            event = Event(scope, OWNER, arrival, key, kind, text, Span(lo, hi, pin(quote.encode())),
                          target_arrival_id=previous, requires=("flow" + str(phase),) if index else ())
            expect(intake.ingest(event).status == "APPLIED", "stock did not commit independent source")
        cut = intake.store.capture(scope, TICK)
        receipt = intake.read_current(TICK, (ROOT,), "", 4096, 0, archive=True) if archive else None
    return {"committed_seq": cut.committed_seq, "head_sha256": cut.head_sha256}, receipt


def stock_read(layout_path, layout_digest):
    layout = registry.load_layout(layout_path, layout_digest)
    return entrypoints.read_shard(layout, "terrarium")


def manual_receipt(scope, cut, phase):
    req = []
    for i, (arrival, key, kind, text, lo, hi, quote) in enumerate(seed_rows(scope.book, phase)):
        seq = phase * 2 + i + 1
        req.append({"seq": seq, "claim_key": key, "source_sha256": pin(text.encode()), "start": lo, "end": hi,
                    "quote": quote, "span_sha256": pin(quote.encode()), "arrival_id": arrival,
                    "producer": OWNER, "kind": kind})
    body = {"schema": "orderguard.decision-memory.route/v1", "status": "RESOLVED", "authorizes_action": False,
            "cut": {"scope": asdict(scope), **cut, "effective_tick": TICK}, "roots": [ROOT],
            "required": req, "optional": [], "optional_truncated": False}
    return {**body, "receipt_sha256": pin(wire(body))}


async def prepare(work, label, scope, later_unpublished=False):
    base = work / "producer-state" / label
    base.mkdir(mode=0o700)
    host, sources = base / "host", base / "sources"
    host.mkdir(mode=0o700)
    sources.mkdir(mode=0o700)
    shard = sources / "reservoir"
    shard.mkdir(mode=0o700)
    forecast, writer = base / "forecast.sqlite", shard / registry.WRITER
    cuts = [append(forecast, scope, idx)[0] for idx in range(3 if not later_unpublished else 4)]
    receipts = [manual_receipt(scope, cuts[idx], idx) for idx in range(len(cuts))]
    front, original = append(writer, scope, 0, archive=True)
    expect(front == cuts[0] and original == receipts[0], "writer initial receipt differs from independent forecast")
    epin = emit(shard / registry.ENROLLMENT, {"schema": native.ENROLLMENT_SCHEMA, "scope": asdict(scope),
                                            "producer": OWNER, "effective_tick": TICK, "roots": [ROOT],
                                            "query": "", "optional_limit": 0, "byte_budget": 4096,
                                            "publications": cuts})
    layout = sources / "layout.json"
    opts = ["--layout", str(layout)]
    layout_digest = (await setup.operator.ok(work, "prepare",
                     [*opts, "--book", "terrarium:reservoir:" + epin], "PREPARED", write=True))["layout_sha256"]
    opts += ["--layout-sha256", layout_digest, "--shard", "terrarium"]
    pointer = await setup.published(work, opts, cuts[0])
    spec = {"schema": inbox.SUBSCRIPTION, "consumer": "independent-gauge-reader", "shard": "terrarium",
            "layout_sha256": layout_digest, "prior_receipt_sha256": original["receipt_sha256"]}
    subscription, inbox_path = host / "sub.json", host / "inbox.sqlite"
    subpin = emit(subscription, spec)
    for phase in (1, 2):
        actual, archive = append(writer, scope, phase, archive=True)
        expect(actual == cuts[phase] and archive == receipts[phase],
               "constructed expected exact C2/C3 differs from genuine stored archive")
        pointer = await setup.published(work, opts, actual, pointer)
        source = stock_read(layout, layout_digest)
        expect(source["status"] == "RESOLVED" and source["packet"] == receipts[phase],
               "stock fresh publication differs from precomputed receipt")
    expect_event = pin(wire({"schema": inbox.EVENT, "consumer": spec["consumer"], "shard": spec["shard"],
                             "prior_receipt_sha256": spec["prior_receipt_sha256"],
                             "scope_layout_sha256": spec["layout_sha256"], "frontier": cuts[2]}))
    applied = inbox.observe(inbox_path, inbox.load_subscription(subscription, subpin), layout, TICK)
    expect(applied["status"] == "INVALIDATION_QUEUED" and applied["event"]["event_id"] == expect_event
           and applied["event"]["delivery_state"] == "PENDING", "expected exact pending C3 notice not durable")
    job_id, sibling_id = "verify-flow-" + scope.book, "unrelated-" + scope.book
    state_path = host / "jobs.sqlite"
    job_binding = {"job_id": job_id, "sibling_id": sibling_id,
                   "completed_receipt_sha256": receipts[1]["receipt_sha256"]}
    jbpin = pin(wire(job_binding))
    state.initialize(state_path, job_binding, jbpin, receipts[1], {"private-fixture-tag": "unrelated-sibling"})
    with sqlite3.connect(state_path) as db:
        db.execute("INSERT INTO pending VALUES (?,?,?,?,?)", (job_id, expect_event, cuts[2]["committed_seq"],
                   cuts[2]["head_sha256"], receipts[2]["receipt_sha256"]))
    frontier_pin = emit(host / "attested-C3.json", {"schema": ATTEST, "scope": asdict(scope),
                         "shard": "terrarium", "layout_sha256": layout_digest, **cuts[2], "effective_tick": TICK})
    pickup_host = {"schema": PICKUP_ENROLL, "scope": asdict(scope), "review": ROOT, "job_id": job_id,
                   "shard": "terrarium", "dependency": LEAF, "layout_path": "sources/layout.json",
                   "layout_sha256": layout_digest, "subscription_path": "host/sub.json",
                   "subscription_sha256": subpin, "inbox_path": "host/inbox.sqlite",
                   "jobs_path": "host/jobs.sqlite", "jobs_binding_sha256": jbpin,
                   "frontier_path": "host/attested-C3.json", "effective_tick": TICK, "notice_id": expect_event,
                   "pending": cuts[2], "completion": cuts[1], "completed_receipt_sha256": receipts[1]["receipt_sha256"],
                   "evidence_receipt_sha256": receipts[2]["receipt_sha256"]}
    pick_enroll = base / "pickup.json"
    pp = emit(pick_enroll, pickup_host)
    pointer_bytes = (shard / registry.PUBLICATION).read_bytes()
    c3_pointer_digest = pin(pointer_bytes)
    if later_unpublished:
        actual, recent = append(writer, scope, 3, archive=True)
        expect(actual == cuts[3] and recent == receipts[3] and
               cuts[3]["committed_seq"] > cuts[2]["committed_seq"],
               "new independent stock cut not committed")
        expect((shard / registry.PUBLICATION).read_bytes() == pointer_bytes, "lag changed pointer bytes")
        witness = stock_read(layout, layout_digest)
        expect(witness["status"] == "PUBLICATION_LAG" and witness["packet"] is None,
               "independent stock did not witness genuine lag")
        source_state = "PUBLICATION_LAG"
        with native.ReadOnlyStore(writer) as archive:
            expect(archive.reopen(scope, receipts[2]["receipt_sha256"]) == receipts[2],
                   "independent exact C3 archive not retained")
    else:
        source_state = "RESOLVED"
    pending = {"job_id": job_id, "notice_id": expect_event, "job_status": "pending", "authorizes_action": False}
    public = {"schema": VIEW, **pending, "scope": asdict(scope), "review": ROOT, "evidence_only": True}
    if later_unpublished:
        expected_pickup = {**pending, "status": UNAVAILABLE, "message": MESSAGE}
        expected_receive = {**public, "status": UNAVAILABLE, "message": MESSAGE}
        originals = {}
    else:
        expected_pickup = {**pending, "status": VERIFIED,
                           "historical_completion": {"status": "historical", "receipt": receipts[1]},
                           "current_cut": receipts[2]["cut"], "current_proof": receipts[2],
                           "changed_source": receipts[2]["required"][0]}
        expected_receive = {**public, **expected_pickup, "source_byte_ranges_independently_checked": True}
        originals = {row[0]: row[3] for phase in (1, 2) for row in seed_rows(scope.book, phase)}
    frame = wire(expected_pickup) + b"\n"
    receiver_pin_record = {"schema": RECEIVE_ENROLL, "scope": asdict(scope), "review": ROOT,
                           "dependency": LEAF, "producer": OWNER, "job_id": job_id, "notice_id": expect_event,
                           "historical_cut": receipts[1]["cut"], "current_cut": receipts[2]["cut"],
                           "historical_receipt_sha256": receipts[1]["receipt_sha256"],
                           "current_receipt_sha256": receipts[2]["receipt_sha256"], "wire_sha256": pin(frame),
                           "source_text": originals}
    receiver_path = work / "host-inbox" / (label + ".json")
    rp = emit(receiver_path, receiver_pin_record)
    pargs = (("--enrollment", pick_enroll), ("--enrollment-sha256", pp), ("--frontier-sha256", frontier_pin),
             ("--tenant", scope.tenant), ("--book", scope.book), ("--generation", scope.generation),
             ("--review", ROOT), ("--job-id", job_id))
    run_id = "terrarium-composed-independent-" + label
    s1 = wire(expected_receive)
    terminal_policy = {"schema": "og.system-one-recipient.enrollment/v1",
                       **{k: expected_receive[k] for k in ("status", "scope", "review", "job_id", "notice_id")},
                       "run_id": run_id, "wire_sha256": pin(s1),
                       "current_cut": expected_receive.get("current_cut"),
                       "required": [] if later_unpublished else receipts[2]["required"],
                       "source_text": {} if later_unpublished else {
                           row[0]: row[3] for row in seed_rows(scope.book, 2)
                       }}
    terminal_path = work / "host-inbox" / (label + ".terminal.json")
    tp = emit(terminal_path, terminal_policy)
    display = {k: expected_receive[k] for k in ("status", "scope", "review", "job_id", "notice_id",
                                               "job_status", "evidence_only", "authorizes_action")}
    display["schema"] = "og.system-one-recipient.display/v1"
    if later_unpublished:
        display["message"] = MESSAGE
    else:
        display.update(current_cut=receipts[2]["cut"], required=receipts[2]["required"])
    return {"base": base, "expected_pickup_frame": frame, "expected_system_one_frame": s1,
            "expected_terminal_display": wire(display), "terminal_enrollment": (terminal_path, tp),
            "run_id": run_id, "scope": asdict(scope), "notice": expect_event,
            "receive_enrollment": (receiver_path, rp), "pickup_enrollment": (pick_enroll, pp),
            "frontier_pin": frontier_pin, "pickup_argv": [str(v) for pair in pargs for v in pair],
            "stock_witness": source_state, "historical_packet": receipts[1], "current_packet": receipts[2],
            "initial_C3_pointer_sha256": c3_pointer_digest}


async def freeze_plan(work):
    """Freeze both full expected wires before the first measured pickup."""
    for name in ("home", "producer-state", "host-inbox", "independent-expected"):
        (work / name).mkdir(mode=0o700)
    cases, arms = {}, []
    for label in ("complete", "lag"):
        scope = routes.Scope("fictional-terrarium-lab", "gauge-" + label, "glass16")
        spec = await prepare(work, label, scope, later_unpublished=(label == "lag"))
        expectation_names = {"frame": "expected_pickup_frame", "view": "expected_system_one_frame",
                             "display": "expected_terminal_display"}
        expect(spec["expected_pickup_frame"].endswith(b"\n") and
               b"\n" not in spec["expected_system_one_frame"] and b"\n" not in spec["expected_terminal_display"],
               "whole-wire framing changed")
        entry = {"case": label, "run_id": spec["run_id"], "frontier_sha256": spec["frontier_pin"],
                 "pointer_sha256": spec["initial_C3_pointer_sha256"]}
        for key, accessor in (("pickup", "pickup_enrollment"), ("system_one", "receive_enrollment"),
                             ("recipient", "terminal_enrollment")):
            pathname, digest = spec[accessor]
            entry[key] = [str(pathname.relative_to(work)), digest]
        for stage, field in expectation_names.items():
            raw = spec[field]
            target = work / "independent-expected" / (label + "." + stage)
            with target.open("xb") as out:
                out.write(raw)
            entry[stage] = [str(target.relative_to(work)), pin(raw)]
        arms.append(entry)
        cases[label] = spec
    expect(cases["complete"]["stock_witness"] == "RESOLVED" and cases["lag"]["stock_witness"] == "PUBLICATION_LAG"
           and cases["complete"]["scope"] != cases["lag"]["scope"] and cases["complete"]["notice"] != cases["lag"]["notice"],
           "independent contrast not established")
    plan = work / "independent-plan.json"
    plan_sha = emit(plan, {"schema": "og.whole-handoff.plan/v1", "root": str(work), "arms": arms})
    return plan, plan_sha, cases
