"""Offline public-fiction choice/reveal rehearsal, not a secrecy or efficacy claim.

Render reads only the public fixture. The canonical packet digest covers the
exact displayed surface, including the optional frozen card; the evidence
digest excludes only that card for parity checks. Seal a separate
JSON file {packet_sha256, choice}; choice is one catalog string or JSON null.
Reveal checks independently held exact-byte pins before returning just the
chosen scoped in-cut record. Case and source files are fixed. No record, seed,
or semantic rubric is sent to the renderer; the local steward may read the
public fixture records, so this is logical separation, not isolated custody.
The steward must preserve the first seal; this stateless tool doesn't issue or
track one-time permissions.
"""
from __future__ import annotations

import argparse
from datetime import datetime
import hashlib
import hmac
import json
from pathlib import Path
import re
import sys

HERE = Path(__file__).resolve().parent
PUBLIC = HERE / "fixture.json"
RECORDS = HERE / "fixture_records.json"
VERSION = "retrieval-choice-dev-v1"
CASES = ("Q17", "Q42")
ARMS = ("evidence-only", "advice")
LIMIT = 32 * 1024
SHA = re.compile(r"[0-9a-f]{64}")
ISO_AWARE = re.compile(
    r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}(?:\.[0-9]{1,6})?"
    r"(?:Z|[+-](?:[01][0-9]|2[0-3]):[0-5][0-9])"
)
SCOPING = {"tenant", "book", "mandate_id"}
PACKET = {"scope", "as_of", "evidence", "catalog", "task"}
ENTRY = {"id", "text", "known_at", "scope"}
LABEL = {"id", "label", "source"}
RECORD = {"text", "known_at", "scope"}


class InvalidSmoke(ValueError):
    """A pinned public-fiction artifact did not meet the offline contract."""


class SmokeParser(argparse.ArgumentParser):
    def error(self, message):
        self.exit(2, "retrieval-choice: invalid arguments; see --help\n")


def _require(condition, reason):
    if not condition:
        raise InvalidSmoke(reason)


def _shape(value, keys, reason):
    _require(isinstance(value, dict) and set(value) == keys, reason)


def _text(value):
    return isinstance(value, str) and bool(value.strip())


def _scope(value):
    _shape(value, SCOPING, "invalid fictional scope")
    _require(all(_text(v) for v in value.values()), "invalid fictional scope")
    return value


def _time(value):
    _require(isinstance(value, str) and bool(ISO_AWARE.fullmatch(value)), "expected full aware timestamp")
    return datetime.fromisoformat(value)


def _unique(pairs):
    row = dict(pairs)
    _require(len(row) == len(pairs), "duplicate JSON field")
    return row


def _pin_format(value):
    _require(isinstance(value, str) and bool(SHA.fullmatch(value)), "expected a frozen SHA-256 pin")


def _read_pinned(path, expected):
    _pin_format(expected)
    _require(path.is_file() and not path.is_symlink(), "expected a bounded regular artifact")
    with path.open("rb") as handle:
        data = handle.read(LIMIT + 1)
    _require(0 < len(data) <= LIMIT, "expected a bounded regular artifact")
    _require(hmac.compare_digest(hashlib.sha256(data).hexdigest(), expected), "frozen artifact digest mismatch")
    return json.loads(data, object_pairs_hook=_unique)


