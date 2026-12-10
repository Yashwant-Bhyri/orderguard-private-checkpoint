"""Host-only required-context cohort observation; never evidence or action."""
import argparse
import json
from pathlib import Path

from .cohort import observe


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    sub = p.add_subparsers(dest="action", required=True)
    cmd = sub.add_parser("observe", allow_abbrev=False)
    cmd.add_argument("--layout", type=Path, required=True)
    cmd.add_argument("--cohort", type=Path, required=True)
    cmd.add_argument("--cohort-sha256", required=True)
    cmd.add_argument("--effective-tick", type=int, required=True)
    args = p.parse_args(argv)
    result = observe(args.cohort, args.cohort_sha256, args.layout, args.effective_tick)
    print(json.dumps(result, sort_keys=True, separators=(",", ":")))
    return 0 if result["status"] == "COHORT_OBSERVED" else 2


if __name__ == "__main__":
    raise SystemExit(main())
