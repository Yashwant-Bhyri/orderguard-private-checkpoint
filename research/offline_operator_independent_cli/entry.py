"""Test-only detached-pin ingress for an independently prepared synthetic subject."""
from dataclasses import dataclass
from io import BytesIO
import os
import re
import stat

from ..offline_operator_paired_ack.handoff import PairedReviewerHandoff
from ..offline_operator_same_job_fixture.journey import (
    NEUTRAL, ROLES, canonical, need, observe, public, raw, sealed_join, sha,
)
from ..offline_operator_wire.review_evidence import Binding, Capture, assemble
from ..offline_operator_wire.synthetic_custody import DisposableSlot, Member, Seal

TARGET_SCHEMA = "og.synthetic-independent-target/v1"
OFFER_SCHEMA = "og.synthetic-independent-offer/v1"
MODES = ("readback", "ack-only", "replay-same-ack")
MAX = 32768
DIGEST = re.compile(r"[0-9a-f]{64}")
SYNTHETIC_TENANT = re.compile(r"(?:inert|synthetic)-[A-Za-z0-9_.-]{1,70}")


def is_digest(v):
    return type(v) is str and DIGEST.fullmatch(v) is not None


def fields(d, expected):
    need(type(d) is dict and d.keys() == set(expected.split()))
    return d


def load(path, detached_digest):
    need(is_digest(detached_digest))
    fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
    with os.fdopen(fd, "rb") as incoming:
        st = os.fstat(incoming.fileno())
        need(stat.S_ISREG(st.st_mode) and st.st_nlink == 1 and 0 < st.st_size <= MAX)
        received = incoming.read(MAX + 1)
    need(0 < len(received) <= MAX and len(received) == st.st_size and sha(received) == detached_digest)
    return canonical(received), (st.st_dev, st.st_ino)


def audited(subject, *, offer):
    fields(subject, "enrollment stdout_sha256 trace_sha256" + (" view" if offer else ""))
    need(is_digest(subject["stdout_sha256"]) and is_digest(subject["trace_sha256"]))
    e = fields(subject["enrollment"], "schema run_id wire_sha256 scope review job_id notice_id status "
                                      "current_cut required source_text")
    scope = fields(e["scope"], "tenant book generation")
    need(type(scope["tenant"]) is str and SYNTHETIC_TENANT.fullmatch(scope["tenant"])
         and e["schema"] == "og.system-one-recipient.enrollment/v1"
         and e["status"] == "VERIFIED_PICKUP" and is_digest(e["wire_sha256"]))
    if offer:
        # observe() is the old actual one-shot child helper, whose byte
        # pin comes from the externally checked exact offer independently.
        need(sha(raw(subject["view"])) == e["wire_sha256"])
    return e


@dataclass
class Exercise:
    stdout: bytes = NEUTRAL
    recipient_calls: int = 0
    recipient_observed: bool = False
    ack_calls: int = 0
    pair_read_attempts: int = 0
    paired_reads: int = 0
    intake_calls: int = 0
    replay_refused: bool = False


def exact_handoff(observation, enrollment, inventory, pair_members, mode, out):
    run_id = enrollment["run_id"]
    binding = Binding(run_id, "healthy", sha(raw(enrollment)), inventory)
    teardown = raw(dict(schema="og.synthetic-teardown-observation/v1", run=run_id, case="healthy",
                        state="fiction-only-not-teardown-proof", trace_sha256=sha(observation.trace),
                        accepted_ingress_sha256=sha(observation.accepted), recipient_stdout_sha256=sha(observation.frame)))
    captures = tuple(Capture(binding, role, f"fixture-event-{i}", f"fixture-actor-{i}",
                             observation.exit if role == "recipient" else 0,
                             observation.frame if role == "recipient" else ("fixture placeholder: " + role).encode())
                     for i, role in enumerate(ROLES))
    private = assemble(binding, captures, inventory_after=inventory, teardown_receipt_sha256=sha(teardown))
    s = pair_members
    seal = Seal(run_id, "healthy", "fixture-producer", "fixture-reader",
                Member(**s["observations"]), Member(**s["teardown"]))
    with DisposableSlot(seal) as slot:
        # ACK-only has the exact authentic-in-fixture challenge but there
        # is no committed pair. Do not fake the result of the existing reader.
        if mode != "ack-only":
            slot.offer(seal.sender, BytesIO(private), BytesIO(teardown))

        def reopen(peer, expected):
            out.pair_read_attempts += 1
            pair = slot.reader().reopen(peer, expected)
            out.paired_reads += 1
            return pair

        handoff = PairedReviewerHandoff(seal, reopen)
        ack = handoff.offer
        out.ack_calls += 1
        first = handoff.confirm(seal.reviewer, ack)
        if mode == "ack-only":
            need(not first and out.pair_read_attempts == 1 and out.paired_reads == 0)
            return False
        if not first:
            return False
        if mode == "replay-same-ack":
            # One intentionally replayed exact request, not a retry of a
            # failed operation. It must not reopen or publish a second time.
            out.ack_calls += 1
            out.replay_refused = not handoff.confirm(seal.reviewer, ack)
            need(out.replay_refused and out.pair_read_attempts == 1 and out.paired_reads == 1)
        return True


def exercise(expected_path, expected_sha256, offer_path, offer_sha256, ack_mode="readback"):
    out = Exercise()
    try:
        need(ack_mode in MODES)
        plan, expected_id = load(expected_path, expected_sha256)
        claimed, offer_id = load(offer_path, offer_sha256)
        need(expected_id != offer_id)
        fields(plan, "schema target inventory_sha256 seal rendered_sha256")
        fields(claimed, "schema offer")
        need(plan["schema"] == TARGET_SCHEMA and claimed["schema"] == OFFER_SCHEMA
             and is_digest(plan["inventory_sha256"]) and is_digest(plan["rendered_sha256"]))
        members = fields(plan["seal"], "observations teardown")
        for member in members.values():
            fields(member, "length sha256")
            need(type(member["length"]) is int and 1 <= member["length"] <= 128*1024 and is_digest(member["sha256"]))
        target = plan["target"]
        enrollment = audited(target, offer=False)
        offer = claimed["offer"]
        audited(offer, offer=True)
        out.recipient_calls += 1
        observation = observe(offer)
        out.recipient_observed = True
        full = sealed_join(observation, target)
        need(exact_handoff(observation, enrollment, plan["inventory_sha256"], members, ack_mode, out))
        out.intake_calls += 1
        out.stdout = public(full, plan["rendered_sha256"])
    except Exception:
        # No payload, paths, expected pins, private facts or diagnostics on stdout/stderr.
        pass
    return out
