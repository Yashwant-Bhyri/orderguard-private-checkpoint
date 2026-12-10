"""Author-only setup and frozen oracle for the offline two-source review.

Writers, publication, notice creation and ACK here are fixture setup. The
operator does not import this module. The designated reviewer uses other data.
"""
from dataclasses import asdict
from pathlib import Path
import json

from ..decision_memory_routes import routes
from ..memory_book_shards import entrypoints, registry
from ..memory_native_tool import server as native
from ..memory_required_context import inbox
from ..memory_source_intake.intake import Enrollment, Event, Intake, Span

SCOPE = routes.Scope("fictional-observatory", "dome-review", "cycle-8")
ROOT_KEY = "dome-opening-review"
LEAF_KEY = "wind-station-limit"
DECOY_KEY = "simulator-wind-limit"
PRODUCER = "fictional-observatory-records"
CONSUMER = "fictional-night-duty"
TICK = 81
BODY = {
    "station-zero": ("Météo / field log — ", "Wind limit: 18 knots.", " / station appendix"),
    "review-zero": ("Réunion / signed minutes — ", "Dome review: keep a 20-minute window.", " / review appendix"),
    "station-one": ("Météo / corrected field log — ", "Wind limit: 16 knots.", " / station appendix"),
    "review-one": ("Réunion / amended minutes — ", "Dome review: keep a 15-minute window.", " / review appendix"),
    "station-two": ("Météo / replacement field log — ", "Wind limit: 12 knots.", " / station appendix"),
    "review-two": ("Réunion / latest minutes — ", "Dome review: keep a 10-minute window.", " / review appendix"),
    "review-three": ("Réunion / later minutes — ", "Dome review: use a 5-minute window.", " / review appendix"),
    "station-withdrawn": ("Météo / suspension — ", "Station calibration withdrawn.", " / station appendix"),
    "simulator-lookalike": ("Météo / training simulator — ", "Wind limit: 16 knots.", " / no real station measurement"),
}


def require(condition, message):
    if not condition:
        raise RuntimeError(message)


def frozen(arrival):
    prefix, quote, suffix = BODY[arrival]
    body = (prefix + quote + suffix).encode("utf-8")
    fragment = quote.encode("utf-8")
    start = len(prefix.encode("utf-8"))
    return body, {"arrival_id": arrival, "source_sha256": routes.sha(body), "start": start,
                  "end": start + len(fragment), "span_sha256": routes.sha(fragment), "quote": quote}


def _stamp(path, value, *, private=False):
    path.touch(mode=0o600 if private else 0o644, exist_ok=False)
    wire = routes.raw_json(value)
    path.write_bytes(wire)
    return routes.sha(wire)


def _stage(db, scope, stage, *, missing=False, archive=False):
    def put(intake, arrival, key, kind, *, prior=None, requires=()):
        body, expected = frozen(arrival)
        span = Span(expected["start"], expected["end"], expected["span_sha256"])
        event = Event(scope, PRODUCER, arrival, key, kind, body.decode("utf-8"), span,
                      target_arrival_id=prior, requires=requires)
        require(intake.ingest(event).status == "APPLIED", f"fictional setup refused {arrival}")

    with Intake(db, Enrollment(scope, PRODUCER)) as intake:
        if stage == 0:
            put(intake, "station-zero", LEAF_KEY, "source")
            put(intake, "review-zero", ROOT_KEY, "decision", requires=("station-zero",))
        elif stage == 1:
            put(intake, "station-one", LEAF_KEY, "revision", prior="station-zero")
            put(intake, "review-one", ROOT_KEY, "decision", prior="review-zero", requires=("station-one",))
        elif stage == 3 and not missing:
            put(intake, "review-three", ROOT_KEY, "decision", prior="review-two", requires=("station-two",))
        elif missing:
            put(intake, "station-withdrawn", LEAF_KEY, "withdrawal", prior="station-one")
            put(intake, "simulator-lookalike", DECOY_KEY, "source")
        else:
            put(intake, "station-two", LEAF_KEY, "revision", prior="station-one")
            put(intake, "review-two", ROOT_KEY, "decision", prior="review-one", requires=("station-two",))

        cut = intake.store.capture(scope, TICK)
        receipt = (intake.read_current(TICK, (ROOT_KEY,), "", 4096, 0, archive=True) if archive else None)
        return native.Frontier(cut.committed_seq, cut.head_sha256), receipt


def _publish(layout, shard, frontier, previous=None):
    result = entrypoints.publish_shard(layout, shard, frontier, initialize=previous is None,
                                       expected_previous_sha256=previous)
    require(result.status == "PUBLISHED" and result.publication_sha256, "fixture publication failed")
    return result.publication_sha256


