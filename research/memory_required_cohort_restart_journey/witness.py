"""Pause the original cohort CLI at one observed post-inbox return."""
import argparse
import os
import runpy
import signal
import sys

from ..memory_required_context import inbox

CLI = "research.memory_context_cohort.cli"
MARKER = b"first-inbox-operation-returned\n"


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--first", required=True)
    p.add_argument("stock", nargs=argparse.REMAINDER)
    args = p.parse_args()
    stock = args.stock[1:] if args.stock and args.stock[0] == "--" else args.stock
    if not stock or stock[0] != "observe":
        raise RuntimeError("missing stock observe argv")
    body = inbox.record_observation.__code__

    def profile(frame, event, value):
        if event == "return" and frame.f_code is body:
            if (frame.f_locals["subscription"].consumer != args.first or type(value) is not dict
                    or value.get("status") != "INVALIDATION_QUEUED"):
                raise RuntimeError("first inbox did not finish the expected write")
            # This is a profile return after the original function's finally
            # closed its connection. Never let the parent cohort frame resume.
            sys.setprofile(None)
            os.write(2, MARKER)
            while True:
                signal.pause()

    sys.argv = [CLI, *stock]
    sys.setprofile(profile)
    try:
        runpy.run_module(CLI, run_name="__main__", alter_sys=True)
    finally:
        sys.setprofile(None)


if __name__ == "__main__":
    main()
