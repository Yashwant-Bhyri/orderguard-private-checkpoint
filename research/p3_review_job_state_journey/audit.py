"""Count untouched original ops and enforce the disposable SQLite boundary."""
import json
import os
from pathlib import Path
import runpy
import sys

from ..memory_book_shards import entrypoints
from ..memory_native_required_delivery import delivery
from ..memory_publication import publisher
from ..memory_required_context import inbox

CLI = "research.p3_review_job_state.state"


def main():
    database = Path(sys.argv.pop(1)).resolve(strict=True)
    allow_job_write = sys.argv.pop(1) == "1"
    observed = {"stock_current_reads": 0, "stock_inbox_inventory": 0, "sqlite_read_only": 0,
                "disposable_job_write_connections": 0}
    current, inventory = entrypoints.read_shard.__code__, inbox.list_events.__code__
    blocked = {fn.__code__ for fn in (inbox.observe, inbox.acknowledge, inbox.record_observation, publisher.publish,
                                      entrypoints.publish_shard, delivery.offer)}

    def profile(frame, kind, _):
        if kind != "call":
            return
        if frame.f_code in blocked:
            raise AssertionError("mutation or delivery invoked from observer")
        if frame.f_code is current:
            observed["stock_current_reads"] += 1
        if frame.f_code is inventory:
            observed["stock_inbox_inventory"] += 1

    def audit(name, args):
        if name == "sqlite3.connect":
            uri = str(args[0])
            if uri.startswith("file:") and uri.endswith("?mode=ro"):
                observed["sqlite_read_only"] += 1
            elif allow_job_write and uri == database.as_uri() + "?mode=rw":
                observed["disposable_job_write_connections"] += 1
            else:
                raise AssertionError("observer SQLite open outside permission")
        if name == "open" and args[2] & (os.O_WRONLY | os.O_RDWR | os.O_CREAT | os.O_TRUNC | os.O_APPEND):
            raise AssertionError("observer tried a Python write open")
        if name.startswith(("socket.", "subprocess.")) or name in {
                "os.mkdir", "os.rmdir", "os.chmod", "os.chown", "os.remove", "os.rename", "os.truncate",
                "os.link", "os.symlink"}:
            raise AssertionError("observer attempted external I/O or a filesystem mutation")

    sys.addaudithook(audit)
    sys.setprofile(profile)
    sys.argv[0] = CLI
    try:
        runpy.run_module(CLI, run_name="__main__", alter_sys=True)
    finally:
        sys.setprofile(None)
        print(json.dumps(observed, sort_keys=True), file=sys.stderr)


if __name__ == "__main__":
    main()
