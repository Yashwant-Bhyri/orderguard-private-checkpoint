"""Read-only comparison of a synthetic #21 receipt and optional pinned observation."""
from argparse import Action, ArgumentParser
from datetime import datetime
from hashlib import sha256
import json
import os
import re
import stat
import sys

SUBJECT_COMMIT = "f43accc914234b6280fecd27df790223f042be91"
SUBJECT_TREE = "9788f263b695d517a0c92de5143655ced68ffb52"
COMMAND = ("node", "research/offline_operator_same_book/rehearse.mjs")
RECEIPT_BYTES = 3169
RECEIPT_SHA256 = "3af78d6abf51e638e5ef48b565ca56e7e658b02d058619906e0bd99bb76acc12"
OBSERVATION_LIMIT = 4096
SCHEMA = "og.synthetic-offline-replay-observation/v1"
HEX = re.compile(r"[0-9a-f]{64}\Z")
INVOCATION = re.compile(r"[a-zA-Z0-9][a-zA-Z0-9_-]{7,63}\Z")
VERSION = re.compile(r"v?[0-9]{1,4}\.[0-9]{1,4}\.[0-9]{1,4}\Z")
UTC = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}Z\Z")
KEYS = frozenset({
    "schema", "subject_commit", "subject_tree", "command", "invocation_id",
    "observed_utc", "observer_id", "node", "python", "exit_code", "signal", "stderr_bytes",
    "stdout_bytes", "stdout_sha256",
})
EXIT = {"unverified": 2, "matches_fixture": 3, "matches_pinned_observation": 0}


def digested(raw):
    return sha256(raw).hexdigest()


def matches(pattern, value):
    return isinstance(value, str) and pattern.fullmatch(value) is not None


def runtime_identity(value):
    return (
        isinstance(value, dict) and set(value) == {"sha256", "version"}
        and matches(HEX, value["sha256"]) and matches(VERSION, value["version"])
    )


def utc_form(value):
    if not matches(UTC, value):
        return False
    try:
        datetime.strptime(value, "%Y-%m-%dT%H:%M:%SZ")
        return True
    except ValueError:
        return False


def integer_is(value, expected):
    return type(value) is int and value == expected


def matches_record(raw, expected_invocation, length, digest):
    try:
        record = json.loads(raw.decode("ascii"))
        # Canonical equality rejects duplicate keys, padding, alternate numeric
        # spellings and reordered keys, including inside runtime identities.
        canonical = json.dumps(
            record, ensure_ascii=True, allow_nan=False, sort_keys=True,
            separators=(",", ":"),
        ).encode("ascii") + b"\n"
    except (ValueError, RecursionError):
        return False
    return (
        canonical == raw and isinstance(record, dict) and set(record) == KEYS
        and record["schema"] == SCHEMA
        and record["subject_commit"] == SUBJECT_COMMIT
        and record["subject_tree"] == SUBJECT_TREE
        and record["command"] == list(COMMAND)
        and record["invocation_id"] == expected_invocation
        and matches(INVOCATION, record["observer_id"])
        and utc_form(record["observed_utc"])
        and runtime_identity(record["node"]) and runtime_identity(record["python"])
        and integer_is(record["exit_code"], 0) and record["signal"] is None
        and integer_is(record["stderr_bytes"], 0)
        and integer_is(record["stdout_bytes"], length)
        and record["stdout_sha256"] == digest
    )


def decide(receipt, observation=None, expected_digest=None, expected_invocation=None):
    if len(receipt) != RECEIPT_BYTES or not receipt.endswith(b"\n"):
        return "unverified"
    digest = digested(receipt)
    if digest != RECEIPT_SHA256:
        return "unverified"
    if observation is None and expected_digest is None and expected_invocation is None:
        return "matches_fixture"
    if (
        observation is None or not (1 <= len(observation) <= OBSERVATION_LIMIT)
        or not matches(HEX, expected_digest) or not matches(INVOCATION, expected_invocation)
        or digested(observation) != expected_digest
        or not matches_record(observation, expected_invocation, len(receipt), digest)
    ):
        return "unverified"
    return "matches_pinned_observation"


def read_bounded(path, limit):
    # The CLI only reads local regular files; do not block on a FIFO, follow a
    # final-component link, or load an unbounded input. Paths are not echoed.
    fd = os.open(path, os.O_RDONLY | os.O_NONBLOCK | os.O_NOFOLLOW)
    with os.fdopen(fd, "rb") as file:
        info = os.fstat(file.fileno())
        if not stat.S_ISREG(info.st_mode) or info.st_size > limit:
            raise ValueError("not a bounded regular file")
        data = file.read(limit + 1)
        if len(data) > limit:
            raise ValueError("file exceeded bound")
        return data


class Once(Action):
    def __call__(self, parser, namespace, value, option_string=None):
        if getattr(namespace, self.dest, None) is not None:
            raise ValueError("duplicate option")
        setattr(namespace, self.dest, value)


class ScreenedParser(ArgumentParser):
    def error(self, message):
        raise ValueError("invalid arguments")


def main(argv=None):
    parser = ScreenedParser(description=__doc__, allow_abbrev=False, add_help=False)
    parser.add_argument("receipt")
    parser.add_argument("--observation", action=Once)
    parser.add_argument("--expected-observation-sha256", action=Once)
    parser.add_argument("--expected-invocation", action=Once)
    try:
        args = parser.parse_args(argv)
        supplied = (args.observation, args.expected_observation_sha256, args.expected_invocation)
        if any(value is not None for value in supplied) and not all(supplied):
            raise ValueError("observation options must be supplied together")
        receipt = read_bounded(args.receipt, RECEIPT_BYTES)
        observation = read_bounded(args.observation, OBSERVATION_LIMIT) if args.observation else None
        verdict = decide(receipt, observation, args.expected_observation_sha256, args.expected_invocation)
    except (AttributeError, OSError, ValueError):
        verdict = "unverified"
    sys.stdout.write(json.dumps({"verdict": verdict}, separators=(",", ":")) + "\n")
    return EXIT[verdict]


if __name__ == "__main__":
    raise SystemExit(main())
