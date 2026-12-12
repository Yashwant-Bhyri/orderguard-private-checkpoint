"""Fixed synthetic shared recipient receipt into public intake and private pair; no stock."""
from contextlib import ExitStack
from dataclasses import dataclass
from hashlib import sha256
from io import BytesIO
import json
import os
from pathlib import Path
from shutil import which
from subprocess import run
import sys
from tempfile import TemporaryDirectory

from ..offline_operator_paired_ack.handoff import PairedReviewerHandoff
from ..offline_operator_wire.review_evidence import Binding, Capture, assemble
from ..offline_operator_wire.synthetic_custody import DisposableSlot, Member, Seal
from ..system_one_recipient_stdio.recipient import canonical

HERE = Path(__file__).resolve().parent
RECIPIENT = HERE.parent / "system_one_recipient_stdio" / "recipient.py"
ORACLE_PIN = "f9073276fd49f0aea4d0fe9322dd9acbdf78276d5c2d2c65f5b74e64271c6913"
NEUTRAL = b"OrderGuard | Synthetic same-job result unavailable.\n"
ARMS = ("positive", "wrong_job", "wrong_cut", "readback_lost")
ROLES = ("lineage", "pickup", "system_one", "callback", "recipient")
SCOPED = ("scope", "review", "job_id", "notice_id", "current_cut")


