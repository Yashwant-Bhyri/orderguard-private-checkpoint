"""Independent raw-wire pins and setup for fresh fictional orchid cabinet reviews."""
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

OWNER, ROOT, LEAF, TICK = "orchid-fixture-custodian", "shelf-alignment", "shim-width", 314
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
    depth = ["37 mm", "32 mm", "24 mm", "24 mm"][phase]
    decision = "align shelf braces"
    return [
        ("shim" + str(phase), LEAF, "source" if phase == 0 else "revision",
         "🪵 Shim: " + depth + ". " + book + "-measurement-" + str(phase), 11, 16, depth),
        ("root" + str(phase), ROOT, "decision",
         "¶ Root: " + decision + ". " + book + "-worksheet-" + str(phase), 9, 27, decision),
    ]


def append(path, scope, phase, *, archive=False):
    with Intake(path, Enrollment(scope, OWNER)) as intake:
        for index, (arrival, key, kind, text, lo, hi, quote) in enumerate(seed_rows(scope.book, phase)):
            expect(text.encode()[lo:hi] == quote.encode(), "preregistered UTF-8 span differs")
            previous = ("shim" if index == 0 else "root") + str(phase - 1) if phase else None
            event = Event(scope, OWNER, arrival, key, kind, text, Span(lo, hi, pin(quote.encode())),
                          target_arrival_id=previous, requires=("shim" + str(phase),) if index else ())
            expect(intake.ingest(event).status == "APPLIED", "stock did not commit independent source")
        cut = intake.store.capture(scope, TICK)
        receipt = intake.read_current(TICK, (ROOT,), "", 4096, 0, archive=True) if archive else None
    return {"committed_seq": cut.committed_seq, "head_sha256": cut.head_sha256}, receipt


def stock_read(layout_path, layout_digest):
    layout = registry.load_layout(layout_path, layout_digest)
    return entrypoints.read_shard(layout, "orchid")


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


async def prepare(work, label, scope, advancement=None):
    base = work / "producer-state" / label
    base.mkdir(mode=0o700)
    host, sources = base / "host", base / "sources"
    host.mkdir(mode=0o700)
    sources.mkdir(mode=0o700)
    shard = sources / "cabinet"
    shard.mkdir(mode=0o700)
    forecast, writer = base / "forecast.sqlite", shard / registry.WRITER
    cuts = [append(forecast, scope, idx)[0] for idx in range(3 if not advancement else 4)]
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
                     [*opts, "--book", "orchid:cabinet:" + epin], "PREPARED", write=True))["layout_sha256"]
    opts += ["--layout-sha256", layout_digest, "--shard", "orchid"]
    pointer = await setup.published(work, opts, cuts[0])
    spec = {"schema": inbox.SUBSCRIPTION, "consumer": "orchid-independent-reader", "shard": "orchid",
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
    job_id, sibling_id = "align-" + scope.book, "unrelated-" + scope.book
    state_path = host / "jobs.sqlite"
    job_binding = {"job_id": job_id, "sibling_id": sibling_id,
                   "completed_receipt_sha256": receipts[1]["receipt_sha256"]}
    jbpin = pin(wire(job_binding))
    state.initialize(state_path, job_binding, jbpin, receipts[1], {"private-fixture-tag": "unrelated-sibling"})
    with sqlite3.connect(state_path) as db:
        db.execute("INSERT INTO pending VALUES (?,?,?,?,?)", (job_id, expect_event, cuts[2]["committed_seq"],
                   cuts[2]["head_sha256"], receipts[2]["receipt_sha256"]))
    frontier_pin = emit(host / "attested-C3.json", {"schema": ATTEST, "scope": asdict(scope),
                         "shard": "orchid", "layout_sha256": layout_digest, **cuts[2], "effective_tick": TICK})
    pickup_host = {"schema": PICKUP_ENROLL, "scope": asdict(scope), "review": ROOT, "job_id": job_id,
                   "shard": "orchid", "dependency": LEAF, "layout_path": "sources/layout.json",
                   "layout_sha256": layout_digest, "subscription_path": "host/sub.json",
                   "subscription_sha256": subpin, "inbox_path": "host/inbox.sqlite",
                   "jobs_path": "host/jobs.sqlite", "jobs_binding_sha256": jbpin,
                   "frontier_path": "host/attested-C3.json", "effective_tick": TICK, "notice_id": expect_event,
                   "pending": cuts[2], "completion": cuts[1], "completed_receipt_sha256": receipts[1]["receipt_sha256"],
                   "evidence_receipt_sha256": receipts[2]["receipt_sha256"]}
    pick_enroll = base / "pickup.json"
    pp = emit(pick_enroll, pickup_host)
    if advancement:
        pointer_bytes = (shard / registry.PUBLICATION).read_bytes()
        actual, recent = append(writer, scope, 3, archive=True)
        expect(actual == cuts[3] and recent == receipts[3] and
               cuts[3]["committed_seq"] > cuts[2]["committed_seq"],
               "new independent stock cut not committed")
        if advancement == "published":
            await setup.published(work, opts, actual, pointer)
            witness = stock_read(layout, layout_digest)
            expect(witness["status"] == "RESOLVED" and witness["packet"] == receipts[3]
                   and [r["quote"] for r in receipts[3]["required"]] == [r["quote"] for r in receipts[2]["required"]]
                   and receipts[3]["receipt_sha256"] != receipts[2]["receipt_sha256"],
                   "later equal-word genuine proof not established")
            source_state = "PUBLISHED_LATER_EQUAL_WORDS"
        else:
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
    if advancement:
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
    return {"base": base, "expected_frame": frame, "expected_receiver": wire(expected_receive),
            "receiver_pin_record": receiver_pin_record, "scope": asdict(scope), "notice": expect_event,
            "receive": (receiver_path, rp), "produce": [str(v) for pair in pargs for v in pair],
            "stock_witness": source_state, "historical_packet": receipts[1], "current_packet": receipts[2]}
