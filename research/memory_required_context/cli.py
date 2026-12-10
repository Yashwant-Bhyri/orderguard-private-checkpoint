"""Host-only local required-context invalidation; never grants evidence reuse."""
import argparse
import json
from pathlib import Path
import sqlite3

from . import inbox


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    sub = p.add_subparsers(dest="action", required=True)
    for name in ("observe", "inbox", "ack"):
        cmd = sub.add_parser(name, allow_abbrev=False)
        cmd.add_argument("--subscription", type=Path, required=True)
        cmd.add_argument("--subscription-sha256", required=True)
        cmd.add_argument("--inbox", type=Path, required=True)
        if name == "observe":
            cmd.add_argument("--layout", type=Path, required=True)
            cmd.add_argument("--effective-tick", type=int, required=True)
        elif name == "ack":
            cmd.add_argument("--event-id", required=True)
    args = p.parse_args(argv)
    try:
        pin = inbox.load_subscription(args.subscription, args.subscription_sha256)
        if args.action == "observe":
            result = inbox.observe(args.inbox, pin, args.layout, args.effective_tick)
        elif args.action == "ack":
            result = inbox.acknowledge(args.inbox, pin, args.event_id)
        else:
            result = inbox.list_events(args.inbox, pin)
    except (OSError, ValueError, TypeError, sqlite3.Error):
        result = inbox._result("REFUSED")
    print(json.dumps(result, sort_keys=True, separators=(",", ":")))
    return 2 if result["status"] in ("OBSERVATION_UNAVAILABLE", "REFUSED") else 0


if __name__ == "__main__":
    raise SystemExit(main())
