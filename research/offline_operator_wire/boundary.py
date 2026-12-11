"""Single-review byte boundary for offline wiring; does not launch processes."""
from dataclasses import dataclass
import hashlib
import re

_LIMIT = 131072
_SHA256 = re.compile(r"[0-9a-f]{64}")


@dataclass(frozen=True)
class WirePins:
    """Expected digests supplied by independent enrollment, never output itself."""
    pickup: str
    system_one: str
    display: str


class BoundaryFailure(Exception):
    """Fixed stage codes only; callers must not surface internals or retry."""


def _check(data, digest, code, lf):
    if type(data) is not bytes or not 0 < len(data) <= _LIMIT:
        raise BoundaryFailure(code)
    if data.endswith(b"\n") != lf or hashlib.sha256(data).hexdigest() != digest:
        raise BoundaryFailure(code)


def deliver_one(pins, pickup, system_one, receive):
    """Pass actual stage output to the next stage, never expected fixture bytes."""
    if type(pins) is not WirePins or not all(
        type(pin) is str and _SHA256.fullmatch(pin)
        for pin in (pins.pickup, pins.system_one, pins.display)
    ):
        raise BoundaryFailure("UNVERIFIED_ENROLLMENT")
    pickup_bytes = pickup()
    _check(pickup_bytes, pins.pickup, "PICKUP_WIRE_UNVERIFIED", lf=True)
    receiver_bytes = system_one(pickup_bytes)
    _check(receiver_bytes, pins.system_one, "SYSTEM_ONE_WIRE_UNVERIFIED", lf=False)
    display_bytes = receive(receiver_bytes)
    _check(display_bytes, pins.display, "DISPLAY_WIRE_UNVERIFIED", lf=False)
    return display_bytes
