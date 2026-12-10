"""Independent synthetic typesetter sources, immutable pins and queued work."""
from dataclasses import asdict
from hashlib import sha256
import json
import sqlite3

from ..decision_memory_routes import routes
from ..memory_book_shards import entrypoints, registry
from ..memory_native_tool import server as native
from ..memory_required_context import inbox
from ..memory_required_context_journey import runner as prior
from ..memory_source_intake.intake import Enrollment, Event, Intake, Span
from ..p3_review_job_state import state

SCOPE, FOREIGN = (routes.Scope("fictional-typesetter", book, "g6") for book in ("type-bench", "sort-tray"))
JOB, PEER = "measure-composing-stick", "clean-sibling-drawer"
PEER_TAG = "SIBLING-MARKER-PRIVATE-TYPECASE"
ROOT, LEAF, OWNER, TICK = "letter-height-review", "measured-letter-height", "fictional-typekeeper", 163
PICKUP_ENROLLMENT = "og.review-job-pickup.enrollment/v1"
FRONTIER = "og.review-job-pickup.frontier/v1"
need, op = prior.need, prior.operator

# Separate exact occurrences and visible proof. C4 deliberately retains all
# C3 quotes while changing both the actual source bytes and logical frontier.
BODIES = (
    ("Forme: [height 38 mm].", "height 38 mm", "Préface: [initial composing proof].", "initial composing proof"),
    ("Épreuve: [height 31 mm]; mark A.", "height 31 mm",
     "Étude: [set the interim stick].", "set the interim stick"),
    ("Épreuve: [height 27 mm]; mark B.", "height 27 mm",
     "Étude: [set the narrower stick].", "set the narrower stick"),
    ("Témoin: [height 27 mm]; reproduced mark.", "height 27 mm",
     "Témoin: [set the narrower stick].", "set the narrower stick"),
)


def wire(x):
    return json.dumps(x, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False).encode()


def sha(raw):
    return sha256(raw).hexdigest()


def stamp(path, value):
    raw = wire(value)
    with path.open("xb") as f:
        f.write(raw)
    return sha(raw)


def stage(path, scope, phase, *, withdrawal=False, archive=False):
    leaf, quote, root, decision = BODIES[phase]
    with Intake(path, Enrollment(scope, OWNER)) as intake:
        def add(name, key, kind, body, literal, *, replaces=None, deps=()):
            encoded, chunk = body.encode(), literal.encode()
            start = encoded.index(chunk)
            e = Event(scope, OWNER, name, key, kind, body, Span(start, start + len(chunk), sha(chunk)),
                      target_arrival_id=replaces, requires=deps)
            need(intake.ingest(e).status == "APPLIED", "independent source could not apply")

        if withdrawal:
            need(phase == 3, "withdraw control not on its frozen newest cut")
            add("lead-withdrawn", LEAF, "withdrawal", "Withdrawn caliper service.", "Withdrawn",
                replaces="lead-2")
        else:
            add(f"lead-{phase}", LEAF, "source" if phase == 0 else "revision", leaf, quote,
                replaces=None if phase == 0 else f"lead-{phase - 1}")
            add(f"review-{phase}", ROOT, "decision", root, decision,
                replaces=None if phase == 0 else f"review-{phase - 1}", deps=(f"lead-{phase}",))
        cut = intake.store.capture(scope, TICK)
        receipt = (intake.read_current(TICK, (ROOT,), "", 4096, 0, archive=True) if archive else None)
    return {"committed_seq": cut.committed_seq, "head_sha256": cut.head_sha256}, receipt


def notice_id(spec, cut):
    return sha(wire({"schema": inbox.EVENT, "prior_receipt_sha256": spec["prior_receipt_sha256"],
                     "consumer": spec["consumer"], "shard": spec["shard"],
                     "scope_layout_sha256": spec["layout_sha256"], "frontier": cut}))


def exact(packet, scope, frontier, phase):
    leaf, quote, root, decision = BODIES[phase]
    need(packet["schema"] == routes.SCHEMA and packet["status"] == "RESOLVED" and packet["authorizes_action"] is False
         and packet["cut"] == {**frontier, "effective_tick": TICK, "scope": asdict(scope)}
         and packet["roots"] == [ROOT] and packet["optional"] == [] and len(packet["required"]) == 2
         and packet["receipt_sha256"] == sha(wire({k: v for k, v in packet.items() if k != "receipt_sha256"})),
         "incorrect whole receipt or enrolled scope")
    for row, ident, key, body, snippet in zip(packet["required"], (f"lead-{phase}", f"review-{phase}"),
                                               (LEAF, ROOT), (leaf, root), (quote, decision), strict=True):
        raw, part = body.encode(), snippet.encode()
        pos = raw.index(part)
        need(row["arrival_id"] == ident and row["claim_key"] == key and row["producer"] == OWNER
             and row["source_sha256"] == sha(raw) and row["span_sha256"] == sha(part)
             and (row["start"], row["end"], row["quote"]) == (pos, pos + len(part), snippet),
             "stock source does not match independent occurrence and UTF-8 span oracle")
    return packet


def source(f):
    layout = registry.load_layout(f["layout"], f["layout_pin"])
    return entrypoints.read_shard(layout, "bench")


