"""Instrument one disposable cohort child without replacing its writes or output."""
import argparse
import os
import signal
import sys

from ..memory_context_cohort import cli
from ..memory_required_context import inbox

MARKER = b"committed\n"


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    p.add_argument("--barrier-fd", type=int, required=True)
    p.add_argument("--expect-consumer", required=True)
    p.add_argument("observe_args", nargs=argparse.REMAINDER)
    args = p.parse_args(argv)
    if args.barrier_fd < 3 or args.observe_args[:1] != ["--"]:
        p.error("a separate test pipe and explicit observer flags are required")
    code = inbox.record_observation.__code__

    def profile(frame, event, result):
        if event != "return" or frame.f_code is not code:
            return
        if (frame.f_locals["subscription"].consumer != args.expect_consumer
                or not isinstance(result, dict) or result.get("status") != "INVALIDATION_QUEUED"
                or not result.get("event") or result["event"].get("delivery_state") != "PENDING"):
            raise RuntimeError("first inbox write was not the planned newly queued notice")
        # Function return is after the untouched COMMIT and finally: db.close().
        # Keep this probe off stock stdout and pause before the cohort can proceed.
        sys.setprofile(None)
        try:
            if os.write(args.barrier_fd, MARKER) != len(MARKER):
                raise RuntimeError("incomplete barrier signal")
        finally:
            os.close(args.barrier_fd)
        while True:
            signal.pause()

    sys.setprofile(profile)
    try:
        result = cli.main(["observe", *args.observe_args[1:]])
    finally:
        sys.setprofile(None)
    raise RuntimeError(f"stock observe exited {result} without reaching the test barrier")


if __name__ == "__main__":
    main()
