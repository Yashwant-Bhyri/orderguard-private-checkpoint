"""Fixed-scope CLI for detached fictional test manifests only."""
import argparse
import sys

from .entry import MODES, NEUTRAL, exercise


class Args(argparse.ArgumentParser):
    def error(self, _message):
        raise ValueError("synthetic input unavailable")


def main(argv=None):
    parser = Args(allow_abbrev=False, add_help=False)
    parser.add_argument("--synthetic-test", required=True, action="store_true")
    parser.add_argument("--expected", required=True)
    parser.add_argument("--expected-sha256", required=True)
    parser.add_argument("--offer", required=True)
    parser.add_argument("--offer-sha256", required=True)
    parser.add_argument("--ack-mode", choices=MODES, default="readback")
    try:
        args = parser.parse_args(argv)
        result = exercise(args.expected, args.expected_sha256, args.offer, args.offer_sha256, args.ack_mode).stdout
    except ValueError:
        result = NEUTRAL
    sys.stdout.buffer.write(result)
    return 2 if result == NEUTRAL else 0


if __name__ == "__main__":
    raise SystemExit(main())