def make_job(f, filename, receipt_hash=None, event=None):
    path = f["host"] / filename
    bind = {"job_id": JOB, "sibling_id": PEER, "completed_receipt_sha256": f["c2"]["receipt_sha256"]}
    binding_hash = sha(wire(bind))
    sibling = {"kind": "fictional-other-operator-completion", "sealed": PEER_TAG}
    state.initialize(path, bind, binding_hash, f["c2"], sibling)  # fixture constructor only
    expected = receipt_hash or f["c3"]["receipt_sha256"]
    chosen = event or f["notice"]["event_id"]
    recent = f["cuts"][2]
    with sqlite3.connect(path) as db:
        db.executemany("INSERT INTO pending VALUES (?,?,?,?,?)", [
            (JOB, chosen, recent["committed_seq"], recent["head_sha256"], expected),
            (PEER, sha(PEER_TAG.encode()), recent["committed_seq"], recent["head_sha256"], sha(b"other sealed digest")),
        ])
    return path, binding_hash, expected, chosen


def enrolled(f, name, job, *, frontier=None):
    path = f["root"] / name
    job_path, binding, proof_digest, notice = job
    body = {"schema": PICKUP_ENROLLMENT, "scope": asdict(f["scope"]), "review": ROOT,
            "job_id": JOB, "shard": "bench", "dependency": LEAF, "layout_path": "source/layout.json",
            "layout_sha256": f["layout_pin"], "subscription_path": "host/sub.json",
            "subscription_sha256": f["sub_pin"], "inbox_path": "host/stock-inbox.sqlite",
            "jobs_path": f"host/{job_path.name}", "jobs_binding_sha256": binding,
            "frontier_path": frontier or "host/current.json", "effective_tick": TICK, "notice_id": notice,
            "pending": f["cuts"][2], "completion": f["cuts"][1], "completed_receipt_sha256": f["c2"]["receipt_sha256"],
            "evidence_receipt_sha256": proof_digest}
    return path, stamp(path, body)


async def prepare(work, label, scope, *, advance=None):
    root = work / label
    root.mkdir(mode=0o700)
    forecast = root / "forecast.sqlite"
    count = 3 if advance is None else 4
    cuts = [stage(forecast, scope, i, withdrawal=(i == 3 and advance == "withdraw"))[0] for i in range(count)]
    stock_sources, host = root / "source", root / "host"
    stock_sources.mkdir(mode=0o700)
    host.mkdir(mode=0o700)
    book = stock_sources / "press"
    book.mkdir(mode=0o700)
    writer = book / registry.WRITER
    initial, archived = stage(writer, scope, 0, archive=True)
    need(initial == cuts[0] and archived["status"] == "RESOLVED", "C0 fixture failed to archive")
    e_pin = stamp(book / registry.ENROLLMENT, {"schema": native.ENROLLMENT_SCHEMA, "scope": asdict(scope),
                "producer": OWNER, "effective_tick": TICK, "roots": [ROOT], "query": "",
                "optional_limit": 0, "byte_budget": 4096, "publications": cuts})
    layout = stock_sources / "layout.json"
    opts = ["--layout", str(layout)]
    got = await op.ok(work, "prepare", [*opts, "--book", f"bench:press:{e_pin}"], "PREPARED", write=True)
    layout_pin = got["layout_sha256"]
    chosen = [*opts, "--layout-sha256", layout_pin, "--shard", "bench"]
    previous = await prior.published(work, chosen, cuts[0])

    manifest = lambda cut: {"schema": FRONTIER, "scope": asdict(scope), "shard": "bench",
                             "layout_sha256": layout_pin, **cut, "effective_tick": TICK}
    # Separate forecast supplied these expected bytes before the actual
    # writer advances, not an output, stored job or offered packet.
    latest = manifest(cuts[-1])
    front_pin = stamp(host / "current.json", latest)
    earlier_pin = stamp(host / "earlier.json", manifest(cuts[2]))
    spec = {"schema": inbox.SUBSCRIPTION, "consumer": "typecase-reviewer", "shard": "bench",
            "layout_sha256": layout_pin, "prior_receipt_sha256": archived["receipt_sha256"]}
    subpath, notice_path = host / "sub.json", host / "stock-inbox.sqlite"
    sub_pin = stamp(subpath, spec)
    subscription = inbox.load_subscription(subpath, sub_pin)
    draft = {"root": root, "host": host, "writer": writer, "layout": layout, "layout_pin": layout_pin, "scope": scope,
             "cuts": cuts, "frontier_pin": front_pin, "earlier_pin": earlier_pin, "sub_pin": sub_pin,
             "subpath": subpath, "notice_path": notice_path}
    for i in (1, 2):
        present, known = stage(writer, scope, i, archive=True)
        need(present == cuts[i], "concrete writer differs from independent forecast")
        previous = await prior.published(work, chosen, present, previous)
        bound = source(draft)
        need(bound["status"] == "RESOLVED" and exact(bound["packet"], scope, cuts[i], i) == known,
             "separately archived proof differs from actual current stock")
        draft[f"c{i + 1}"] = known
    notice = inbox.observe(notice_path, subscription, layout, TICK)
    ent = {"schema": inbox.EVENT, "event_id": notice_id(spec, cuts[2]), "reason": "REQUIRED_EVIDENCE_CHANGED",
           "invalidated_frontier": cuts[2], "observed_effective_tick": TICK, "delivery_state": "PENDING"}
    need(notice["status"] == "INVALIDATION_QUEUED" and notice["event"] == ent, "exact C3 notice fixture missing")
    draft["notice"] = ent
    if advance:
        actual, _ = stage(writer, scope, 3, withdrawal=advance == "withdraw")
        need(actual == cuts[3], "C4 differs from independent pre-registered forecast")
        await prior.published(work, chosen, actual, previous)
    draft["job"] = make_job(draft, "state.sqlite")
    draft["enrollment"] = enrolled(draft, "enrollment.json", draft["job"])
    return draft
