"""Nominated PREP-only model. No CLI, product imports, filesystem or process."""
from dataclasses import dataclass
import hashlib
import hmac

from .prep_verify import Refused, verify_inert_prep

MAX_FAKE_PLAN = 32768


@dataclass(frozen=True)
class InertPreparedPair:
    """Two fake lanes, not authenticated plan bytes or authorization for RUN."""
    healthy: bytes
    lag: bytes


def prepare_inert(approval_bytes, approval_pin, *, read_observed, fake_prepare):
    """Execute one explicitly injected test double after exact closure check."""
    if not callable(fake_prepare):
        raise Refused("inert PREP double unavailable")
    closed = verify_inert_prep(approval_bytes, approval_pin, read_observed)
    try:
        result = fake_prepare(closed.handoff)
    except Exception:
        raise Refused("inert PREP double failed") from None
    if (type(result) is not InertPreparedPair
            or any(type(value) is not bytes or not 0 < len(value) <= MAX_FAKE_PLAN
                   for value in (result.healthy, result.lag))
            or result.healthy == result.lag):
        raise Refused("inert PREP pair unavailable")
    healthy = hmac.compare_digest(hashlib.sha256(result.healthy).hexdigest(), closed.healthy_sha256)
    lag = hmac.compare_digest(hashlib.sha256(result.lag).hexdigest(), closed.lag_sha256)
    if not (healthy and lag):
        raise Refused("inert PREP pair unavailable")
    return result
