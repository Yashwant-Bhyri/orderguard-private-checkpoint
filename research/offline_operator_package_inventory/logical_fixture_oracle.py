"""Expected-side pins for the two historical synthetic gauge books.

This models only the exact two-claim, four-phase logical fixture. It performs
no reads, writes, enrollment, identity measurements, or candidate observation.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass
from hashlib import sha256
import json


OWNER = "fixture-terrarium-keeper"
ROOT = "tap-calibration-review"
FLOW = "water-flow-reading"
TICK = 507
ZERO = "0" * 64
VOLUMES = ("30 L", "18 L", "12 L", "08 L")


def wire(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True,
                      separators=(",", ":"), allow_nan=False).encode("utf-8")


def digest(raw):
    return sha256(raw).hexdigest()


@dataclass(frozen=True)
class Scope:
    tenant: str
    book: str
    generation: str


SCOPES = {
    label: Scope("fictional-terrarium-lab", "gauge-" + label, "glass16")
    for label in ("complete", "lag")
}


@dataclass(frozen=True)
class Ref:
    scope: Scope
    seq: int


@dataclass(frozen=True)
class Event:
    scope: Scope
    arrival: str
    claim: str
    kind: str
    body: bytes
    start: int
    end: int
    quote: bytes
    supersedes: Ref | None
    requires: tuple[Ref, ...]


@dataclass(frozen=True)
class CutPins:
    committed_seq: int
    head_sha256: str
    packet: bytes
    receipt_sha256: str
    full_packet_sha256: str


def input_events(label):
    scope = SCOPES[label]
    events = []
    for phase, volume in enumerate(VOLUMES):
        flow_seq, root_seq = phase * 2 + 1, phase * 2 + 2
        events.extend((
            Event(scope, f"flow{phase}", FLOW, "revision" if phase else "source",
                  f"🪴 Flow: {volume}. {scope.book}-log-{phase}".encode("utf-8"),
                  11, 15, volume.encode("utf-8"),
                  Ref(scope, flow_seq - 2) if phase else None, ()),
            Event(scope, f"root{phase}", ROOT, "decision",
                  f"§ Plan: calibrate north tap. {scope.book}-worksheet-{phase}".encode("utf-8"),
                  9, 28, b"calibrate north tap",
                  Ref(scope, root_seq - 2) if phase else None, (Ref(scope, flow_seq),)),
        ))
    return tuple(events)


def _logical(scope, events):
    if scope not in SCOPES.values() or type(events) is not tuple or len(events) != 8:
        raise ValueError("not the enrolled logical vector shape")
    scope_dict = asdict(scope)
    scope_text = wire(scope_dict).decode("utf-8")
    previous = ZERO
    last_flow = None
    pins = []
    for seq, event in enumerate(events, 1):
        phase, side = divmod(seq - 1, 2)
        is_root = bool(side)
        expected_arrival = f"{'root' if is_root else 'flow'}{phase}"
        expected_claim = ROOT if is_root else FLOW
        expected_kind = "decision" if is_root else "revision" if phase else "source"
        expected_parent = Ref(scope, seq - 2) if phase else None
        expected_refs = (Ref(scope, seq - 1),) if is_root else ()
        expected_span = (9, 28, b"calibrate north tap") if is_root else (11, 15, VOLUMES[phase].encode())
        if (type(event) is not Event or event.scope != scope or event.arrival != expected_arrival
                or event.claim != expected_claim or event.kind != expected_kind
                or event.supersedes != expected_parent or event.requires != expected_refs
                or type(event.body) is not bytes or not 0 < len(event.body) <= 4096
                or type(event.start) is not int or type(event.end) is not int or type(event.quote) is not bytes
                or (event.start, event.end, event.quote) != expected_span
                or event.body[event.start:event.end] != event.quote):
            raise ValueError("bad logical event, scope, dependency, or span")
        event.body.decode("utf-8")
        span_hash, body_hash = digest(event.quote), digest(event.body)
        projection = {"producer": OWNER, "kind": event.kind, "start": event.start,
                      "end": event.end, "span_sha256": span_hash}
        meta = {"arrival_id": event.arrival, "claim_key": event.claim,
                "effective_from": 0, "effective_until": None,
                "supersedes": expected_parent.seq if expected_parent else None,
                "requires": [ref.seq for ref in expected_refs],
                "body_sha256": body_hash, "projection": projection}
        previous = digest(wire([scope_text, seq, previous, digest(wire(meta))]))
        evidence = {"seq": seq, "claim_key": event.claim, "source_sha256": body_hash,
                    "start": event.start, "end": event.end, "quote": event.quote.decode("utf-8"),
                    "span_sha256": span_hash, "arrival_id": event.arrival,
                    "producer": OWNER, "kind": event.kind}
        if not is_root:
            last_flow = evidence
            continue
        packet = {"schema": "orderguard.decision-memory.route/v1", "status": "RESOLVED",
                  "authorizes_action": False, "roots": [ROOT],
                  "required": [last_flow, evidence], "optional": [], "optional_truncated": False,
                  "cut": {"scope": scope_dict, "committed_seq": seq,
                          "head_sha256": previous, "effective_tick": TICK}}
        receipt_hash = digest(wire(packet))
        raw = wire({**packet, "receipt_sha256": receipt_hash})
        pins.append(CutPins(seq, previous, raw, receipt_hash, digest(raw)))
    return tuple(pins)


def fixture_pins(label):
    """Return C1-C4 raw logical projections; C4 is not a current receipt."""
    return _logical(SCOPES[label], input_events(label))


def verify_pins(label, supplied):
    """Compare exact ordered logical pins, not an offered display or new output."""
    return (type(supplied) is tuple and all(type(pin) is CutPins
            and type(pin.committed_seq) is int and type(pin.head_sha256) is str
            and type(pin.packet) is bytes and type(pin.receipt_sha256) is str
            and type(pin.full_packet_sha256) is str for pin in supplied)
            and supplied == fixture_pins(label))