def _canonical(packet):
    return json.dumps(packet, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")


def _registry(doc, key):
    _shape(doc, {"version", "public_dev", key}, "unexpected fixture fields")
    _require(doc["version"] == VERSION and doc["public_dev"] is True and isinstance(doc[key], dict),
             "expected public-development fiction only")
    return doc[key]


def _advice(card, evidence_ids):
    if card is None or card == {}:
        return None
    _shape(card, {"question", "citations"}, "unexpected frozen advice fields")
    question, refs = card["question"], card["citations"]
    _require((question is None or (_text(question) and question.rstrip().endswith("?") and question.count("?") == 1))
             and isinstance(refs, list) and bool(refs)
             and all(isinstance(ref, str) and ref in evidence_ids for ref in refs) and len(set(refs)) == len(refs),
             "frozen card needs at most one question and admitted evidence citations")
    return card


def render(doc, case_id, arm):
    _require(case_id in CASES and arm in ARMS, "unknown case or surface")
    cases = _registry(doc, "cases")
    _require(set(cases) == set(CASES), "unexpected case set")
    case = cases[case_id]
    _shape(case, {"packet", "advice"}, "unexpected case fields")
    packet = case["packet"]
    _shape(packet, PACKET, "unexpected public packet fields")
    scope, cut = _scope(packet["scope"]), _time(packet["as_of"])
    _require(isinstance(packet["evidence"], list) and bool(packet["evidence"]) and _text(packet["task"]),
             "expected admitted evidence and a review task")
    evidence = set()
    for row in packet["evidence"]:
        _shape(row, ENTRY, "unexpected evidence fields")
        _require(_text(row["id"]) and row["id"] not in evidence and _text(row["text"]),
                 "invalid or duplicated evidence row")
        _require(_scope(row["scope"]) == scope and _time(row["known_at"]) <= cut,
                 "public packet contains foreign or post-cut evidence")
        evidence.add(row["id"])
    catalog = set()
    _require(isinstance(packet["catalog"], list) and len(packet["catalog"]) == 3, "expected three neutral lookup labels")
    for entry in packet["catalog"]:
        _shape(entry, LABEL, "unexpected lookup catalog fields")
        _require(all(_text(entry[key]) for key in LABEL) and entry["id"] not in catalog,
                 "invalid or duplicated catalog label")
        catalog.add(entry["id"])
    advice = _advice(case["advice"], evidence)
    evidence_packet = {**packet, "case_id": case_id}
    presentation = {**evidence_packet, "advice": advice if arm == "advice" else None}
    return {
        "packet": presentation,
        "packet_sha256": hashlib.sha256(_canonical(presentation)).hexdigest(),
        "evidence_packet_sha256": hashlib.sha256(_canonical(evidence_packet)).hexdigest(),
    }


def _commit(selection, surface):
    _shape(selection, {"packet_sha256", "choice"}, "expected a single sealed lookup selection")
    digest, choice = selection["packet_sha256"], selection["choice"]
    _pin_format(digest)
    _require(hmac.compare_digest(digest, surface["packet_sha256"]), "selection is not bound to this exact packet")
    catalog = {item["id"] for item in surface["packet"]["catalog"]}
    _require(choice is None or (isinstance(choice, str) and choice in catalog), "lookup choice is foreign to this catalog")
    return choice


def _reveal(records_doc, surface, choice):
    packet = surface["packet"]
    records = _registry(records_doc, "records")
    _require(set(records) == {item["id"] for item in packet["catalog"]}, "steward records do not match catalog")
    record = records[choice]
    if record is None:
        return {"status": "unavailable", "packet_sha256": surface["packet_sha256"], "choice": choice}
    _shape(record, RECORD, "unexpected steward record fields")
    _require(_text(record["text"]), "no usable record content")
    _require(_scope(record["scope"]) == packet["scope"] and _time(record["known_at"]) <= _time(packet["as_of"]),
             "selected record is foreign or post-cut")
    return {"status": "revealed", "packet_sha256": surface["packet_sha256"], "choice": choice, "record": record}


def main(argv=None):
    parser = SmokeParser(description=__doc__.split("\n", 1)[0])
    commands = parser.add_subparsers(dest="command", required=True)
    for command in ("render", "reveal"):
        child = commands.add_parser(command)
        child.add_argument("--case", choices=CASES, required=True)
        child.add_argument("--arm", choices=ARMS, default="evidence-only")
        child.add_argument("--public-sha256", required=True, help="independently held public fixture pin")
        if command == "reveal":
            child.add_argument("--selection", required=True, type=Path)
            child.add_argument("--selection-sha256", required=True, help="expected raw selection seal")
            child.add_argument("--records-sha256", required=True, help="independently held steward fixture pin")
    args = parser.parse_args(argv)
    try:
        surface = render(_read_pinned(PUBLIC, args.public_sha256), args.case, args.arm)
        result = surface
        if args.command == "reveal":
            choice = _commit(_read_pinned(args.selection, args.selection_sha256), surface)
            _pin_format(args.records_sha256)
            if choice is None:
                result = {"status": "no_lookup", "packet_sha256": surface["packet_sha256"], "choice": None}
            else:
                result = _reveal(_read_pinned(RECORDS, args.records_sha256), surface, choice)
        text = json.dumps(result, ensure_ascii=False, sort_keys=True, indent=2)
        text.encode("utf-8")
    except InvalidSmoke as exc:
        print(f"retrieval-choice: {exc}", file=sys.stderr)
        return 2
    except (OSError, ValueError, TypeError, KeyError, RecursionError):
        print("retrieval-choice: invalid pinned public-development input", file=sys.stderr)
        return 2
    print(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