def _notice_id(subscription, frontier):
    return routes.sha(routes.raw_json({
        "schema": inbox.EVENT, "consumer": subscription.consumer, "shard": subscription.shard,
        "prior_receipt_sha256": subscription.prior_receipt_sha256,
        "scope_layout_sha256": subscription.layout_sha256, "frontier": asdict(frontier),
    }))


def _check_active(writer, scope, enrollment, publication, frontier, *, missing):
    """Read-only setup witness: aligned publication, active root and exact dependency edge."""
    require(native.load_publication(publication, enrollment) == frontier, "publication not aligned")
    with native.ReadOnlyStore(writer) as store, store._transaction():
        require(store._last(scope) == (frontier.committed_seq, frontier.head_sha256),
                "writer not aligned")
        rows = store._prefix(routes.Cut(scope, frontier.committed_seq, TICK, frontier.head_sha256))
        heads = store._heads(rows, TICK)
        root, = heads[ROOT_KEY]
        leaf, = heads[LEAF_KEY]
        root_id = "review-one" if missing else "review-two"
        leaf_id = "station-withdrawn" if missing else "station-two"
        _, root_span = frozen(root_id)
        root_evidence = store._evidence(root)
        require(all(root_evidence[k] == v for k, v in root_span.items()), "active root unreadable")
        require(leaf["arrival_id"] == leaf_id, "wrong active leaf head")
        leaf_kind = routes._projection(leaf).kind
        refs = json.loads(root["deps"])
        expected_ref = "station-one" if missing else "station-two"
        require(len(refs) == 1 and next(row for row in rows if row["seq"] == refs[0])["arrival_id"] == expected_ref,
                "root's required leaf reference not exact")
        require(leaf_kind == ("withdrawal" if missing else "revision"), "wrong active leaf kind")
        if missing:
            lookalike, = heads[DECOY_KEY]
            lookalike_ev = store._evidence(lookalike)
            require(lookalike_ev["quote"] == BODY["station-one"][1]
                    and lookalike_ev["arrival_id"] == "simulator-lookalike"
                    and lookalike_ev["source_sha256"] != frozen("station-one")[1]["source_sha256"]
                    and lookalike["seq"] not in refs, "lookalike was not distinct from dependency")
        return {"arrival_id": root_id, "seq": root["seq"], "required_arrival_id": expected_ref,
                "active_leaf_head": leaf_id, "active_leaf_kind": leaf_kind,
                "lookalike_present": missing, "publication_aligned": True, "root_exact_span_readable": True}


