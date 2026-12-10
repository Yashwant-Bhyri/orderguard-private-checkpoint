"""Producer-side fictional setup. Pickup never imports this module."""
from dataclasses import asdict
from pathlib import Path
import sqlite3

from . import read
from ..decision_memory_routes import routes
from ..memory_book_shards import entrypoints, registry
from ..memory_native_tool import server as native
from ..memory_required_context import inbox
from ..memory_source_intake.intake import Enrollment, Event, Intake, Span
from ..p3_review_job_state import state

SCOPE = routes.Scope("fictional-municipal-archives", "map-drawers", "edition-29")
FOREIGN = routes.Scope("fictional-other-archives", SCOPE.book, SCOPE.generation)
REVIEW = "review-map-case"
DEP = "permitted-map-stack"
PRODUCER = "fictional-map-preservation"
CONSUMER = "fictional-conservation-desk"
TICK = 228
JOB = "fixture-drawer-review"
SIBLING = "internal-sibling-map-review"
VALUES = (71, 66, 54, 54)
INTERVALS = (19, 15, 10, 10)
PREFIX = "Réserve β / "
SUFFIX = " — fictional conservator record"


def require(ok, reason):
    if not ok:
        raise AssertionError(reason)


def stamp(path, data, mode=0o644):
    path.touch(mode=mode, exist_ok=False)
    path.write_bytes(routes.raw_json(data))
    return routes.sha(path.read_bytes())


def texts(idx, withdrawn=False):
    return (("Map stack limit explicitly withdrawn." if idx == 3 and withdrawn else
             f"Map stack limit: {VALUES[idx]} sheets."),
            f"Inspect map drawers within {INTERVALS[idx]} hours.")


def append(path, scope, idx, *, archive=False, withdrawn=False):
    dep, review = f"limit-{idx}", f"round-{idx}"
    leaf, root = texts(idx, withdrawn)

    def put(store, arrival, key, kind, quote, target=None, dependencies=()):
        raw = quote.encode()
        start = len(PREFIX.encode())
        result = store.ingest(Event(scope, PRODUCER, arrival, key, kind, PREFIX + quote + SUFFIX,
                                    Span(start, start + len(raw), routes.sha(raw)),
                                    target_arrival_id=target, requires=dependencies))
        require(result.status == "APPLIED", f"fixture append refused: {arrival}")

    with Intake(path, Enrollment(scope, PRODUCER)) as writer:
        if idx == 3 and withdrawn:
            put(writer, dep, DEP, "withdrawal", leaf, "limit-2")
        else:
            put(writer, dep, DEP, "source" if idx == 0 else "revision", leaf,
                f"limit-{idx-1}" if idx else None)
            put(writer, review, REVIEW, "decision", root, f"round-{idx-1}" if idx else None, (dep,))
        cut = writer.store.capture(scope, TICK)
        packet = writer.read_current(TICK, (REVIEW,), "", 4096, 0, archive=True) if archive else None
    return native.Frontier(cut.committed_seq, cut.head_sha256), packet


def standalone_current(layout, scope, cut, idx):
    envelope = entrypoints.read_shard(layout, scope.book)
    proof = envelope["packet"]
    require(envelope["status"] == "RESOLVED" and proof["cut"] == {
            **asdict(cut), "scope": asdict(scope), "effective_tick": TICK}, "wrong stock cut")
    require(proof["roots"] == [REVIEW] and proof["optional"] == [] and
            [(d["claim_key"], d["arrival_id"], d["quote"]) for d in proof["required"]] ==
            [(DEP, f"limit-{idx}", texts(idx)[0]), (REVIEW, f"round-{idx}", texts(idx)[1])],
            "wrong exact enrolled closure")
    for row, quote in zip(proof["required"], texts(idx), strict=True):
        source = (PREFIX + quote + SUFFIX).encode()
        require(source[row["start"]:row["end"]] == quote.encode()
                and row["source_sha256"] == routes.sha(source) and row["span_sha256"] == routes.sha(quote.encode()),
                "fixture quote offsets/digests do not match original bytes")
    return proof


