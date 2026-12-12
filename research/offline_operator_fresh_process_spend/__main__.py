"""Fixture-only entrypoint; stdout is a literal projection or the fixed neutral line."""
import sys

from ..offline_operator_independent_cli.__main__ import Args
from ..offline_operator_same_job_fixture.journey import NEUTRAL
from .journey import exercise


def main(argv=None):
    parser = Args(allow_abbrev=False, add_help=False)
    parser.add_argument("--synthetic-test", required=True, action="store_true")
    for key in ("state-config", "state-config-sha256", "expected", "expected-sha256", "offer", "offer-sha256"):
        parser.add_argument("--" + key, required=True)
    parser.add_argument("--observer-fd", type=int)
    parser.add_argument("--pause", choices=("after-spend", "before-reply"))
    parser.add_argument("--replay-ack")
    parser.add_argument("--replay-ack-sha256")
    try:
        result = exercise(parser.parse_args(argv))
    except ValueError:
        result = NEUTRAL
    sys.stdout.buffer.write(result)
    return 2 if result == NEUTRAL else 0


if __name__ == "__main__":
    raise SystemExit(main())