def prepare(root, *, missing=False, scope=SCOPE):
    """Prepare a fresh positive or aligned withdrawn-leaf fictional book."""
    root = Path(root).resolve()
    root.mkdir(parents=True, exist_ok=True)
    require(not any(root.iterdir()), "fixture root must be new and empty")
    book_root, private = root / "books", root / "host"
    book_root.mkdir()
    private.mkdir(mode=0o700)
    book = book_root / scope.book
    book.mkdir()

    forecast = root / "source-forecast.sqlite"
    cuts = tuple(_stage(forecast, scope, n, missing=missing)[0] for n in range(3))
    writer = book / registry.WRITER
    publication = book / registry.PUBLICATION
    enrollment_path = book / registry.ENROLLMENT
    first, archived = _stage(writer, scope, 0, missing=missing, archive=True)
    require(first == cuts[0] and archived["status"] == "RESOLVED"
            and {row["arrival_id"] for row in archived["required"]} == {"station-zero", "review-zero"},
            "bad archived review baseline")

    enroll_pin = _stamp(enrollment_path, {
        "schema": native.ENROLLMENT_SCHEMA, "scope": asdict(scope), "producer": PRODUCER,
        "effective_tick": TICK, "roots": [ROOT_KEY], "query": "", "optional_limit": 0, "byte_budget": 4096,
        "publications": [asdict(cut) for cut in cuts],
    })
    (book / registry.LOCK).touch(mode=0o600)
    layout_path = book_root / "layout.json"
    layout_pin = _stamp(layout_path, registry.make_layout(book_root, {scope.book: (scope.book, enroll_pin)}))
    layout = registry.load_layout(layout_path, layout_pin)
    previous = _publish(layout, scope.book, first)
    subscription_path, inbox_path = private / "reader.json", private / "reader.sqlite"
    sub_pin = _stamp(subscription_path, {
        "schema": inbox.SUBSCRIPTION, "consumer": CONSUMER, "shard": scope.book,
        "layout_sha256": layout_pin, "prior_receipt_sha256": archived["receipt_sha256"],
    }, private=True)
    subscription = inbox.load_subscription(subscription_path, sub_pin)

    events = []
    for i in (1, 2):
        frontier, _ = _stage(writer, scope, i, missing=missing)
        require(frontier == cuts[i], "fixture frontier not independently enrolled")
        previous = _publish(layout, scope.book, frontier, previous)
        read = inbox.observe(inbox_path, subscription, layout_path, TICK)
        expect_reason = "WITHDRAWN_REQUIRED_CLAIM" if i == 2 and missing else "REQUIRED_EVIDENCE_CHANGED"
        expected = {"schema": inbox.EVENT, "event_id": _notice_id(subscription, frontier),
                    "reason": expect_reason, "invalidated_frontier": asdict(frontier),
                    "observed_effective_tick": TICK, "delivery_state": "PENDING"}
        require(read.get("status") == "INVALIDATION_QUEUED" and read.get("event") == expected,
                f"could not seed expected enrolled notice: {read}")
        events.append(expected)
    latest = {**events[1], "delivery_state": "ACKNOWLEDGED"}
    ack = inbox.acknowledge(inbox_path, subscription, latest["event_id"])
    require(ack["status"] == "INVALIDATION_ACKNOWLEDGED" and ack["event"] == latest
            and inbox.list_events(inbox_path, subscription)["events"] == [events[0], latest],
            "fixture inbox states are not C1 pending/C2 acknowledged")

    binding = registry.resolve(layout, scope.book)
    witness = _check_active(writer, scope, binding.enrollment, publication, cuts[2], missing=missing)
    current = entrypoints.read_shard(layout, scope.book)
    status = "REQUIRED_UNAVAILABLE" if missing else "RESOLVED"
    reason = "WITHDRAWN_REQUIRED_CLAIM" if missing else None
    packet = current["packet"]
    require(current["status"] == status and current["authorizes_action"] is False
            and packet["status"] == status and packet["authorizes_action"] is False
            and packet["cut"] == {**asdict(cuts[2]), "scope": asdict(scope), "effective_tick": TICK}
            and packet["roots"] == [ROOT_KEY] and packet["optional"] == [] and packet.get("reason") == reason,
            "current stock status or cut differs from fixture expectations")

    sources = {}
    expected_spans = {}
    for key, arrival in [(ROOT_KEY, "review-one" if missing else "review-two"),
                         (LEAF_KEY, "station-one" if missing else "station-two")]:
        sources[key], expected_spans[key] = frozen(arrival)
    if missing:
        require(packet["required"] == [], "stock returned a partial result")
    else:
        required = {row["claim_key"]: row for row in packet["required"]}
        require(len(packet["required"]) == len(required) == 2 and set(required) == set(expected_spans)
                and all(all(required[k][f] == v for f, v in span.items())
                        for k, span in expected_spans.items())
                and len({row["source_sha256"] for row in packet["required"]}) == 2,
                "proof is not the exact two-source fixture closure")
    return {"layout_path": layout_path, "layout_sha256": layout_pin, "subscription_path": subscription_path,
            "subscription_sha256": sub_pin, "inbox_path": inbox_path, "scope": scope, "shard": scope.book,
            "old": events[0], "new": latest, "publication_path": publication, "writer_path": writer,
            "enrollment_path": enrollment_path, "root_key": ROOT_KEY, "leaf_key": LEAF_KEY,
            "stock_status": status, "stock_reason": reason, "sources": sources, "expected_spans": expected_spans,
            "root_readable": witness["root_exact_span_readable"], "lookalike_present": witness["lookalike_present"],
            "root_witness": witness}


def advance_without_publication(fixture):
    """C3 producer-only setup for the stale-stock-read control."""
    require(fixture["stock_status"] == "RESOLVED", "stale control requires the positive fixture")
    scope = fixture["scope"]
    advanced, _ = _stage(fixture["writer_path"], scope, 3)
    current_cut = native.Frontier(**fixture["new"]["invalidated_frontier"])
    require(advanced.committed_seq == current_cut.committed_seq + 1
            and advanced.head_sha256 != current_cut.head_sha256, "writer did not advance exactly once")
    layout = registry.load_layout(fixture["layout_path"], fixture["layout_sha256"])
    binding = registry.resolve(layout, fixture["shard"])
    require(native.load_publication(fixture["publication_path"], binding.enrollment) == current_cut,
            "publication unexpectedly advanced")
    result = entrypoints.read_shard(layout, fixture["shard"])
    require(result["status"] == "PUBLICATION_LAG" and result["packet"] is None,
            "stale control returned verified evidence")
    subscription = inbox.load_subscription(fixture["subscription_path"], fixture["subscription_sha256"])
    require(inbox.list_events(fixture["inbox_path"], subscription)["events"] == [fixture["old"], fixture["new"]],
            "producer-only advance changed notices")
    return {"status": result["status"], "writer_frontier": asdict(advanced),
            "publication_frontier": asdict(current_cut)}
