"""Read-only observer of the authentic display CLI, without replacement handlers."""
import json
import os
import runpy
import sys

from ..memory_book_shards import entrypoints
from ..memory_native_required_delivery import delivery
from ..memory_publication import publisher
from ..memory_required_context import inbox

CLI = "research.p3_complete_evidence_offline.display"


def main():
    count = {"fresh_reads": 0, "inventory_reads": 0, "sqlite_connections_read_only": 0}
    read, inventory = entrypoints.read_shard.__code__, inbox.list_events.__code__
    forbidden = {fun.__code__ for fun in (entrypoints.publish_shard, publisher.publish, inbox.acknowledge,
                                          inbox.observe, inbox.record_observation, delivery.offer)}

    def profile(frame, event, _value):
        if event == "call":
            code = frame.f_code
            if code in forbidden:
                raise AssertionError("observer invoked a mutation or native transport API")
            if code is read:
                count["fresh_reads"] += 1
            if code is inventory:
                count["inventory_reads"] += 1

    def protect(event, args):
        if event == "sqlite3.connect":
            locator = str(args[0])
            if not locator.startswith("file:") or "mode=ro" not in locator:
                raise AssertionError("observer SQLite connection not explicitly read-only")
            count["sqlite_connections_read_only"] += 1
        if event == "open" and args[2] & (os.O_WRONLY | os.O_RDWR | os.O_CREAT | os.O_TRUNC | os.O_APPEND):
            raise AssertionError("observer attempted an open for writing")
        if event.startswith(("socket.", "subprocess.")) or event in {
                "os.rename", "os.remove", "os.rmdir", "os.mkdir", "os.truncate", "os.chmod", "os.chown",
                "os.link", "os.symlink"}:
            raise AssertionError("observer attempted external I/O or volume mutation")

    sys.addaudithook(protect)
    sys.setprofile(profile)
    sys.argv = [CLI, *sys.argv[1:]]
    try:
        runpy.run_module(CLI, run_name="__main__", alter_sys=True)
    finally:
        sys.setprofile(None)
        print(json.dumps(count, sort_keys=True), file=sys.stderr)


if __name__ == "__main__":
    main()
