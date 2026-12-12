"""Synthetic typed receipt-slot comparison, not capture or admission."""
from dataclasses import dataclass
from enum import Enum
import json

from .expected_handoff import verify_artifact


STOCK_REVISION = "15dbad49a31a1818f0dd50270926aa598c106f3f"
WIRE_SLOTS = (
    ("pickup_stdout", "LF"),
    ("system_one_view", "NO_LF"),
    ("terminal_private_stdout", "NO_LF"),
    ("public_launcher_frame", "LF"),
)
CURRENT_SLOTS = (
    ("route_inner_receipt", "NO_LF"),
    ("route_full_packet", "NO_LF"),
)
ARCHIVE_SLOTS = (
    ("archive_inner_receipt", "NO_LF"),
    ("archive_full_packet", "NO_LF"),
)
EXPECTED_SLOT = ("expected_artifact", "NO_LF")
HEX = frozenset("0123456789abcdef")


class Decision(Enum):
    WITHHOLD = "withhold"
    MATCHED_EXPECTATIONS_ONLY = "matched_expectations_only"


@dataclass(frozen=True)
class Context:
    lane: str
    attempt: str
    revision: str
    scope: tuple


@dataclass(frozen=True)
class SlotClaim:
    purpose: str
    domain: str
    framing: str
    context: Context
    sha256: str


@dataclass(frozen=True)
class Enrollment:
    context: Context
    expected_pin: SlotClaim
    wire_pins: tuple
    enrolled_tick: int
    custodian: str


@dataclass(frozen=True)
class Observation:
    context: Context
    created_tick: int
    observed_tick: int
    observer: str
    reply_tag: str
    writer: tuple
    publication: tuple
    current: tuple | None
    archive: tuple | None
    wires: tuple


def _sha(value):
    return type(value) is str and len(value) == 64 and all(c in HEX for c in value)


def _natural(value):
    return type(value) is int and value >= 0


def _context(value):
    return (type(value) is Context and type(value.lane) is str
            and value.lane in ("complete", "lag")
            and _sha(value.attempt) and type(value.revision) is str
            and value.revision == STOCK_REVISION and type(value.scope) is tuple
            and len(value.scope) == 3
            and all(type(part) is str and bool(part) for part in value.scope))


def _slot(value, purpose, specification, context):
    return (type(value) is SlotClaim and type(value.purpose) is str
            and value.purpose == purpose and type(value.domain) is str
            and type(value.framing) is str and (value.domain, value.framing) == specification
            and _context(value.context) and value.context == context and _sha(value.sha256))


def _slots(values, specifications, purpose, context):
    if type(values) is not tuple or len(values) != len(specifications):
        return None
    if not all(_slot(v, purpose, spec, context) for v, spec in zip(values, specifications)):
        return None
    return tuple(v.sha256 for v in values)


def _cut(value, expected):
    return (type(value) is tuple and len(value) == 2 and _natural(value[0])
            and _sha(value[1]) and value == (expected["seq"], expected["head_sha256"]))


def _receipt_pins(values, expected, specifications, context):
    if expected is None:
        return values is None
    return _slots(values, specifications, "observed", context) == (
        expected["receipt_sha256"], expected["full_packet_sha256"])


def compare(enrollment, expected_bytes, observation):
    """Validate separately supplied modeled claims. Never grant runtime authority.

    The custodian/observer identities, ticks, frame digests, and claimed domains
    describe synthetic records only. Nothing here establishes their provenance,
    authenticates the issuer or framing, or observes any protected store/child.
    """
    no = Decision.WITHHOLD
    if type(enrollment) is not Enrollment or type(observation) is not Observation:
        return no
    ctx = enrollment.context
    if (not _context(ctx) or not _context(observation.context) or observation.context != ctx
            or not _sha(enrollment.custodian) or not _sha(observation.observer)
            or enrollment.custodian == observation.observer
            or not all(_natural(tick) for tick in (
                enrollment.enrolled_tick, observation.created_tick, observation.observed_tick))
            or not enrollment.enrolled_tick < observation.created_tick < observation.observed_tick):
        return no
    pin = enrollment.expected_pin
    if (not _slot(pin, "expected", EXPECTED_SLOT, ctx)
            or not verify_artifact(expected_bytes, pin.sha256)):
        return no
    artifact = json.loads(expected_bytes)
    expected = next(x for x in artifact["expected_comparisons"]
                    if x["lane"] == ctx.lane)
    scope = expected["scope"]
    if (ctx.scope != (scope["tenant"], scope["book"], scope["generation"])
            or type(observation.reply_tag) is not str
            or observation.reply_tag != expected["reply_tag"]
            or not _cut(observation.writer, expected["writer_cut"])
            or not _cut(observation.publication, expected["published_cut"])):
        return no
    current = expected["current_receipt_pins"]
    archive = expected["retained_archive_receipt_pins"]
    if not (_receipt_pins(observation.current, current, CURRENT_SLOTS, ctx)
            and _receipt_pins(observation.archive, archive, ARCHIVE_SLOTS, ctx)):
        return no
    enrolled_wires = _slots(enrollment.wire_pins, WIRE_SLOTS, "enrolled_wire_pin", ctx)
    reported_wires = _slots(observation.wires, WIRE_SLOTS, "observed", ctx)
    expected_domains = {pin.sha256, artifact["purpose_manifest_sha256"]}
    for lane in artifact["purpose_manifest"]["lanes"]:
        for cut in lane["cuts"]:
            expected_domains.update(cut[key] for key in ("head_sha256", "receipt_sha256", "full_packet_sha256"))
    if (enrolled_wires is None or reported_wires != enrolled_wires
            or len(set(enrolled_wires)) != len(WIRE_SLOTS)
            or any(digest in expected_domains for digest in enrolled_wires)):
        return no
    return Decision.MATCHED_EXPECTATIONS_ONLY
