"""Disposable process entry points for the synchronized fictional publication scenario."""

from dataclasses import asdict
import json
from pathlib import Path
import sqlite3
import sys

from ..memory_native_tool.server import Frontier, load_enrollment
from ..memory_publication.publisher import publish
from ..memory_source_intake.intake import Enrollment, Event, Intake, Span, routes


def send(value):
    print(json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")), flush=True)


def receive(command):
    if sys.stdin.readline().strip() != command:
        raise RuntimeError("fixture barrier was not explicitly released")


def publisher(spec):
    def barrier():
        send({"event": "before_replace"})
        receive("replace")

    enrolled = load_enrollment(Path(spec["enrollment"]), spec["enrollment_sha256"])
    result = publish(Path(spec["db"]), enrolled, Path(spec["publication"]), Frontier(**spec["target"]),
                     expected_previous_sha256=spec["previous"], initialize=spec["initialize"],
                     before_replace=barrier if spec["pause"] else None)
    send({"event": "publisher_result", **asdict(result)})
    return 0


def try_other_writer(spec):
    # Use the same shared SQLite file from a separate process. Only exercise the
    # lock, never mutate or infer process throughput from the timeout.
    with sqlite3.connect(spec["db"], timeout=0.075, isolation_level=None) as db:
        try:
            db.execute("BEGIN IMMEDIATE")
        except sqlite3.OperationalError as e:
            if getattr(e, "sqlite_errorcode", None) != sqlite3.SQLITE_BUSY:
                raise
            send({"event": "writer_lock_observed", "status": "SQLITE_BUSY"})
        else:
            db.rollback()
            send({"event": "writer_lock_observed", "status": "ACQUIRED"})
    return 0


def grow_background(spec):
    scope = routes.Scope(**spec["scope"])
    producer = spec["producer"]
    index = 0
    with Intake(Path(spec["db"]), Enrollment(scope, producer)) as svc:
        for block in range(spec["batches"]):
            receive("grow")
            for _ in range(spec["batch_size"]):
                index += 1
                body = f"Fictional third-desk route archive {index:03d}."
                raw = body.encode()
                key = f"noise-{index:04d}"
                event = Event(scope, producer, key, key, "source", body,
                              Span(0, len(raw), routes.sha(raw)))
                if svc.ingest(event).status != "APPLIED":
                    raise RuntimeError("background append did not apply")
            committed = svc.store.capture(scope, spec["effective"]).committed_seq
            if committed != index:
                raise RuntimeError("wrong background watermark")
            send({"event": "growth_committed", "batch": block + 1, "committed_seq": committed})
    return 0


if __name__ == "__main__":
    fn = {"publish": publisher, "contend": try_other_writer, "grow": grow_background}[sys.argv[1]]
    raise SystemExit(fn(json.loads(sys.argv[2])))
