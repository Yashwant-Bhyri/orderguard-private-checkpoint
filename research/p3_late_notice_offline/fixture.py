"""Author-only fixture setup for the late-notice offline operator view.

All writer, publisher, notice recorder and ACK activity here is fixture setup.
The display must not import this module or issue any of these operations.
"""
from dataclasses import asdict
from pathlib import Path

from ..decision_memory_routes import routes
from ..memory_book_shards import entrypoints, registry
from ..memory_native_tool import server as native
from ..memory_required_context import inbox
from ..memory_source_intake.intake import Enrollment, Event, Intake, Span

SCOPE = routes.Scope("fictional-museum", "light-meter", "exhibit-4")
PRODUCER = "fictional-light-curator"
CONSUMER = "fictional-gallery-reader"
TICK = 71
KEY = "gallery-lux"
ROOTS = (KEY,)
ROWS = (
    ("reading-zero", "Gallery illuminance: 61 lux."),
    ("reading-one", "Gallery illuminance: 53 lux."),
    ("reading-two", "Gallery illuminance: 47 lux."),
    ("reading-three", "Gallery illuminance: 39 lux."),
)
PREFIX = "Réserve nord — "
SUFFIX = " // notebook footer"


def require(condition, message):
    if not condition:
        raise RuntimeError(message)


def _stamp(path, value, *, private=False):
    mode = 0o600 if private else 0o644
    path.touch(mode=mode, exist_ok=False)
    wire = routes.raw_json(value)
    path.write_bytes(wire)
    return routes.sha(wire)


def _span(quote):
    start = len(PREFIX.encode("utf-8"))
    raw = quote.encode("utf-8")
    return Span(start, start + len(raw), routes.sha(raw))


def _append(db, scope, idx, *, archive=False):
    arrival, quote = ROWS[idx]
    with Intake(db, Enrollment(scope, PRODUCER)) as intake:
        event = Event(scope, PRODUCER, arrival, KEY, "revision" if idx else "source",
                      PREFIX + quote + SUFFIX, _span(quote),
                      target_arrival_id=None if idx == 0 else ROWS[idx - 1][0])
        require(intake.ingest(event).status == "APPLIED", "source revision was not committed")
        cut = intake.store.capture(scope, TICK)
        archived = intake.read_current(TICK, ROOTS, "", 4096, 0, archive=True) if archive else None
        return native.Frontier(cut.committed_seq, cut.head_sha256), archived


def _publish(layout, shard, frontier, previous=None):
    result = entrypoints.publish_shard(layout, shard, frontier,
                                       initialize=previous is None,
                                       expected_previous_sha256=previous)
    require(result.status == "PUBLISHED" and result.publication_sha256, "fixture publication failed")
    return result.publication_sha256


def _notice_id(subscription, frontier):
    return routes.sha(routes.raw_json({
        "schema": inbox.EVENT, "consumer": subscription.consumer,
        "shard": subscription.shard, "prior_receipt_sha256": subscription.prior_receipt_sha256,
        "scope_layout_sha256": subscription.layout_sha256, "frontier": asdict(frontier),
    }))


