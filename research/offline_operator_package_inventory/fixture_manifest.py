"""Pure expected-side purpose binding; modeled comparison is never proof of a read."""
from dataclasses import asdict, dataclass
from enum import Enum

from .logical_fixture_oracle import SCOPES, TICK, Scope, digest, fixture_pins, wire


LOGICAL_PIN = "c305d3d2ee7b3a5a6e94a0158e529a5b629ca32a"
SQLITE_POLICY_PIN = "5b2df3f5a7149f16ba6d1498e07820f5061776f7"

_PURPOSES = {
    "complete": ("initial_history", "historical_completion", "expected_read_content",
                 "hypothetical_negative_only"),
    "lag": ("initial_history", "historical_completion", "retained_publication_archive_frontier",
            "expected_writer_prefix_only"),
}


class Status(Enum):
    RESOLVED = "RESOLVED"
    PUBLICATION_LAG = "PUBLICATION_LAG"


class Comparison(str, Enum):
    UNVERIFIED = "unverified"
    MATCHED_MODELED_HEALTHY = "matched_modeled_healthy_observation"
    MATCHED_MODELED_LAG = "matched_modeled_lag_observation"


@dataclass(frozen=True, slots=True)
class ComparisonContext:
    lane: str
    scope: Scope
    attempt: str
    producer: str
    witness: str
    manifest_sha256: str
    retained_pointer_sha256: str | None = None


@dataclass(frozen=True, slots=True)
class ModeledRead:
    lane: str
    scope: Scope
    attempt: str
    witness: str
    effective_tick: int
    status: Status
    writer_seq: int
    writer_head: str
    publication_seq: int
    publication_head: str
    packet: bytes | None
    retained_archive: bytes | None = None
    retained_pointer_sha256: str | None = None


def manifest_bytes():
    """Publish canonical purpose+pin metadata, not usable output packets."""
    return wire({
        "schema": "orderguard.logical-fixture-purpose/v1",
        "classification": "expected_only_not_observed",
        "logical_source_revision": LOGICAL_PIN,
        "sqlite_policy_revision": SQLITE_POLICY_PIN,
        "protected_reopen": "not_demonstrated",
        "effective_tick": TICK,
        "lanes": [
            {
                "lane": lane,
                "scope": asdict(SCOPES[lane]),
                "cuts": [
                    {"seq": pin.committed_seq, "head_sha256": pin.head_sha256,
                     "receipt_sha256": pin.receipt_sha256,
                     "full_packet_sha256": pin.full_packet_sha256, "purpose": purpose}
                    for pin, purpose in zip(fixture_pins(lane), _PURPOSES[lane])
                ],
            } for lane in ("complete", "lag")
        ],
    })


def _identifier(value):
    return (type(value) is str and 0 < len(value) <= 128 and value.isascii()
            and all(c.isalnum() or c in "-_." for c in value))


def _sha(value):
    return type(value) is str and len(value) == 64 and all(c in "0123456789abcdef" for c in value)


def _packet(value, pin):
    return type(value) is bytes and value == pin.packet


def compare(context, offered_manifest, read):
    """Screen *supplied* witness fields. No authentication, effects, or release."""
    bad = Comparison.UNVERIFIED
    if type(context) is not ComparisonContext or type(read) is not ModeledRead:
        return bad
    if (type(context.lane) is not str or context.lane not in _PURPOSES
            or type(context.scope) is not Scope or context.scope != SCOPES[context.lane]
            or not all(_identifier(v) for v in (context.attempt, context.producer, context.witness))
            or context.witness == context.producer
            or not _sha(context.manifest_sha256) or type(offered_manifest) is not bytes
            or offered_manifest != manifest_bytes() or digest(offered_manifest) != context.manifest_sha256):
        return bad
    if (type(read.scope) is not Scope
            or not all(_identifier(v) for v in (read.lane, read.attempt, read.witness))
            or (read.lane, read.scope, read.attempt, read.witness)
            != (context.lane, context.scope, context.attempt, context.witness)
            or type(read.effective_tick) is not int or read.effective_tick != TICK
            or type(read.writer_seq) is not int or type(read.publication_seq) is not int
            or not _sha(read.writer_head) or not _sha(read.publication_head)):
        return bad

    _, _, c3, c4 = fixture_pins(context.lane)
    if (read.publication_seq, read.publication_head) != (c3.committed_seq, c3.head_sha256):
        return bad
    if context.lane == "complete":
        if (read.status is Status.RESOLVED
                and (read.writer_seq, read.writer_head) == (c3.committed_seq, c3.head_sha256)
                and _packet(read.packet, c3)
                and read.retained_archive is None and read.retained_pointer_sha256 is None
                and context.retained_pointer_sha256 is None):
            return Comparison.MATCHED_MODELED_HEALTHY
    elif (read.status is Status.PUBLICATION_LAG
          and (read.writer_seq, read.writer_head) == (c4.committed_seq, c4.head_sha256)
          and read.packet is None and _packet(read.retained_archive, c3)
          and _sha(context.retained_pointer_sha256) and _sha(read.retained_pointer_sha256)
          and read.retained_pointer_sha256 == context.retained_pointer_sha256):
        return Comparison.MATCHED_MODELED_LAG
    return bad
