"""Offline evidence-only correction read for one fixed fictional review and sibling.

The source's effective time answers when its criterion applies; the known
time answers when a reviewer could have admitted it. The recorded review
point never changes. Archive is its original known cut and exact dependency.
Current follows only the explicitly pinned successor. The sibling holds a
separate recorded dependency here, not a claim of general change coverage.
There is no model, live data, Memory, order state, authority, or execution.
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

FIXTURE = Path(__file__).with_name("correction_review_delta_fixture.json")
FIXTURE_PIN = "c80ed8f32a6340e71e6b0dbe315e848a29611a6335bbaf8efa5d4745f338f5a2"
VERSION = "public-dev-correction-review-delta-v1"
MODE = "public_development_correction_evidence_only"
CANDIDATES = ("correction", "missing", "foreign", "post-cut", "unverifiable", "future-effective")
SHA = re.compile(r"[a-f0-9]{64}")
ISO = re.compile(
    r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}(?:\.[0-9]{1,6})?"
    r"(?:Z|[+-](?:[01][0-9]|2[0-3]):[0-5][0-9])"
)
SCOPE = {"tenant", "book", "mandate_id"}
REF = {"source_id", "version", "source_sha256"}
SOURCE = REF | {"scope", "effective_at", "known_at", "text", "literal_span"}
REVIEW = {"review_id", "scope", "recorded_effective_at", "recorded_known_cut", "dependency"}
SPAN = {"start_byte", "end_byte", "quote"}


class Unverified(ValueError):
    """The synthetic evidence is not fit to publish."""


class FixtureParser(argparse.ArgumentParser):
    def error(self, message):
        self.exit(2, "correction-review-delta: invalid fixture selector; see --help\n")


def _require(condition):
    if not condition:
        raise Unverified


def _shape(obj, keys):
    _require(isinstance(obj, dict) and set(obj) == keys)


def _text(value):
    return isinstance(value, str) and bool(value.strip())


def _scope(value):
    _shape(value, SCOPE)
    _require(all(_text(v) for v in value.values()))
    return value


def _ref(value):
    _shape(value, REF)
    _require(all(_text(v) for v in value.values()) and bool(SHA.fullmatch(value["source_sha256"])))
    return value


def _time(value):
    _require(isinstance(value, str) and bool(ISO.fullmatch(value)))
    return datetime.fromisoformat(value)


def _unique(pairs):
    value = dict(pairs)
    _require(len(value) == len(pairs))
    return value


def _canonical(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")


def _load():
    _require(FIXTURE.is_file() and not FIXTURE.is_symlink())
    with FIXTURE.open("rb") as file:
        data = file.read(16 * 1024 + 1)
    _require(0 < len(data) <= 16 * 1024 and hmac.compare_digest(hashlib.sha256(data).hexdigest(), FIXTURE_PIN))
    fixture = json.loads(data, object_pairs_hook=_unique)
    _shape(fixture, {"version", "scope", "current_known_cut", "reviews", "originals", "candidates"})
    _require(fixture["scope"] == "public-development" and fixture["version"] == VERSION)
    _shape(fixture["reviews"], {"target", "sibling"})
    _shape(fixture["originals"], {"target", "sibling"})
    _shape(fixture["candidates"], set(CANDIDATES))
    for selector, row in fixture["reviews"].items():
        _shape(row, REVIEW | ({"expected_successor"} if selector == "target" else set()))
        _require(_text(row["review_id"]))
        _scope(row["scope"])
        _ref(row["dependency"])
        _require(_time(row["recorded_effective_at"]) <= _time(row["recorded_known_cut"]) < _time(fixture["current_known_cut"]))
    target, sibling = (fixture["reviews"][key] for key in ("target", "sibling"))
    _ref(target["expected_successor"])
    _require(target["review_id"] != sibling["review_id"] and target["scope"] != sibling["scope"]
             and target["dependency"]["source_id"] != sibling["dependency"]["source_id"]
             and target["dependency"]["source_id"] == target["expected_successor"]["source_id"]
             and target["dependency"]["version"] != target["expected_successor"]["version"])
    return fixture


def _excerpt(source, expected, review, known_cut, predecessor=None):
    _shape(source, SOURCE | ({"supersedes"} if predecessor else set()))
    _require({key: source[key] for key in REF} == expected and _scope(source["scope"]) == review["scope"])
    effective, known = _time(source["effective_at"]), _time(source["known_at"])
    _require(effective <= _time(review["recorded_effective_at"]) and known <= _time(known_cut))
    if predecessor is not None:
        _require(_ref(source["supersedes"]) == review["dependency"]
                 and effective == _time(predecessor["effective_at"])
                 and _time(review["recorded_known_cut"]) < known)
    _require(_text(source["text"]))
    contents = source["text"].encode("utf-8")
    _require(hmac.compare_digest(hashlib.sha256(contents).hexdigest(), expected["source_sha256"]))
    span = source["literal_span"]
    _shape(span, SPAN)
    start, end = span["start_byte"], span["end_byte"]
    _require(type(start) is int and type(end) is int and 0 <= start < end <= len(contents)
             and _text(span["quote"]) and contents[start:end] == span["quote"].encode("utf-8"))
    return {
        **expected, "effective_at": source["effective_at"], "known_at": source["known_at"],
        "literal_span": span,
    }


def _observed(review, known_cut, excerpt):
    packet = {
        "review_id": review["review_id"], "scope": review["scope"],
        "recorded_effective_at": review["recorded_effective_at"],
        "known_as_of": known_cut, "source_excerpt": excerpt,
    }
    return {"status": "observed", "packet": packet, "packet_sha256": hashlib.sha256(_canonical(packet)).hexdigest()}


def view(fixture, selector, requested, candidate):
    _require(selector in ("target", "sibling") and requested in ("archived", "current", "delta") and candidate in CANDIDATES)
    review = fixture["reviews"][selector]
    archived_cut = review["recorded_known_cut"]
    archived_excerpt = _excerpt(fixture["originals"][selector], review["dependency"], review, archived_cut)
    archived = _observed(review, archived_cut, archived_excerpt)
    base = {"mode": MODE, "grants_authority": False, "new_effect": False}

    # These recorded views never consult the candidate. Keep the sibling's
    # archived packet, but make the coverage boundary visible to current callers.
    if requested == "archived":
        return {**base, **archived}
    if selector == "sibling" and requested == "current":
        return {
            **base, **archived, "status": "archival_only", "view": "archival_only", "coverage": "later_cut_not_checked",
            "requested_known_cut": fixture["current_known_cut"], "verified_archival_known_cut": archived_cut,
            "scope_note": (
                "Showing only the archived sibling review. It uses a different scope and source; "
                "no later check was made for this sibling."
            ),
        }
    location = {
        "review_id": review["review_id"], "scope": review["scope"],
        "recorded_effective_at": review["recorded_effective_at"],
        "archived": {"known_as_of": archived_cut, "packet_sha256": archived["packet_sha256"], "available": True},
    }
    if selector == "sibling":
        return {
            **base, **location, "status": "outside_bound_dependency",
            "reason": "recorded_sibling_has_disjoint_scope_and_source",
        }

    current_cut = fixture["current_known_cut"]
    try:
        current_excerpt = _excerpt(fixture["candidates"][candidate], review["expected_successor"], review, current_cut,
                                   predecessor=archived_excerpt)
    except (ValueError, TypeError, KeyError):
        return {
            **base, **location, "status": "unavailable", "reason": "no_verified_applicable_successor",
            "requested_known_cut": current_cut,
        }
    current = _observed(review, current_cut, current_excerpt)
    if requested == "current":
        return {**base, **current}
    return {
        **base, **location, "status": "scoped_recheck_required",
        "reason": "bound_review_depended_on_superseded_source_version",
        "current": {"known_as_of": current_cut, "packet_sha256": current["packet_sha256"]},
        "dependency_delta": {"previous": archived_excerpt, "successor": current_excerpt},
    }


def main(argv=None):
    parser = FixtureParser(description=__doc__.split("\n", 1)[0])
    parser.add_argument("--view", choices=("archived", "current", "delta"), required=True)
    parser.add_argument("--review", choices=("target", "sibling"), default="target")
    parser.add_argument("--candidate", choices=CANDIDATES, default="correction")
    args = parser.parse_args(argv)
    try:
        output = view(_load(), args.review, args.view, args.candidate)
        text = json.dumps(output, ensure_ascii=False, sort_keys=True, indent=2)
        text.encode("utf-8")
    except (OSError, ValueError, TypeError, KeyError, RecursionError):
        print("correction-review-delta: pinned synthetic review unavailable", file=sys.stderr)
        return 2
    print(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
