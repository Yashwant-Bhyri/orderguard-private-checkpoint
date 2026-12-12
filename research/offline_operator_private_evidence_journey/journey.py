"""Run one fixed private-pair journey using only fictional observations."""

from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
from tempfile import TemporaryDirectory

from ..offline_operator_paired_ack.handoff import PairedReviewerHandoff
from ..offline_operator_wire.review_evidence import Binding, Capture, assemble
from ..offline_operator_wire.synthetic_custody import DisposableSlot, Member, Seal, Withheld


# Canonical fictional vectors frozen before the producer runs. These are
# not hashes of whatever run the caller happens to hand us.
_EXPECTED = {
    "healthy": Seal(
        "fictional-healthy", "healthy", "fixture-producer", "fixture-reviewer",
        Member(1757, "833746810a9bf638500a4e202f36e249c956e517c07abeac361736e0ff3352e4"),
        Member(115, "ca3609ae1070f1af89a00eb4084d4dac90e504f971004e58d0b85f87de5e77ff"),
    ),
    "foreign": Seal(
        "fictional-foreign", "foreign", "fixture-producer", "fixture-reviewer",
        Member(1026, "90e92351d930978a73839ff8e039b785e8cf5cd4d7a1cbf307b966c8051bfff1"),
        Member(115, "32b23a235f86cb5771075df93fde46321833ec7fd9242b5efffacecdf6b4c7ae"),
    ),
}
_FICTIONAL_ROLES = ("lineage", "pickup", "system_one", "callback", "recipient")


def _journey(case, *, change_stdout=False, change_teardown=False):
    seal = _EXPECTED[case]
    binding = Binding(seal.run, case, "1" * 64, "2" * 64)
    roles = _FICTIONAL_ROLES if case == "healthy" else _FICTIONAL_ROLES[-2:]
    with DisposableSlot(seal) as slot:
        # These stand-in files represent only invented output. No role runs.
        with TemporaryDirectory(prefix="og-mock-operator-scratch-") as scratch:
            scratch_path = Path(scratch)
            captures = []
            for index, role in enumerate(roles):
                path = scratch_path / f"mock-{index}"
                raw = f"fixture private marker: {role}\n".encode("ascii")
                if change_stdout and index == 0:
                    raw = raw.replace(b"marker", b"alter!")
                path.write_bytes(raw)
                captures.append(Capture(
                    binding, role, f"invented-capture-{index}", f"invented-actor-{index}",
                    2 if case == "foreign" and role == "recipient" else 0, path.read_bytes(),
                ))
            teardown = json.dumps(
                {"schema": "og.synthetic-teardown-observation/v1", "run": binding.run,
                 "case": case, "state": "fixture-only" if not change_teardown else "changed-only"},
                sort_keys=True, separators=(",", ":"),
            ).encode("ascii")
            private = assemble(
                binding, tuple(captures), inventory_after=binding.inventory_sha256,
                teardown_receipt_sha256=sha256(teardown).hexdigest(),
            )
            try:
                slot.offer(seal.sender, BytesIO(private), BytesIO(teardown))
            except Withheld:
                return False
        if scratch_path.exists():
            raise RuntimeError("Synthetic scratch unexpectedly present")
        handoff = PairedReviewerHandoff(seal, slot.reader().reopen)
        return handoff.confirm(seal.reviewer, handoff.offer)


def run_journey():
    """Return fixed screened statuses only if every positive and refusal agrees."""
    if not all(_journey(case) for case in ("healthy", "foreign")):
        raise RuntimeError("Synthetic private readback not confirmed")
    if _journey("healthy", change_stdout=True) or _journey("foreign", change_teardown=True):
        raise RuntimeError("Synthetic changed pair was not withheld")
    return (
        "OrderGuard | Synthetic private evidence handoff\n"
        "Nominal fixture: both records reopened after mock scratch removal.\n"
        "Transport-only fixture: both records reopened after mock scratch removal.\n"
        "Changed stdout and changed teardown: withheld.\n"
        "Not a real custody, cleanup, review, or release verdict.\n"
    )
