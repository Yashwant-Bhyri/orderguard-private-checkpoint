"""One-use binding of a private receipt ACK; does not authenticate transport."""
from dataclasses import dataclass
from hashlib import sha256
from hmac import compare_digest
from secrets import token_hex
from threading import Lock
from time import monotonic
import re

_ID = re.compile("[A-Za-z0-9_.:/-]{1,128}")
_LIMIT = 1024 * 1024


@dataclass(frozen=True)
class ReceiptOffer:
    """Metadata for the protected channel only, never for the public card."""

    run_id: str
    digest: str
    length: int
    challenge: str


class ReceiptAcknowledgement:
    """Track one receipt in memory. This does not store or exchange its bytes.

    The trusted supervisor chooses reviewer/run, sends the offer and receipt on
    an already protected channel and supplies the authenticated peer identity
    separately from the returned payload. Never take peer identity from ACK JSON.
    Successful ACK means only that the named peer asserted receipt of exact
    bytes for this offer, not acceptance, clean teardown, or permission to run.
    No retry, finalized registry, or restart durability is supplied here.
    """

    def __init__(self, run_id, reviewer, private_bytes, *, ttl=180):
        if (type(run_id) is not str or not _ID.fullmatch(run_id)
                or type(reviewer) is not str or not _ID.fullmatch(reviewer)
                or type(private_bytes) is not bytes or not 0 < len(private_bytes) <= _LIMIT
                or type(ttl) is not int or not 0 < ttl <= 900):
            raise ValueError("Invalid private receipt offer")
        self._offer = ReceiptOffer(run_id, sha256(private_bytes).hexdigest(), len(private_bytes), token_hex(32))
        self._reviewer = reviewer
        self._deadline = monotonic() + ttl
        self._closed = False
        self._lock = Lock()

    @property
    def offer(self):
        return self._offer

    def acknowledge(self, authenticated_peer, ack):
        """Return True once for this exact receipt, False for wrong/late calls."""
        with self._lock:
            if self._closed or monotonic() >= self._deadline:
                return False
            offer = self._offer
            if (type(authenticated_peer) is not str or authenticated_peer != self._reviewer
                    or type(ack) is not ReceiptOffer or type(ack.run_id) is not str or ack.run_id != offer.run_id
                    or type(ack.length) is not int or ack.length != offer.length
                    or type(ack.digest) is not str or not re.fullmatch("[0-9a-f]{64}", ack.digest)
                    or type(ack.challenge) is not str or not re.fullmatch("[0-9a-f]{64}", ack.challenge)
                    or not compare_digest(ack.digest, offer.digest)
                    or not compare_digest(ack.challenge, offer.challenge)):
                return False
            self._closed = True
            return True

    def abandon(self):
        """Irrevocably stop looking for an ACK for this offer."""
        with self._lock:
            self._closed = True
