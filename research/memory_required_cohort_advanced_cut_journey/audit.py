"""Observe actual inbox calls and statement families during the stock lag read."""
from collections import Counter, defaultdict
import json
import runpy
import sqlite3
import sys

from ..memory_required_context import inbox

CLI = "research.memory_context_cohort.cli"


def main():
    counters = defaultdict(Counter)
    record = inbox.record_observation.__code__
    connect = inbox._connect.__code__

    def profile(frame, phase, result):
        if phase == "call" and frame.f_code is record:
            name = frame.f_locals["subscription"].consumer
            counters[name]["record_calls"] += 1
        elif (phase == "return" and frame.f_code is connect and isinstance(result, sqlite3.Connection)
              and frame.f_locals["write"]):
            name = frame.f_locals["subscription"].consumer

            def trace(statement):
                # Never store SQL text, parameter values, paths, or pins.
                verb = statement.strip().split(None, 1)[0].upper()
                if verb in {"BEGIN", "COMMIT", "UPDATE", "INSERT", "DELETE", "REPLACE", "ROLLBACK"}:
                    counters[name][verb.lower()] += 1

            result.set_trace_callback(trace)

    sys.argv = [CLI, *sys.argv[1:]]
    sys.setprofile(profile)
    try:
        runpy.run_module(CLI, run_name="__main__", alter_sys=True)
    finally:
        sys.setprofile(None)
        print(json.dumps(counters, sort_keys=True), file=sys.stderr)


if __name__ == "__main__":
    main()
