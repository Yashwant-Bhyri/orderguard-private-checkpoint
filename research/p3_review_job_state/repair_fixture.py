"""Fresh fiction only: writes are producer setup, never operator observation."""
from dataclasses import asdict
from pathlib import Path

from ..decision_memory_routes import routes
from ..memory_book_shards import entrypoints, registry
from ..memory_native_tool import server as native
from ..memory_required_context import inbox
from ..memory_source_intake.intake import Enrollment, Event, Intake, Span

SCOPE = routes.Scope("fictional-instrument-library", "bell-storage", "winter-17")
PRODUCER = "fictional-herbarium-desk"
CONSUMER = "fictional-bell-reviewer"
DEPENDENCY = "bell-vibration-limit"
REVIEW = "fern-cabinet-plan"
TICK = 193
CAPS = (73, 68, 64, 49)
HOURS = (22, 18, 12, 8)
PREFIX = "Dépôt 7 — "
SUFFIX = " / recorded chime rack"


def require(condition, label):
    if not condition:
        raise RuntimeError(label)


def stamp(path, value, mode=0o644):
    path.touch(mode=mode, exist_ok=False)
    raw = routes.raw_json(value)
    path.write_bytes(raw)
    return routes.sha(raw)


def _stage(path, scope, idx, *, archive=False, superseded=False):
    dependency = f"meter-c{idx}"
    review = f"plan-c{idx}"

    def put(writer, arrival, key, kind, quote, target=None, dependencies=()):
        raw = quote.encode("utf-8")
        start = len(PREFIX.encode("utf-8"))
        event = Event(scope, PRODUCER, arrival, key, kind, PREFIX + quote + SUFFIX,
                      Span(start, start + len(raw), routes.sha(raw)),
                      target_arrival_id=target, requires=dependencies)
        require(writer.ingest(event).status == "APPLIED", f"setup refused: {arrival}")

    with Intake(path, Enrollment(scope, PRODUCER)) as writer:
        put(writer, dependency, DEPENDENCY, "source" if idx == 0 else "revision",
            f"Bell vibration limit: {CAPS[idx]} micrometers.", f"meter-c{idx-1}" if idx else None)
        if not (superseded and idx == 1):
            previous_plan = 0 if superseded and idx == 2 else idx - 1
            put(writer, review, REVIEW, "decision", f"Inspect chime within {HOURS[idx]} hours.",
                f"plan-c{previous_plan}" if idx else None, (dependency,))
        cut = writer.store.capture(scope, TICK)
        archived = writer.read_current(TICK, (REVIEW,), "", 4096, 0, archive=True) if archive else None
        return native.Frontier(cut.committed_seq, cut.head_sha256), archived


def _current(layout, scope, frontier, idx):
    envelope = entrypoints.read_shard(layout, scope.book)
    packet = envelope.get("packet")
    require(envelope["status"] == "RESOLVED" and envelope["authorizes_action"] is False
            and packet["status"] == "RESOLVED" and packet["authorizes_action"] is False
            and packet["cut"] == {**asdict(frontier), "scope": asdict(scope), "effective_tick": TICK}
            and packet["roots"] == [REVIEW] and packet["optional"] == []
            and [(doc["claim_key"], doc["arrival_id"], doc["quote"]) for doc in packet["required"]] ==
            [(DEPENDENCY, f"meter-c{idx}", f"Bell vibration limit: {CAPS[idx]} micrometers."),
             (REVIEW, f"plan-c{idx}", f"Inspect chime within {HOURS[idx]} hours.")],
            f"stock C{idx} did not produce the expected exact dependency closure")
    return packet


