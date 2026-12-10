"""Monitor the actual pickup CLI's scoped SQL and post-proof sample (no handler replacement)."""
import json
import os
from pathlib import Path
import runpy
import sqlite3
import sys

from ..decision_memory_routes import routes
from ..memory_book_shards import entrypoints
from ..memory_native_required_delivery import delivery
from ..memory_publication import publisher
from ..memory_required_context import inbox
from ..p3_review_job_state import state

MODULE = "research.p3_review_job_pickup.read"
MARK = b"actual-c3-proof-returned\n"


def main():
    job_path = Path(sys.argv.pop(1)).resolve(strict=True).as_uri()
    inbox_path = Path(sys.argv.pop(1)).resolve(strict=True).as_uri()
    exact_job, exact_id, pause_digest = (sys.argv.pop(1) for _ in range(3))
    if any("'" in x for x in (exact_job, exact_id)):
        raise RuntimeError("unexpected scoped identity syntax")
    traces = {"current_reads": 0, "scoped_job_connections": 0, "inbox_connections": 0, "all_ro": 0,
              "pending_selects": 0, "completion_selects": 0, "notice_selects": 0, "job_transactions": 0}
    violations = []
    expected_sql = {
        f"select event,seq,head,receipt from pending where job='{exact_job}'": "pending_selects",
        f"select receipt from completion where job='{exact_job}'": "completion_selects",
        f"select event_id,seq,head,tick,reason,acknowledged from events where event_id='{exact_id}'": "notice_selects",
    }
    writes = {f.__code__ for f in (entrypoints.publish_shard, publisher.publish, inbox.observe,
                                    inbox.record_observation, inbox.acknowledge, delivery.offer,
                                    state.admit, state.initialize, routes.Store.reopen, routes.Store._reopen)}

    def on_sql(statement, location):
        statement = " ".join(statement.strip().lower().split())
        expected_class = expected_sql.get(statement)
        if statement == "begin" and location == "job":
            traces["job_transactions"] += 1
        elif statement == "pragma journal_mode" and location == "job":
            pass
        elif expected_class is not None and ((location == "notice") == (expected_class == "notice_selects")):
            traces[expected_class] += 1
        else:
            violations.append(location)

    def on_profile(frame, when, result):
        code = frame.f_code
        if when == "call":
            if code in writes:
                raise AssertionError("pickup called forbidden mutation/admission or transport API")
            if code is entrypoints.read_shard.__code__:
                traces["current_reads"] += 1
        if when != "return":
            return
        if code is state.open_state.__code__ and isinstance(result, sqlite3.Connection):
            result.set_trace_callback(lambda s: on_sql(s, "job"))
        if code is inbox._connect.__code__ and isinstance(result, sqlite3.Connection):
            result.set_trace_callback(lambda s: on_sql(s, "notice"))
        if code is entrypoints.read_shard.__code__ and pause_digest != "-":
            if (type(result) is not dict or result.get("status") != "RESOLVED"
                    or result["packet"]["receipt_sha256"] != pause_digest):
                raise AssertionError("staged barrier did not follow a genuine expected resolved C3 proof")
            os.write(2, MARK)
            if os.read(0, 1) != b"R":
                raise AssertionError("independent controller did not release verified observer")

    def audit(name, args):
        if name == "sqlite3.connect":
            text = str(args[0])
            if not text.startswith("file:") or not text.endswith("?mode=ro"):
                raise AssertionError("non-read-only SQLite handle from observer")
            traces["all_ro"] += 1
            traces["scoped_job_connections"] += int(text == job_path + "?mode=ro")
            traces["inbox_connections"] += int(text == inbox_path + "?mode=ro")
        if name == "open" and args[2] & (os.O_WRONLY | os.O_RDWR | os.O_CREAT | os.O_APPEND | os.O_TRUNC):
            raise AssertionError("observer attempted write file open")
        if name.startswith(("socket.", "subprocess.")) or name in {
                "os.remove", "os.rename", "os.mkdir", "os.rmdir", "os.link", "os.symlink", "os.chmod",
                "os.truncate", "os.chown"}:
            raise AssertionError("observer attempted external or mutating operation")

    sys.addaudithook(audit)
    sys.setprofile(on_profile)
    sys.argv[0] = MODULE
    try:
        runpy.run_module(MODULE, run_name="__main__", alter_sys=True)
    finally:
        sys.setprofile(None)
        if violations:
            raise AssertionError("unexpected or unscoped SQL statement on audited SQLite connection")
        print(json.dumps(traces, sort_keys=True), file=sys.stderr)


if __name__ == "__main__":
    main()