def memory(root, scope, *, later=None):
    root.mkdir(parents=True)
    books = root / "books"
    book = books / scope.book
    book.mkdir(parents=True)
    host = root / "host"
    host.mkdir(mode=0o700)
    forecast = root / "independent-writer.sqlite"
    withdrawn = later == "withdrawn"
    frozen = [append(forecast, scope, i, withdrawn=withdrawn)[0] for i in range(4)]
    writer, definition, publication = [book / n for n in
                                      (registry.WRITER, registry.ENROLLMENT, registry.PUBLICATION)]
    first, archived = append(writer, scope, 0, archive=True)
    require(first == frozen[0], "initial cut != independent writer")
    enrollment_sha = stamp(definition, {"schema": native.ENROLLMENT_SCHEMA, "scope": asdict(scope),
         "producer": PRODUCER, "effective_tick": TICK, "roots": [REVIEW], "query": "",
         "optional_limit": 0, "byte_budget": 4096, "publications": [asdict(c) for c in frozen]})
    (book / registry.LOCK).touch(mode=0o600)
    layout_path = books / "layout.json"
    layout_sha = stamp(layout_path, registry.make_layout(books, {scope.book: (scope.book, enrollment_sha)}))
    layout = registry.load_layout(layout_path, layout_sha)
    previous = entrypoints.publish_shard(layout, scope.book, first, initialize=True,
                                         expected_previous_sha256=None)
    require(previous.status == "PUBLISHED", "initial publication failed")
    subpath, notice = host / "registration.json", host / "pending.sqlite"
    sub_sha = stamp(subpath, {"schema": inbox.SUBSCRIPTION, "consumer": CONSUMER, "shard": scope.book,
                  "layout_sha256": layout_sha, "prior_receipt_sha256": archived["receipt_sha256"]}, 0o600)
    subscription = inbox.load_subscription(subpath, sub_sha)
    packets, notices = {}, {}
    for idx in (1, 2, 3) if later else (1, 2):
        cut, archived_cut = append(writer, scope, idx, archive=idx == 2, withdrawn=withdrawn)
        require(cut == frozen[idx], "actual cut != independently forecast cut")
        previous = entrypoints.publish_shard(layout, scope.book, cut, initialize=False,
                                             expected_previous_sha256=previous.publication_sha256)
        require(previous.status == "PUBLISHED", "fixture publication failed")
        if not (withdrawn and idx == 3):
            packets[idx] = standalone_current(layout, scope, cut, idx)
        else:
            require(entrypoints.read_shard(layout, scope.book)["status"] == "REQUIRED_UNAVAILABLE",
                    "withdrawal did not remove complete proof")
        if idx == 2:
            require(archived_cut == packets[idx], "no exact C3 archived control")
        if idx <= 2:
            item = inbox.observe(notice, subscription, layout_path, TICK)
            require(item["status"] == "INVALIDATION_QUEUED", "notice setup failed")
            notices[idx] = item["event"]
    with native.ReadOnlyStore(writer) as stock:
        require(stock.reopen(scope, packets[2]["receipt_sha256"]) == packets[2],
                "genuine C3 historical archive must remain readable in every setup")
    stored = inbox.list_events(notice, subscription)["events"]
    require(stored == list(notices.values()), "fixture inventory mismatch")
    frontier = {"schema": read.FRONTIER, "scope": asdict(scope), "shard": scope.book,
                "layout_sha256": layout_sha, **asdict(frozen[3 if later else 2]), "effective_tick": TICK}
    return dict(frozen=frozen, packets=packets, notices=notices, frontier=frontier,
                writer=writer, publication=publication, layout_path=layout_path, layout_sha=layout_sha,
                subpath=subpath, sub_sha=sub_sha, notice=notice, stored=stored)


