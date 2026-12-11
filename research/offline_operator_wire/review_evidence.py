"""Bounded private receipt serialization. Not an issuer, sink, or launcher."""
from base64 import b64encode
from dataclasses import dataclass
from hashlib import sha256
import json
import re

_LIMIT = 128 * 1024
_SHA = re.compile("[0-9a-f]{64}")
_ID = re.compile("[A-Za-z0-9_.:/-]{1,128}")
_ROLES = ("lineage", "pickup", "system_one", "callback", "recipient")
_TOPOLOGY = {"healthy": _ROLES, "lag": _ROLES, "foreign": ("callback", "recipient")}


class EvidenceUnavailable(ValueError):
    pass


@dataclass(frozen=True)
class Binding:
    run: str
    case: str
    plan_sha256: str
    inventory_sha256: str


@dataclass(frozen=True, repr=False)
class Capture:
    """Fields supplied by the trusted parent, never parsed from child stdout."""

    binding: Binding
    role: str
    event_id: str
    actor_instance: str
    observed_exit: int
    stdout: bytes


def _matches(value, pattern):
    return type(value) is str and pattern.fullmatch(value) is not None


def assemble(binding, captures, *, inventory_after, teardown_receipt_sha256):
    """Create private bytes, not acceptance; call only after trusted observation.

    The caller independently verifies identities, process completion, byte
    transport at each boundary, and the teardown observation. A digest is
    linkage, not authorization or proof by itself.
    """
    def check(ok):
        if not ok:
            raise EvidenceUnavailable("Private run evidence unavailable")

    check(type(binding) is Binding
          and _matches(binding.run, _ID)
          and type(binding.case) is str and binding.case in _TOPOLOGY
          and _matches(binding.plan_sha256, _SHA)
          and _matches(binding.inventory_sha256, _SHA)
          and _matches(inventory_after, _SHA) and inventory_after == binding.inventory_sha256
          and _matches(teardown_receipt_sha256, _SHA))
    roles = _TOPOLOGY[binding.case]
    check(type(captures) is tuple and len(captures) == len(roles))
    frames, event_ids = [], set()
    for role, capture in zip(roles, captures):
        check(type(capture) is Capture and capture.role == role
              and type(capture.binding) is Binding and capture.binding == binding
              and _matches(capture.actor_instance, _ID)
              and _matches(capture.event_id, _ID) and capture.event_id not in event_ids
              and type(capture.observed_exit) is int and 0 <= capture.observed_exit <= 255
              and type(capture.stdout) is bytes and len(capture.stdout) <= _LIMIT)
        event_ids.add(capture.event_id)
        frames.append({"role": role, "actor_instance": capture.actor_instance, "event_id": capture.event_id,
                       "exit": capture.observed_exit, "length": len(capture.stdout),
                       "sha256": sha256(capture.stdout).hexdigest(),
                       "private_stdout_b64": b64encode(capture.stdout).decode("ascii")})
    return json.dumps({"schema": "og.private-observations/v2",
                       "state": "observations_only",
                       "not_applicable": [role for role in _ROLES if role not in roles],
                       "run": binding.run, "case": binding.case,
                       "plan_sha256": binding.plan_sha256,
                       "inventory_from": binding.inventory_sha256, "inventory_after": inventory_after,
                       "teardown_receipt_sha256": teardown_receipt_sha256, "frames": frames},
                      sort_keys=True, separators=(",", ":")).encode("ascii")
