"""Synthetic one-use acknowledgement of a freshly reopened private pair."""

from dataclasses import asdict
from hmac import compare_digest
import json
from threading import Lock
from time import monotonic

from ..offline_operator_wire.reviewer_ack import ReceiptAcknowledgement, ReceiptOffer
from ..offline_operator_wire.synthetic_custody import _members, _seal


def pair_manifest(seal):
    """Canonical metadata only. The independent seal, not offered bytes, is input."""
    _seal(seal)  # Reuse the exact pinned custody validation; no storage access.
    return json.dumps(
        {"schema": "og.private-pair-ack/v1", **asdict(seal)},
        separators=(",", ":"), sort_keys=True, ensure_ascii=True,
    ).encode("ascii")


def _matches(ack, offer):
    return (
        type(ack) is ReceiptOffer
        and type(ack.run_id) is str
        and type(ack.length) is int
        and type(ack.digest) is str
        and type(ack.challenge) is str
        and ack.run_id == offer.run_id
        and ack.length == offer.length
        and len(ack.digest) == len(offer.digest)
        and len(ack.challenge) == len(offer.challenge)
        and compare_digest(ack.digest.encode("utf-8", "surrogatepass"), offer.digest.encode("ascii"))
        and compare_digest(ack.challenge.encode("utf-8", "surrogatepass"), offer.challenge.encode("ascii"))
    )


class PairedReviewerHandoff:
    """Compose a trusted reader capability with the existing private ACK guard.

    The supervisor supplies a separately enrolled Seal and trusted callable
    reopen(peer, expected_seal). Neither may be selected from an ACK. In this
    synthetic model the caller supplies the authenticated peer; this object
    does not authenticate peers or prove that the callable performed real I/O.
    """

    def __init__(self, seal, reopen, *, ttl=180):
        if not callable(reopen):
            raise ValueError("No private pair reader")
        private_manifest = pair_manifest(seal)
        started = monotonic()
        self._guard = ReceiptAcknowledgement(seal.run, seal.reviewer, private_manifest, ttl=ttl)
        self._deadline = started + ttl
        self._seal, self._reopen = seal, reopen
        self._lock = Lock()
        self._attempted = False
        self._cancelled = False

    @property
    def offer(self):
        """Exact one-use metadata offer for the private channel only."""
        return self._guard.offer

    def confirm(self, authenticated_peer, ack):
        """True once for the private observation pair, never for review or release."""
        with self._lock:
            if (
                self._attempted or self._cancelled or monotonic() >= self._deadline
                or type(authenticated_peer) is not str or authenticated_peer != self._seal.reviewer
                or not _matches(ack, self.offer)
            ):
                return False
            # Reserve before calling the reader. Failure never reopens this slot again.
            self._attempted = True
        try:
            pair = self._reopen(authenticated_peer, self._seal)
            if type(pair) is not tuple or len(pair) != 2 or any(type(raw) is not bytes for raw in pair):
                raise ValueError("Malformed private pair")
            _members(self._seal, *pair)  # Exact bytes, strict JSON, and linked run/case.
        except Exception:
            self.cancel()
            return False
        with self._lock:
            if self._cancelled or monotonic() >= self._deadline:
                self._guard.abandon()
                return False
            return self._guard.acknowledge(authenticated_peer, ack)

    def cancel(self):
        """Abandon permanently; never retry or infer any receipt after loss."""
        with self._lock:
            self._cancelled = True
            self._guard.abandon()