def prepare(root, *, later=None, case="exact"):
    root = Path(root).resolve()
    f = memory(root / "memory", SCOPE, later=later)
    historical, pending_proof = f["packets"][1], f["packets"][2]
    c2, c3 = f["frozen"][1:3]
    expected = pending_proof["receipt_sha256"]
    if case in ("foreign_receipt", "foreign_job"):
        foreign = memory(root / "foreign", FOREIGN)["packets"][2]
        require(foreign["receipt_sha256"] != expected
                and foreign["cut"]["committed_seq"] == pending_proof["cut"]["committed_seq"]
                and [x["quote"] for x in foreign["required"]] == [x["quote"] for x in pending_proof["required"]],
                "foreign control must look the same at the same sequence")
        if case == "foreign_receipt":
            expected = foreign["receipt_sha256"]
    notice_id = f["notices"][2]["event_id"]
    if case == "wrong_notice":
        notice_id = routes.sha(b"fictional wrong registered notice")
    jobs = root / "jobs.sqlite"
    storage_pin = {"job_id": JOB, "sibling_id": SIBLING,
                   "completed_receipt_sha256": historical["receipt_sha256"]}
    jobs_sha = state.digest(storage_pin)
    state.initialize(jobs, storage_pin, jobs_sha, historical, {"fixture_marker": SIBLING})
    with sqlite3.connect(jobs) as db:
        db.execute("INSERT INTO pending VALUES (?,?,?,?,?)",
                   (JOB, notice_id, c3.committed_seq, c3.head_sha256, expected))
        db.execute("INSERT INTO pending VALUES (?,?,?,?,?)",
                   (SIBLING, routes.sha(b"sibling-notice"), c3.committed_seq, c3.head_sha256,
                    routes.sha(b"sibling-receipt")))
        if case == "row_mismatch":
            db.execute("UPDATE pending SET receipt=? WHERE job=?",
                       (routes.sha(b"row differs from enrollment"), JOB))
    if case == "current_oracle_stale":
        # Genuine independent C3 record from before the real source advanced to C4.
        f["frontier"] = {**f["frontier"], **asdict(c3)}
    record = root / "frontier.json"
    frontier_sha = stamp(record, f["frontier"])
    if case == "missing_frontier":
        record.unlink()
    elif case == "untrusted_frontier":
        record.write_bytes(record.read_bytes() + b"\n")
    elif case == "wrong_frontier_scope":
        frontier = {**f["frontier"], "scope": asdict(FOREIGN)}
        record.unlink()
        frontier_sha = stamp(record, frontier)
    if case == "unreadable_source":
        # A directory in the enrolled writer role is not an openable source.
        f["writer"].rename(f["writer"].with_suffix(".offline"))
        f["writer"].mkdir()
    manifest = {"schema": read.ENROLLMENT, "scope": asdict(SCOPE), "shard": SCOPE.book, "review": REVIEW,
                "dependency": DEP, "job_id": JOB, "effective_tick": TICK, "notice_id": notice_id,
                "pending": asdict(c3), "completion": asdict(c2),
                "completed_receipt_sha256": historical["receipt_sha256"],
                "evidence_receipt_sha256": expected, "jobs_binding_sha256": jobs_sha,
                "layout_sha256": f["layout_sha"], "subscription_sha256": f["sub_sha"],
                "layout_path": str(f["layout_path"].relative_to(root)),
                "subscription_path": str(f["subpath"].relative_to(root)),
                "inbox_path": str(f["notice"].relative_to(root)),
                "jobs_path": jobs.name, "frontier_path": record.name}
    enroll = root / "enrollment.json"
    enroll_sha = stamp(enroll, manifest)
    return f | dict(root=root, jobs=jobs, manifest=manifest, enrollment=enroll, enrollment_sha=enroll_sha,
                    frontier_sha=frontier_sha, historical=historical, pending_proof=pending_proof)
