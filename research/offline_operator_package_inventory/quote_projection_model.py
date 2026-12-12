"""Synthetic, in-memory rehearsal of the private-to-public quote limit."""
from base64 import b64encode
from dataclasses import dataclass
from enum import Enum

from ..offline_operator_wire.boundary import BoundaryFailure
from ..offline_operator_wire.terminal import MAX_CLIENT_INTEGER, MAX_FRAME, _quote_ok, terminal_result
from ..system_one_recipient_stdio.recipient import UNAVAILABLE, VERIFIED, decide, digest, wire


class Kind(Enum):
    VERIFIED_PUBLIC = "verified_public"
    QUOTE_PROJECTION_REFUSAL = "quote_projection_refusal"
    MODELED_PUBLICATION_LAG = "modeled_publication_lag"
    UNATTRIBUTED_UNAVAILABLE = "unattributed_unavailable"
    PRIVATE_UNVERIFIED = "private_unverified"
    TERMINAL_UNVERIFIED = "terminal_unverified"


@dataclass(frozen=True)
class LagEvidence:
    run_id: str
    scope: tuple
    writer_seq: int
    writer_head: str
    published_seq: int
    published_head: str
    published_in_writer_prefix: bool
    status: str
    packet_present: bool
    receipt_sha256: str | None


@dataclass(frozen=True)
class Result:
    kind: Kind
    private: dict | None = None
    public: dict | None = None
    diagnostic: str | None = None


def _digest_shape(value):
    return (type(value) is str and len(value) == 64
            and all(ch in "0123456789abcdef" for ch in value))


def _lag(lineage, run_id, scope):
    return (type(lineage) is LagEvidence and type(lineage.run_id) is str and lineage.run_id == run_id
            and type(lineage.scope) is tuple and lineage.scope == tuple(scope[k] for k in (
                "tenant", "book", "generation"))
            and all(type(n) is int and 0 < n < 2**63 for n in (lineage.writer_seq, lineage.published_seq))
            and lineage.writer_seq > lineage.published_seq and _digest_shape(lineage.writer_head)
            and _digest_shape(lineage.published_head) and lineage.writer_head != lineage.published_head
            and lineage.published_in_writer_prefix is True and type(lineage.status) is str
            and lineage.status == "PUBLICATION_LAG" and lineage.packet_present is False
            and lineage.receipt_sha256 is None)


def _fixture_transport(raw, run_id, private):
    """Construct only the modeled same-run data for the pure terminal helper."""
    token = "synthetic-quote-facts"
    frame_hash, output = digest(raw), wire(private)
    child = {
        "run_id": run_id, "ingress": {"run_id": run_id, "input_sha256": frame_hash, "bytes_read": len(raw)},
        "display": private, "raw_stdout_b64": b64encode(output).decode("ascii"),
        "ticket": token, "pid": 1, "stdout_bytes": len(output), "accepted_ingress_bytes": len(raw),
        "stdout_sha256": digest(output), "exit": 0, "accepted_ingress_equal": True,
    }
    stage = {
        "ticket": token, "phase": "deliver", "callbacks": 2, "new_native_calls": 1,
        "retained_results_visible": 0, "native_call_ids": [token], "callback_seen_tool_call_ids": [token],
        "callback_role": "tool", "callback_tool": "fixture_view", "recipient": child,
        "native_output_sha256": frame_hash, "callback_body_sha256": frame_hash,
        "callback_body_bytes": len(raw), "display": private,
    }
    return {
        "run_id": run_id, "schema": "og.offline-opencode-view-transport/v1", "mode": "deliver",
        "kernel_loopback_denied": True, "native_calls": 1, "sessions": 1, "stages": [stage],
    }


def classify(raw, enrollment, run_id, *, lineage=None):
    """Characterize fixture claims only; no process, stock read or custody proof."""
    if type(raw) is not bytes or type(enrollment) is not dict or type(run_id) is not str or not run_id:
        return Result(Kind.PRIVATE_UNVERIFIED)
    scope = enrollment.get("scope")
    if (type(scope) is not dict or scope.keys() != {"tenant", "book", "generation"}
            or any(type(part) is not str or not part for part in scope.values())):
        return Result(Kind.PRIVATE_UNVERIFIED)
    try:
        private = decide(raw, enrollment, run_id)
    except (KeyError, TypeError, ValueError, UnicodeError, OverflowError, RecursionError):
        return Result(Kind.PRIVATE_UNVERIFIED)
    try:
        _, public = terminal_result(raw, run_id, enrollment, _fixture_transport(raw, run_id, private),
                                    require_raw=True)
    except BoundaryFailure as problem:
        code = problem.args[0]
        # A private span gate has already checked exact byte slices. Attribute
        # the public refusal to repertoire only when remaining bounded fields
        # are supported; otherwise retain the generic terminal diagnostic.
        if (private["status"] == VERIFIED and not raw.endswith(b"\n") and len(wire(private)) <= MAX_FRAME
                and 0 < private["current_cut"]["committed_seq"] <= MAX_CLIENT_INTEGER
                and 0 <= private["current_cut"]["effective_tick"] <= MAX_CLIENT_INTEGER
                and any(not _quote_ok(row["quote"]) for row in private["required"])):
            return Result(Kind.QUOTE_PROJECTION_REFUSAL, private, diagnostic=code)
        return Result(Kind.TERMINAL_UNVERIFIED, private, diagnostic=code)
    if private["status"] == UNAVAILABLE:
        label = (Kind.MODELED_PUBLICATION_LAG if _lag(lineage, run_id, private["scope"])
                 else Kind.UNATTRIBUTED_UNAVAILABLE)
        return Result(label, private, public)
    return Result(Kind.VERIFIED_PUBLIC, private, public)
