"""Offer one enrolled pending invalidation to a local OpenCode session queue."""
import argparse
import json
from pathlib import Path

from .delivery import offer


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    actions = p.add_subparsers(dest="action", required=True)
    cli = actions.add_parser("offer", allow_abbrev=False)
    cli.add_argument("--enrollment", type=Path, required=True)
    cli.add_argument("--enrollment-sha256", required=True)
    cli.add_argument("--subscription", type=Path, required=True)
    cli.add_argument("--inbox", type=Path, required=True)
    args = p.parse_args(argv)
    result = offer(args.enrollment, args.enrollment_sha256, args.subscription, args.inbox)
    print(json.dumps(result, sort_keys=True, separators=(",", ":")))
    return 0 if result["status"] == "HOST_ADMITTED" else 2


if __name__ == "__main__":
    raise SystemExit(main())
