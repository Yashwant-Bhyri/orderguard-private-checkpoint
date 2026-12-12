"""Actual offline synthetic recipient + private read over a disposable spent ACK."""
from io import BytesIO
import os
import signal
import stat

from ..offline_operator_independent_cli.entry import OFFER_SCHEMA, TARGET_SCHEMA, audited, fields, is_digest, load
from ..offline_operator_paired_ack.handoff import PairedReviewerHandoff
from ..offline_operator_same_job_fixture.journey import NEUTRAL, ROLES, need, observe, public, raw, sealed_join, sha
from ..offline_operator_wire.review_evidence import Binding, Capture, assemble
from ..offline_operator_wire.synthetic_custody import DisposableSlot, Member, Seal
from . import state

PHASES = {
    "SPEND_COMMITTED", "PRIVATE_READ_ENTERED", "PRIVATE_READ_RETURNED",
    "PRESENTATION_COMPUTED", "REPLAY_MATCHED_SPENT", "WITHHELD_UNKNOWN",
}


class Observer:
    def __init__(self, fd, pause):
        need(pause in (None, "after-spend", "before-reply") and (pause is None or fd is not None))
        if fd is not None:
            offered = os.fstat(fd)
            own = os.geteuid()
            need(fd >= 3 and stat.S_ISFIFO(offered.st_mode) and offered.st_uid == own)
            for stream in (0, 1, 2):
                other = os.fstat(stream)
                need((offered.st_dev, offered.st_ino) != (other.st_dev, other.st_ino))
            os.set_blocking(fd, False)
        self.fd, self.pause = fd, pause

    def emit(self, marker):
        need(marker in PHASES)
        if self.fd is not None:
            frame = (marker + "\n").encode("ascii")
            need(os.write(self.fd, frame) == len(frame))
        if (self.pause, marker) in (("after-spend", "SPEND_COMMITTED"),
                                    ("before-reply", "PRESENTATION_COMPUTED")):
            # Fixture-only rendezvous. Independent test process observes
            # the marker and sends SIGKILL to this consumer. Bounded if lost.
            signal.alarm(8)
            while True:
                signal.pause()


def _handoff(observation, plan, config, observer):
    e = plan["target"]["enrollment"]
    m = plan["seal"]
    seal = Seal(e["run_id"], "healthy", "fixture-producer", "fixture-reader",
                Member(**m["observations"]), Member(**m["teardown"]))
    binding = Binding(e["run_id"], "healthy", sha(raw(e)), plan["inventory_sha256"])
    end = raw(dict(schema="og.synthetic-teardown-observation/v1", run=e["run_id"], case="healthy",
                   state="fiction-only-not-teardown-proof", trace_sha256=sha(observation.trace),
                   accepted_ingress_sha256=sha(observation.accepted), recipient_stdout_sha256=sha(observation.frame)))
    captures = tuple(Capture(binding, role, f"fixture-event-{i}", f"fixture-actor-{i}",
                             observation.exit if role == "recipient" else 0,
                             observation.frame if role == "recipient" else ("fixture placeholder: " + role).encode())
                     for i, role in enumerate(ROLES))
    private = assemble(binding, captures, inventory_after=binding.inventory_sha256, teardown_receipt_sha256=sha(end))
    with DisposableSlot(seal) as slot:
        slot.offer(seal.sender, BytesIO(private), BytesIO(end))

        def reopen(peer, expected):
            # Exact actual guard-issued ACK reserved by confirm. Spend and
            # independently reproject before the named private slot reader.
            state.spend(config, state.ack_bytes(ack))
            observer.emit("SPEND_COMMITTED")
            observer.emit("PRIVATE_READ_ENTERED")
            pair = slot.reader().reopen(peer, expected)
            observer.emit("PRIVATE_READ_RETURNED")
            return pair

        handoff = PairedReviewerHandoff(seal, reopen)
        ack = handoff.offer
        return handoff.confirm(seal.reviewer, ack)


def exercise(args):
    observer = None
    try:
        observer = Observer(args.observer_fd, args.pause)
        config, _ = load(args.state_config, args.state_config_sha256)
        need(args.expected_sha256 == config["expected_sha256"] and args.offer_sha256 == config["offer_sha256"])
        spent = state.seen(config)
        need(bool(args.replay_ack) == bool(args.replay_ack_sha256))
        if args.replay_ack is not None:
            need(args.pause is None)
            ack, _ = load(args.replay_ack, args.replay_ack_sha256)
            metadata = raw(ack)
            state.inspect_ack(metadata)
            if spent == metadata:
                observer.emit("REPLAY_MATCHED_SPENT")
                return NEUTRAL
            raise ValueError("unconfirmed")
        need(spent is None)
        plan, plan_id = load(args.expected, args.expected_sha256)
        claimed, offer_id = load(args.offer, args.offer_sha256)
        need(plan_id != offer_id)
        fields(plan, "schema target inventory_sha256 seal rendered_sha256")
        fields(claimed, "schema offer")
        need(plan["schema"] == TARGET_SCHEMA and claimed["schema"] == OFFER_SCHEMA
             and is_digest(plan["inventory_sha256"]) and is_digest(plan["rendered_sha256"]))
        members = fields(plan["seal"], "observations teardown")
        for member in members.values():
            fields(member, "length sha256")
            need(type(member["length"]) is int and 1 <= member["length"] <= 128*1024 and is_digest(member["sha256"]))
        audited(plan["target"], offer=False)
        audited(claimed["offer"], offer=True)
        received = observe(claimed["offer"])
        full = sealed_join(received, plan["target"])
        need(_handoff(received, plan, config, observer))
        projected = public(full, plan["rendered_sha256"])
        observer.emit("PRESENTATION_COMPUTED")
        return projected
    except Exception:
        if observer is not None:
            try:
                observer.emit("WITHHELD_UNKNOWN")
            except Exception:
                pass
        return NEUTRAL