def prepare(root, *, variant, scope=SCOPE):
    """Prepare real archived C0, completed-proof C2, and aligned C3; no notice is ACKed."""
    require(variant in ("superseded", "changed", "reason_only"), "unknown test variant")
    superseded = variant == "superseded"
    root = Path(root).resolve()
    root.mkdir(parents=True, exist_ok=True)
    require(not any(root.iterdir()), "fixture directory must be new/empty")
    books, host = root / "books", root / "host"
    books.mkdir()
    host.mkdir(mode=0o700)
    book = books / scope.book
    book.mkdir()
    forecast = root / "frontier-forecast.sqlite"
    cuts = [_stage(forecast, scope, i, superseded=superseded)[0] for i in range(4)]
    writer = book / registry.WRITER
    enrollment = book / registry.ENROLLMENT
    publication = book / registry.PUBLICATION
    first, archived = _stage(writer, scope, 0, archive=True)
    require(first == cuts[0] and archived["status"] == "RESOLVED", "could not establish initial archive")
    enrollment_pin = stamp(enrollment, {
        "schema": native.ENROLLMENT_SCHEMA, "scope": asdict(scope), "producer": PRODUCER,
        "effective_tick": TICK, "roots": [REVIEW], "query": "", "optional_limit": 0, "byte_budget": 4096,
        "publications": [asdict(cut) for cut in cuts]})
    (book / registry.LOCK).touch(mode=0o600)
    layout_path = books / "layout.json"
    layout_pin = stamp(layout_path, registry.make_layout(books, {scope.book: (scope.book, enrollment_pin)}))
    layout = registry.load_layout(layout_path, layout_pin)
    first_pub = entrypoints.publish_shard(layout, scope.book, cuts[0], initialize=True, expected_previous_sha256=None)
    require(first_pub.status == "PUBLISHED", "fixture initial publication failed")
    sub_path, inbox_path = host / "reviewer.json", host / "reviewer.sqlite"
    sub_pin = stamp(sub_path, {"schema": inbox.SUBSCRIPTION, "consumer": CONSUMER, "shard": scope.book,
                               "layout_sha256": layout_pin, "prior_receipt_sha256": archived["receipt_sha256"]},
                    0o600)
    subscription = inbox.load_subscription(sub_path, sub_pin)
    previous = first_pub.publication_sha256
    events, packets = [], {}
    for idx in (1, 2, 3):
        cut, archived_cut = _stage(writer, scope, idx, archive=idx == 2, superseded=superseded)
        require(cut == cuts[idx], "writer frontier differs from independently forecast enrollment")
        proof = entrypoints.publish_shard(layout, scope.book, cut, initialize=False, expected_previous_sha256=previous)
        require(proof.status == "PUBLISHED", f"fixture C{idx} publication failed")
        previous = proof.publication_sha256
        if idx in (2, 3):
            packets[idx] = _current(layout, scope, cut, idx)
        if idx == 2:
            require(packets[idx] == archived_cut, "C2 receipt archive differs from aligned current proof")
        stock = inbox.verify_observation(subscription, layout_path, TICK)
        true_reason = "SUPERSEDED_REQUIRED_DEPENDENCY" if idx == 1 and superseded else "REQUIRED_EVIDENCE_CHANGED"
        require(stock == inbox.Observation(cut, TICK, true_reason), "standalone stock proof disagrees")
        # The reason-only control models an inconsistent but well-formed row
        # seeded in a fresh synthetic inbox, never an observer write.
        stored_reason = "SUPERSEDED_REQUIRED_DEPENDENCY" if idx == 1 and variant == "reason_only" else true_reason
        observed = inbox.record_observation(inbox_path, subscription, inbox.Observation(cut, TICK, stored_reason))
        expected_id = routes.sha(routes.raw_json({
            "schema": inbox.EVENT, "consumer": subscription.consumer, "shard": subscription.shard,
            "prior_receipt_sha256": subscription.prior_receipt_sha256,
            "scope_layout_sha256": subscription.layout_sha256, "frontier": asdict(cut),
        }))
        event = {"schema": inbox.EVENT, "event_id": expected_id, "reason": stored_reason,
                 "invalidated_frontier": asdict(cut), "observed_effective_tick": TICK,
                 "delivery_state": "PENDING"}
        require(observed["status"] == "INVALIDATION_QUEUED" and observed["event"] == event,
                f"expected exact pending C{idx} notice")
        events.append(event)
    require(inbox.list_events(inbox_path, subscription)["events"] == events, "setup inbox not exact")
    return {"layout_path": layout_path, "layout_sha256": layout_pin, "subscription_path": sub_path,
            "subscription_sha256": sub_pin, "inbox_path": inbox_path, "scope": scope, "shard": scope.book,
            "events": events, "c2_proof": packets[2], "c3_proof": packets[3],
            "dependency": DEPENDENCY, "review": REVIEW, "tick": TICK, "writer_path": writer,
            "publication_path": publication, "enrollment_path": enrollment}
