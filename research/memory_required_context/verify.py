"""One local durable required-context outcome check through host CLI processes."""
from dataclasses import asdict
import json
from pathlib import Path
import subprocess
import sys
import tempfile

from ..decision_memory_routes import routes
from ..memory_book_shards import registry
from ..memory_native_tool import server as native
from ..memory_operator.verify import expect, need
from ..memory_source_intake.intake import Enrollment, Event, Intake
from ..memory_source_intake.verify import selected
from .inbox import SUBSCRIPTION


def context(action, base, *args, status, code=0):
    got = subprocess.run([sys.executable, "-B", "-m", "research.memory_required_context.cli",
                          action, *map(str, (*base, *args))], capture_output=True, timeout=20, check=False)
    need(got.returncode == code and not got.stderr, f"{action} did not exit {code}: {got.stdout!r}")
    reply = json.loads(got.stdout)
    need(reply["status"] == status and reply["authorizes_action"] is reply["authorizes_reuse"] is False,
         f"wrong status or authority: {reply!r}")
    need(not any(word in got.stdout for word in (b"quote", b"Fictional", b"packet")),
         "invalidation leaked source bytes or exposed an evidence packet")
    return reply


def scenario(root):
    live = root / "live"
    book = live / "nursery"
    book.mkdir(parents=True)
    writer = book / registry.WRITER
    fixture = root / "inbox"
    fixture.mkdir(mode=0o700)
    scope = routes.Scope("synthetic", "nursery", "g1")
    owner = Enrollment(scope, "fixture-publisher")

    def event(arrival, claim, kind, text, *, target=None, req=(), until=None):
        return Event(scope, owner.producer, arrival, claim, kind, text, selected(text, text),
                     effective_until=until, target_arrival_id=target, requires=req)

    before = [
        event("cap-old", "cap", "source", "Fictional cap 25."),
        event("review-old", "review", "decision", "Fictional review.", req=("cap-old",)),
        event("lease", "lease", "source", "Fictional expires after cut.", until=10),
        event("observer", "observe", "decision", "Fictional independent required basis.", req=("lease",)),
    ]
    after = [
        event("cap-new", "cap", "revision", "Fictional cap 15.", target="cap-old"),
    ]

    def apply(path, changes):
        with Intake(path, owner) as one:
            for e in changes:
                need(one.ingest(e).status == "APPLIED", "fixture event was not committed")
            cut = one.store.capture(scope, 2)
        return native.Frontier(cut.committed_seq, cut.head_sha256)

    old = apply(writer, before)
    amended = apply(root / "preflight.sqlite", before + after)
    with Intake(writer, owner) as one:
        dependent = one.read_current(2, ("review",), "cap", optional_limit=0, archive=True)
        observer = one.read_current(2, ("observe",), "cap", optional_limit=1, archive=True)
    need(dependent["status"] == observer["status"] == "RESOLVED"
         and observer["optional"][0]["arrival_id"] == "cap-old", "fixture omitted optional look-alike")

    enrollment = {"schema": native.ENROLLMENT_SCHEMA, "scope": asdict(scope), "producer": owner.producer,
                  "effective_tick": 2, "roots": ["review"], "query": "", "optional_limit": 0,
                  "byte_budget": 16384, "publications": [asdict(old), asdict(amended)]}
    raw = routes.raw_json(enrollment)
    (book / registry.ENROLLMENT).write_bytes(raw)
    layout = live / "layout.json"
    prepare = expect("prepare", ["--layout", layout, "--book", "book:nursery:" + routes.sha(raw)], 0, "PREPARED")
    layout_pin = prepare["layout_sha256"]
    pub_args = ["--layout", layout, "--layout-sha256", layout_pin, "--shard", "book"]

    def pub(frontier, cas):
        return expect("publish", pub_args + ["--sequence", frontier.committed_seq,
                      "--head-sha256", frontier.head_sha256, *cas], 0, "PUBLISHED")["publication_sha256"]

    def subscribe(consumer, receipt, name=None):
        raw = routes.raw_json({"schema": SUBSCRIPTION, "consumer": consumer,
                               "prior_receipt_sha256": receipt["receipt_sha256"],
                               "shard": "book", "layout_sha256": layout_pin})
        cfg = fixture / (consumer + ".json")
        cfg.write_bytes(raw)
        return ["--subscription", cfg, "--subscription-sha256", routes.sha(raw),
                "--inbox", fixture / ((name or consumer) + ".sqlite")]

    first, second = subscribe("dependent", dependent), subscribe("observer", observer)
    observe = ["--layout", layout, "--effective-tick"]
    need(context("inbox", first, status="INBOX")["events"] == [] and not first[-1].exists(),
         "peek implicitly created an inbox")
    first_pin = pub(old, ["--initialize"])
    _ = context("observe", first, *observe, 2, status="REQUIRED_UNCHANGED")
    _ = context("observe", second, *observe, 2, status="REQUIRED_UNCHANGED")
    need(apply(writer, after) == amended, "preflight cut mismatch")
    _ = context("observe", first, *observe, 2, status="OBSERVATION_UNAVAILABLE", code=2)
    need(context("inbox", first, status="INBOX")["events"] == [], "lag queued a guess")
    _ = pub(amended, ["--previous-sha256", first_pin])
    writer_before, pointer_before = writer.read_bytes(), (book / registry.PUBLICATION).read_bytes()
    affected = context("observe", first, *observe, 2, status="INVALIDATION_QUEUED")["event"]
    need(affected["reason"] == "SUPERSEDED_REQUIRED_DEPENDENCY"
         and affected["invalidated_frontier"] == asdict(amended)
         and affected["delivery_state"] == "PENDING", "wrong mandatory invalidation")
    _ = context("observe", second, *observe, 2, status="REQUIRED_UNCHANGED")
    need(context("inbox", second, status="INBOX")["events"] == [], "optional-look-alike consumer interrupted")
    need(context("inbox", first, status="INBOX")["events"] == [affected]
         and context("observe", first, *observe, 3, status="INVALIDATION_PENDING")["event"] == affected,
         "a fresh reader or same-frontier retry lost/duplicated pending event")
    intruder = subscribe("intruder", dependent, name="dependent")
    _ = context("ack", intruder, "--event-id", affected["event_id"], status="REFUSED", code=2)
    _ = context("ack", first, "--event-id", "f" * 64, status="REFUSED", code=2)
    acked = context("ack", first, "--event-id", affected["event_id"], status="INVALIDATION_ACKNOWLEDGED")["event"]
    need(acked == {**affected, "delivery_state": "ACKNOWLEDGED"}
         and context("observe", first, *observe, 3, status="INVALIDATION_ACKNOWLEDGED")["event"] == acked,
         "ack changed or restored the invalid receipt")
    _ = context("observe", second, *observe, 9, status="REQUIRED_UNCHANGED")
    expired = context("observe", second, *observe, 10, status="INVALIDATION_QUEUED")["event"]
    need(expired["reason"] == "MISSING_REQUIRED_CLAIM"
         and expired["invalidated_frontier"] == asdict(amended)
         and expired["observed_effective_tick"] == 10 and expired["event_id"] != affected["event_id"],
         "clock boundary without commit missed or mislabeled")
    _ = context("observe", second, *observe, 9, status="OBSERVATION_UNAVAILABLE", code=2)
    need(context("inbox", second, status="INBOX")["events"] == [expired]
         and writer.read_bytes() == writer_before and (book / registry.PUBLICATION).read_bytes() == pointer_before,
         "clock rewind changed inbox, writer, or publication")
    return {"schema": "og.memory-required-context.local-observation/v1",
            "supersession": affected["reason"], "clock_expiry": expired["reason"],
            "same_frontier_both": asdict(amended),
            "publication_lag_queued_nothing": True, "optional_lookalike_not_interrupted": True,
            "duplicate_observation_retained_exact_one_event": True, "fresh_process_retained_pending_and_ack": True,
            "wrong_consumer_and_event_ack_refused": True, "backward_clock_refused": True,
            "source_bytes_never_delivered": True, "ack_never_makes_receipt_usable": True,
            "source_writer_and_publication_byte_identical": True}


if __name__ == "__main__":
    with tempfile.TemporaryDirectory(prefix="og-required-context-") as work:
        print(json.dumps(scenario(Path(work).resolve()), sort_keys=True, indent=2))
