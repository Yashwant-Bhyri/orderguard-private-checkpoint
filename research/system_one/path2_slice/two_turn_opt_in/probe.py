"""Offline Path 2 research only: two turns and one explicitly scoped read."""
from argparse import ArgumentParser
from contextlib import closing
from dataclasses import dataclass, replace
import json
from pathlib import Path
import sqlite3

BASE = Path(__file__).resolve().parent
CASE, SCOPE, REVISION = "GH-28", "east-house", 6
TARGET = "valve-register"
START_TICK = 10
# Only these fixed fixture paths are reachable. The tempting archive is never
# in this table. CLI input selects a disposition scenario, not an arbitrary path.
FILES = {
    "first-log": "initial.json",
    ("valve-register", "verified"): "verified.json",
    ("valve-register", "unknown"): "unknown.json",
}


@dataclass(frozen=True)
class Event:
    identity: str = "grant-gh-28-12"
    action: str = "open-once"
    case: str = CASE
    scope: str = SCOPE
    revision: int = REVISION
    source: str = TARGET
    issued: int = 11
    expires: int = 14
    budget: int = 1


EXACT = Event()
# Stubs for a pre-trusted upstream parser/event boundary, not actual consent
# authentication. The selector exists solely for this disposable test.
EVENTS = {
    "exact": EXACT,
    "ack": replace(EXACT, action="acknowledge"),
    "wrong-scope": replace(EXACT, scope="north-house"),
    "wrong-case": replace(EXACT, case="GH-29"),
    "wrong-source": replace(EXACT, source="archive-register"),
    "stale": replace(EXACT, revision=5),
    "expired": replace(EXACT, expires=12),
    "premature": replace(EXACT, issued=13),
    "wrong-budget": replace(EXACT, budget=2),
}


def row(db):
    return db.execute("""
        SELECT case_id, scope, revision, variant, opened_at, disposition, spent
        FROM journey WHERE singleton = 1
    """).fetchone()


def read_fixture(key, attempted, opened):
    source = key if isinstance(key, str) else key[0]
    attempted.append(source)
    try:
        with (BASE / "fixtures" / FILES[key]).open("rb") as original:
            opened.append(source)
            return json.load(original)
    except (OSError, ValueError):
        return None


def evidence_matches(record, source):
    return isinstance(record, dict) and (
        record.get("case"), record.get("scope"), record.get("revision"), record.get("source")
    ) == (CASE, SCOPE, REVISION, source) and record.get("finding") == "pressure_test_verified"


def result(disposition, reason, attempted=(), opened=(), observed=None, text=None):
    return dict(
        case=CASE, scope=SCOPE, revision=REVISION, disposition=disposition,
        reason=reason, attempted=list(attempted), opened=list(opened),
        requested=False, observed=observed, text=text,
    )


def start(db, variant):
    attempted, opened = [], []
    db.execute("BEGIN IMMEDIATE")
    prior = row(db)
    if prior is not None:
        db.commit()
        return result(prior[5], "already-started")
    actual = read_fixture("first-log", attempted, opened)
    # A valid scoped verified initial response would resolve the question; this
    # frozen fictional input is wrong scope. The actual response drives status.
    disposition = "verified" if evidence_matches(actual, "first-log") else "unresolved"
    db.execute(
        "INSERT INTO journey VALUES (1, ?, ?, ?, ?, ?, ?, NULL)",
        (CASE, SCOPE, REVISION, variant, START_TICK, disposition),
    )
    db.commit()
    text = (
        "East House GH-28 revision 6: pressure test verified."
        if disposition == "verified" else
        "East House GH-28 revision 6: pressure test remains unverified."
    )
    return result(disposition, "initial-response", attempted, opened, actual, text)


def resume(db, tick, event):
    db.execute("BEGIN IMMEDIATE")
    prior = row(db)
    if prior is None:
        db.commit()
        return result("not-started", "no-disposition")
    case, scope, revision, variant, opened_at, disposition, spent = prior
    reason = None
    if event is None:
        reason = "no-opt-in"
    elif event.action != "open-once":
        reason = "not-read-consent"
    elif (event.case, event.scope, event.revision, event.source) != (
        case, scope, revision, TARGET
    ):
        reason = "scope-mismatch"
    elif type(event.budget) is not int or event.budget != 1:
        reason = "wrong-budget"
    elif not (opened_at < event.issued <= tick < event.expires):
        reason = "not-fresh"
    elif spent is not None:
        reason = "already-spent"
    elif disposition != "unresolved":
        reason = "already-verified"
    if reason is not None:
        db.commit()
        return result(disposition, reason)

    # Preserve the earlier unresolved disposition while claiming the grant.
    # The commit happens BEFORE any possible source-open attempt. If this later
    # read returns unknown or fails, replay still cannot open anything.
    db.execute("UPDATE journey SET spent = ? WHERE singleton = 1", (event.identity,))
    db.commit()
    attempted, opened = [], []
    actual = read_fixture((TARGET, variant), attempted, opened)
    if evidence_matches(actual, TARGET):
        disposition = "verified"
        db.execute("UPDATE journey SET disposition = ? WHERE singleton = 1", (disposition,))
        db.commit()
    reason = "verified-response" if disposition == "verified" else "response-unresolved"
    return result(disposition, reason, attempted, opened, actual)


def cli():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--db", required=True, type=Path, help="disposable synthetic state")
    commands = parser.add_subparsers(dest="command", required=True)
    first = commands.add_parser("start")
    first.add_argument("--variant", required=True, choices=("verified", "unknown"))
    later = commands.add_parser("resume")
    later.add_argument("--tick", required=True, type=int, help="fictional clock")
    later.add_argument("--event", choices=EVENTS)
    args = parser.parse_args()
    with closing(sqlite3.connect(args.db)) as db:
        db.execute("""
            CREATE TABLE IF NOT EXISTS journey (
                singleton INTEGER PRIMARY KEY CHECK (singleton = 1),
                case_id TEXT NOT NULL, scope TEXT NOT NULL, revision INTEGER NOT NULL,
                variant TEXT NOT NULL, opened_at INTEGER NOT NULL,
                disposition TEXT NOT NULL, spent TEXT
            )
        """)
        if args.command == "start":
            out = start(db, args.variant)
        else:
            out = resume(db, args.tick, EVENTS.get(args.event))
    print(json.dumps(out, sort_keys=True))


if __name__ == "__main__":
    cli()
