"""Bounded local producer intake for synthetic Decision Memory; no runtime integration."""
from dataclasses import dataclass
from pathlib import Path
import sys


if __package__:
    # Use the same Store and types when imported from the repository root.
    from ..decision_memory_routes import routes
else:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "decision_memory_routes"))
    import routes


@dataclass(frozen=True)
class Enrollment:
    """Known local scope/producer trust assumption, deliberately not a signature."""
    scope: routes.Scope
    producer: str

    def __post_init__(self):
        if not isinstance(self.scope, routes.Scope) or not routes.token(self.producer):
            raise ValueError("invalid local producer enrollment")


@dataclass(frozen=True)
class Span:
    start: int
    end: int
    sha256: str


@dataclass(frozen=True)
class Event:
    scope: routes.Scope
    producer: str
    arrival_id: str
    claim_key: str
    kind: str
    body: str
    span: Span
    effective_from: int = 0
    effective_until: int | None = None
    target_arrival_id: str | None = None
    requires: tuple[str, ...] = ()


@dataclass(frozen=True)
class IngestResult:
    status: str
    ref: routes.Ref | None = None
    reason: str | None = None


class Intake:
    """Apply source-owned append operations to #16 Store; never infer graph labels."""

    def __init__(self, path, enrollment: Enrollment | None):
        if enrollment is not None and not isinstance(enrollment, Enrollment):
            raise ValueError("explicit enrollment required")
        self.store = routes.Store(path)
        self.enrollment = enrollment

    def __enter__(self):
        return self

    def __exit__(self, *_):
        self.store.__exit__()

    def ingest(self, event: Event) -> IngestResult:
        if not isinstance(event, Event) or not isinstance(event.scope, routes.Scope):
            return IngestResult("REJECTED", reason="INVALID_EVENT")
        if (self.enrollment is None or event.scope != self.enrollment.scope
                or event.producer != self.enrollment.producer):
            return IngestResult("UNSUPPORTED_PRODUCER", reason="NO_MATCHING_LOCAL_ENROLLMENT")
        if not routes.token(event.arrival_id) or not routes.token(event.claim_key) or not isinstance(event.span, Span):
            return IngestResult("REJECTED", reason="INVALID_OCCURRENCE")
        if event.kind not in ("source", "revision", "withdrawal", "decision"):
            return IngestResult("REJECTED", reason="UNSUPPORTED_OPERATION")
        if (type(event.requires) is not tuple or len(event.requires) > routes.MAX_REQUIRED
                or not all(routes.token(x) for x in event.requires)
                or len(set(event.requires)) != len(event.requires)
                or (event.kind == "decision") != bool(event.requires)):
            return IngestResult("REJECTED", reason="INVALID_PREREQUISITES")
        if ((event.kind in ("revision", "withdrawal") and event.target_arrival_id is None)
                or (event.kind == "source" and event.target_arrival_id is not None)
                or (event.target_arrival_id is not None and not routes.token(event.target_arrival_id))):
            return IngestResult("REJECTED", reason="INVALID_TARGET")

        def resolve(arrival_id):
            ref = self.store.occurrence_ref(event.scope, arrival_id)
            if ref is None:
                raise ValueError("explicit occurrence reference not found")
            return ref

        # Resolution is by immutable arrival. Store verifies ownership, exact
        # target head and append atomically, even if another writer races here.
        try:
            target = resolve(event.target_arrival_id) if event.target_arrival_id is not None else None
            dependencies = tuple(resolve(arrival) for arrival in event.requires)
            projection = routes.EvidenceProjection(event.producer, event.kind, event.span.start,
                                                  event.span.end, event.span.sha256)
            ref, replay = self.store.append(
                event.scope, event.arrival_id, event.claim_key, event.body,
                effective_from=event.effective_from, effective_until=event.effective_until,
                supersedes=target, requires=dependencies, projection=projection, return_replay=True,
            )
        except routes.ProducerNotEnrolled:
            return IngestResult("UNSUPPORTED_PRODUCER", reason="STORED_PRODUCER_DOES_NOT_MATCH")
        except (TypeError, ValueError):
            return IngestResult("REJECTED", reason="UNVERIFIED_OCCURRENCE_OR_LINEAGE")
        return IngestResult("REPLAY" if replay else "APPLIED", ref=ref)

    def read_current(self, effective_tick, roots, query="", byte_budget=16384,
                     optional_limit=3, *, archive=False):
        """One producer-scoped snapshot, with no caller-selected old commit cut."""
        if self.enrollment is not None:
            try:
                return self.store.route_producer_current(
                    self.enrollment.scope, self.enrollment.producer, effective_tick,
                    roots, query, byte_budget, optional_limit, archive=archive,
                )
            except routes.ProducerNotEnrolled:
                pass
        return {"status": "UNSUPPORTED_PRODUCER", "reason": "NO_MATCHING_STORED_ENROLLMENT",
                "authorizes_action": False, "required": [], "optional": []}