def raw(obj):
    return json.dumps(obj, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()


def sha(data):
    return sha256(data).hexdigest()


def need(value):
    if not value:
        raise ValueError("synthetic boundary withheld")


@dataclass(frozen=True)
class Observation:
    frame: bytes
    trace: bytes
    accepted: bytes
    exit: int


@dataclass(frozen=True)
class Outcome:
    stdout: bytes
    recipients: int
    observed: bool
    paired_reads: int
    intake_calls: int


def observe(offer):
    inbound = raw(offer["view"])
    enrollment = raw(offer["enrollment"])
    with TemporaryDirectory(prefix="og-inert-same-job-") as scratch, ExitStack() as pipes:
        file = Path(scratch) / "recipient.json"
        file.write_bytes(enrollment)
        trace_fd, trace_child = os.pipe()
        trace_reader = pipes.enter_context(os.fdopen(trace_fd, "rb"))
        trace_writer = pipes.enter_context(os.fdopen(trace_child, "wb"))
        ingress_fd, ingress_child = os.pipe()
        ingress_reader = pipes.enter_context(os.fdopen(ingress_fd, "rb"))
        ingress_writer = pipes.enter_context(os.fdopen(ingress_child, "wb"))
        need(len(inbound) <= os.fpathconf(ingress_child, "PC_PIPE_BUF") and
             256 <= os.fpathconf(trace_child, "PC_PIPE_BUF"))
        result = run([sys.executable, "-I", "-S", "-B", str(RECIPIENT), "--enrollment", str(file),
                      "--enrollment-sha256", sha(enrollment), "--run-id", offer["enrollment"]["run_id"],
                      "--trace-fd", str(trace_child), "--accepted-ingress-fd", str(ingress_child)],
                     input=inbound, capture_output=True, pass_fds=(trace_child, ingress_child), timeout=4,
                     cwd=scratch, env={"LC_ALL": "C", "TMPDIR": scratch})
        need(result.returncode == 0 and not result.stderr)
        # Child is waited; one small complete write per pipe. Close parent's
        # copies of the two writers before checking bounded EOF.
        trace_writer.close()
        ingress_writer.close()
        t, i = trace_reader.read(257), ingress_reader.read(len(inbound) + 1)
        need(t and sha(t) == offer["trace_sha256"] and inbound == i and sha(result.stdout) == offer["stdout_sha256"])
        trace = canonical(t)
        need(trace == dict(run_id=offer["enrollment"]["run_id"], input_sha256=sha(inbound), bytes_read=len(inbound)))
        return Observation(result.stdout, t, i, result.returncode)


def sealed_join(observation, target):
    full = canonical(observation.frame)
    logged = canonical(observation.trace)
    enrolled = target["enrollment"]
    have = {k: full[k] for k in SCOPED}
    want = {k: enrolled[k] for k in SCOPED}
    need(raw(have) == raw(want) and logged["run_id"] == enrolled["run_id"])
    need(sha(observation.accepted) == logged["input_sha256"] == enrolled["wire_sha256"]
         and sha(observation.frame) == target["stdout_sha256"] and sha(observation.trace) == target["trace_sha256"])
    need(observation.exit == 0 and full["status"] == "VERIFIED_PICKUP"
         and full["evidence_only"] is True and full["authorizes_action"] is False)
    return full


def paired(observation, frozen, *, lose_readback, count):
    target = frozen["positive"]
    trace = canonical(observation.trace)
    run_id = trace["run_id"]
    binding = Binding(run_id, "healthy", frozen["plan_sha256"], frozen["inventory_sha256"])
    # The non-recipient roles are placeholders, not observed executions.
    # The exact actual child stdout and ingress/run trace are the binding used here.
    teardown = raw(dict(schema="og.synthetic-teardown-observation/v1", run=run_id, case="healthy",
                        state="fiction-only-not-teardown-proof", trace_sha256=sha(observation.trace),
                        accepted_ingress_sha256=sha(observation.accepted), recipient_stdout_sha256=sha(observation.frame)))
    inputs = tuple(Capture(binding, role, f"fixture-event-{i}", f"fixture-actor-{i}",
                           observation.exit if role == "recipient" else 0,
                           observation.frame if role == "recipient" else ("fixture placeholder: " + role).encode())
                   for i, role in enumerate(ROLES))
    private = assemble(binding, inputs, inventory_after=binding.inventory_sha256, teardown_receipt_sha256=sha(teardown))
    m = frozen["seal"]
    seal = Seal(target["enrollment"]["run_id"], "healthy", "fixture-producer", "fixture-reader",
                Member(**m["observations"]), Member(**m["teardown"]))
    with DisposableSlot(seal) as slot:
        slot.offer(seal.sender, BytesIO(private), BytesIO(teardown))
        def reopen(peer, expected):
            count()
            output = slot.reader().reopen(peer, expected)
            if lose_readback:
                raise ValueError("invented reply loss")
            return output
        handoff = PairedReviewerHandoff(seal, reopen)
        return handoff.confirm(seal.reviewer, handoff.offer)


def public(full, expected):
    cut = full["current_cut"]
    card = dict(kind="evidence", headline="Pending · verified current evidence.", committed_seq=cut["committed_seq"],
                effective_tick=cut["effective_tick"],
                required=[{k: row[k] for k in ("start", "end", "quote")} for row in full["required"]])
    node = which("node")
    need(node)
    with TemporaryDirectory(prefix="og-inert-intake-") as scratch:
        result = run([node, str(HERE / "intake.mjs")], input=raw(card)+b"\n", capture_output=True, timeout=4,
                     cwd=scratch, env={"LC_ALL": "C", "TMPDIR": scratch})
    need(result.returncode == 0 and not result.stderr and sha(result.stdout) == expected)
    return result.stdout


def exercise(arm):
    recipients = paired_reads = intake_calls = 0
    observed = False
    def count():
        nonlocal paired_reads
        paired_reads += 1
    try:
        need(arm in ARMS)
        payload = (HERE / "frozen.json").read_bytes()
        need(len(payload) <= 32768 and sha(payload) == ORACLE_PIN)
        frozen = canonical(payload)
        selected = "positive" if arm == "readback_lost" else arm
        recipients += 1
        witness = observe(frozen[selected])
        observed = True
        full = sealed_join(witness, frozen["positive"])  # neither candidate selects the target
        need(paired(witness, frozen, lose_readback=arm == "readback_lost", count=count))
        intake_calls += 1
        return Outcome(public(full, frozen["rendered_sha256"]), recipients, observed, paired_reads, intake_calls)
    except Exception:
        return Outcome(NEUTRAL, recipients, observed, paired_reads, intake_calls)