def prepare(root, *, scope=SCOPE):
    """Hand the runner complete fresh fixture paths and exact frozen source expectations."""
    root = Path(root).resolve()
    root.mkdir(parents=True, exist_ok=True)
    require(not any(root.iterdir()), "fixture root must be new and empty")
    book_root, private = root / "books", root / "host"
    book_root.mkdir()
    private.mkdir(mode=0o700)
    book = book_root / scope.book
    book.mkdir()
    forecast = root / "source-forecast.sqlite"
    enrolled_cuts = tuple(_append(forecast, scope, idx)[0] for idx in range(3))
    writer_path = book / registry.WRITER
    publication_path = book / registry.PUBLICATION
    enrollment_path = book / registry.ENROLLMENT
    first, archived = _append(writer_path, scope, 0, archive=True)
    require(first == enrolled_cuts[0] and archived["status"] == "RESOLVED", "bad baseline archive")
    enrollment_hash = _stamp(enrollment_path, {
        "schema": native.ENROLLMENT_SCHEMA, "scope": asdict(scope), "producer": PRODUCER,
        "effective_tick": TICK, "roots": list(ROOTS), "query": "", "optional_limit": 0, "byte_budget": 4096,
        "publications": [asdict(cut) for cut in enrolled_cuts],
    })
    (book / registry.LOCK).touch(mode=0o600)
    layout_path = book_root / "layout.json"
    layout_hash = _stamp(layout_path, registry.make_layout(book_root, {scope.book: (scope.book, enrollment_hash)}))
    layout = registry.load_layout(layout_path, layout_hash)
    previous = _publish(layout, scope.book, first)
    subscription_path, inbox_path = private / "reader.json", private / "reader.sqlite"
    subscription_hash = _stamp(subscription_path, {
        "schema": inbox.SUBSCRIPTION, "consumer": CONSUMER, "shard": scope.book,
        "layout_sha256": layout_hash, "prior_receipt_sha256": archived["receipt_sha256"],
    }, private=True)
    subscription = inbox.load_subscription(subscription_path, subscription_hash)
    events = []
    for i in (1, 2):
        frontier, _ = _append(writer_path, scope, i)
        require(frontier == enrolled_cuts[i], "fixture cut does not match enrolled frozen cut")
        previous = _publish(layout, scope.book, frontier, previous)
        read = inbox.observe(inbox_path, subscription, layout_path, TICK)
        require(read["status"] == "INVALIDATION_QUEUED", "could not seed independently verified notice")
        event = read["event"]
        require(event == {"schema": inbox.EVENT, "event_id": _notice_id(subscription, frontier),
                          "reason": "REQUIRED_EVIDENCE_CHANGED", "invalidated_frontier": asdict(frontier),
                          "observed_effective_tick": TICK, "delivery_state": "PENDING"},
                "seeded event differs from expected scoped notice")
        events.append(event)
    acked = inbox.acknowledge(inbox_path, subscription, events[1]["event_id"])
    expected_new = {**events[1], "delivery_state": "ACKNOWLEDGED"}
    require(acked["status"] == "INVALIDATION_ACKNOWLEDGED" and acked["event"] == expected_new,
            "fixture did not initialize the newer exact ID as acknowledged")
    require(inbox.list_events(inbox_path, subscription)["events"] == [events[0], expected_new],
            "fixture notice states are not exactly older-pending/newer-acknowledged")

    quote = ROWS[2][1]
    source = (PREFIX + quote + SUFFIX).encode("utf-8")
    source_span = _span(quote)
    require(source[source_span.start:source_span.end] == quote.encode("utf-8"), "wrong frozen source bytes")
    current = entrypoints.read_shard(layout, scope.book)
    packet = current["packet"]
    require(current["status"] == "RESOLVED" and current["authorizes_action"] is False
            and packet["cut"]["scope"] == asdict(scope)
            and packet["cut"]["committed_seq"] == enrolled_cuts[2].committed_seq
            and packet["cut"]["head_sha256"] == enrolled_cuts[2].head_sha256
            and packet["cut"]["effective_tick"] == TICK and len(packet["required"]) == 1,
            "C2 is not a stock resolved scoped current read")
    evidence = packet["required"][0]
    require(evidence["arrival_id"] == ROWS[2][0] and evidence["quote"] == quote
            and evidence["source_sha256"] == routes.sha(source)
            and (evidence["start"], evidence["end"], evidence["span_sha256"])
            == (source_span.start, source_span.end, source_span.sha256),
            "stock read returned the wrong exact source occurrence")
    return {"layout_path": layout_path, "layout_sha256": layout_hash,
            "subscription_path": subscription_path, "subscription_sha256": subscription_hash,
            "inbox_path": inbox_path, "scope": scope, "shard": scope.book, "old": events[0], "new": expected_new,
            "quote": quote, "source": source, "span": source_span, "evidence": evidence,
            "publication_path": publication_path, "writer_path": writer_path, "enrollment_path": enrollment_path}


def advance_without_publication(fixture):
    """Administrative fault setup strictly outside the operator path."""
    scope = fixture["scope"]
    cut, _ = _append(fixture["writer_path"], scope, 3)
    require(cut.committed_seq == fixture["new"]["invalidated_frontier"]["committed_seq"] + 1,
            "lag control did not advance exactly once")
    layout = registry.load_layout(fixture["layout_path"], fixture["layout_sha256"])
    current = entrypoints.read_shard(layout, fixture["shard"])
    require(current["status"] == "PUBLICATION_LAG" and current["packet"] is None,
            "lag control still has available current evidence")
    return current["status"]
