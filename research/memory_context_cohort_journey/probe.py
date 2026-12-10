"""Count actual source reads in the cohort CLI without changing its results."""

import json
import runpy
import sys

from ..decision_memory_routes import routes
from ..memory_native_tool.server import ReadOnlyStore

CLI = "research.memory_context_cohort.cli"


def main():
    calls = {"source_connection_opens": 0, "source_snapshot_begins": 0, "prefix_calls": 0}
    init = ReadOnlyStore.__init__.__code__
    prefix = routes.Store._prefix.__code__

    def trace(sql):
        if sql.lstrip().upper().startswith("BEGIN"):
            calls["source_snapshot_begins"] += 1

    def profile(frame, event, _arg):
        if event == "call" and frame.f_code is prefix:
            calls["prefix_calls"] += 1
        if event == "return" and frame.f_code is init:
            # Retain the original connection and SQLite semantics. This only
            # adds a read observer after construction, before BEGIN.
            db = frame.f_locals["self"].db
            db.set_trace_callback(trace)
            calls["source_connection_opens"] += 1

    sys.setprofile(profile)
    try:
        runpy.run_module(CLI, run_name="__main__", alter_sys=True)
    finally:
        sys.setprofile(None)
        print(json.dumps(calls, sort_keys=True), file=sys.stderr)


if __name__ == "__main__":
    main()
