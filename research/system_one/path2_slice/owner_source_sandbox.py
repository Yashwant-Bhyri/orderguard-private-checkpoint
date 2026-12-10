"""Admit one independently pinned, fictional owner passage for offline review.

A, B and C are alternative copies of one fictional owner note, not concurrent
sources: A is scoped and known by the early cut, B is for the other book, and C
is first known after the early cut. Only the owner knowledge cut moves in the
later C probe. The paper observation is fixed synthetic text, assumed
available under both cuts independently of the owner clock. It is not a native
state or receipt, and no Memory source or model is used. Share only the same
canonical packet with either presentation arm; wrapper reasons aren't inputs.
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

FIXTURE = Path(__file__).with_name("owner_source_sandbox_fixture.json")
FIXTURE_PIN = "2497caedda107c79e494b2b43244c644e2f58079c9f93ee9b69b902cb5544a1a"
SCOPING = {"tenant", "book", "mandate_id"}
OWNER_FIELDS = {"source_id", "version", "known_at", "scope", "applicable_review_id", "quote"}
PAPER_FIELDS = {"source_id", "version", "observed_at", "scope", "review_id", "text"}
ISO_AWARE = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}(?:Z|[+-](?:[01][0-9]|2[0-3]):[0-5][0-9])")


class Unavailable(ValueError):
    """A fixed sandbox input was invalid or not verified."""


class FixtureParser(argparse.ArgumentParser):
    def error(self, message):
        self.exit(2, "owner-source-sandbox: expected --source A|B|C and --owner-cut early|late\n")


def _require(condition):
    if not condition:
        raise Unavailable


def _text(value):
    return isinstance(value, str) and bool(value.strip())


def _scope(value):
    return isinstance(value, dict) and set(value) == SCOPING and all(_text(v) for v in value.values())


def _time(value):
    _require(isinstance(value, str) and ISO_AWARE.fullmatch(value))
    return datetime.fromisoformat(value)


def _unique(pairs):
    result = dict(pairs)
    _require(len(result) == len(pairs))
    return result


def canonical_packet_bytes(packet):
    """The shared evidence bytes for either surface, without the result wrapper."""
    return json.dumps(packet, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")


def _load():
    _require(FIXTURE.is_file() and not FIXTURE.is_symlink())
    with FIXTURE.open("rb") as file:
        data = file.read(16 * 1024 + 1)
    _require(0 < len(data) <= 16 * 1024 and hmac.compare_digest(hashlib.sha256(data).hexdigest(), FIXTURE_PIN))
    fixture = json.loads(data, object_pairs_hook=_unique)
    _require(isinstance(fixture, dict) and set(fixture) == {"scope", "paper", "question", "owner_cuts", "owner_sources"}
             and fixture["scope"] == "public-development" and _text(fixture["question"]))
    _require(isinstance(fixture["owner_cuts"], dict) and set(fixture["owner_cuts"]) == {"early", "late"}
             and isinstance(fixture["owner_sources"], dict) and set(fixture["owner_sources"]) == {"A", "B", "C"})
    return fixture


def _admit_owner(owner, paper, cut):
    _require(isinstance(owner, dict) and set(owner) == OWNER_FIELDS and _scope(owner["scope"])
             and all(_text(owner[key]) for key in OWNER_FIELDS - {"scope"}))
    known = _time(owner["known_at"])
    if (owner["scope"] != paper["scope"] or owner["applicable_review_id"] != paper["review_id"] or known > cut):
        return None
    return {
        "id": "evidence-02", "kind": "fictional_owner_source",
        "known_at": owner["known_at"], "source_id": owner["source_id"], "version": owner["version"],
        "scope": owner["scope"], "applicable_review_id": owner["applicable_review_id"],
        "text": owner["quote"],
    }


def review(source, owner_cut):
    _require(source in ("A", "B", "C") and owner_cut in ("early", "late"))
    fixture = _load()
    paper = fixture["paper"]
    _require(isinstance(paper, dict) and set(paper) == PAPER_FIELDS and _scope(paper["scope"])
             and all(_text(paper[key]) for key in PAPER_FIELDS - {"scope"}))
    cut_text = fixture["owner_cuts"][owner_cut]
    cut = _time(cut_text)
    _time(paper["observed_at"])
    _require(_time(fixture["owner_cuts"]["early"]) < _time(fixture["owner_cuts"]["late"]))
    evidence = [{
        "id": "evidence-01", "kind": "fictional_paper_observation",
        "observed_at": paper["observed_at"], "source_id": paper["source_id"],
        "version": paper["version"], "scope": paper["scope"], "text": paper["text"],
    }]
    owner = _admit_owner(fixture["owner_sources"][source], paper, cut)
    if owner is not None:
        evidence.append(owner)
    packet = {
        "id": paper["review_id"], "scope": paper["scope"],
        "as_of": cut_text, "as_of_clock": "owner_knowledge_cut_only",
        "question": fixture["question"], "evidence": evidence,
    }
    return {
        "mode": "public_development_owner_evidence_sandbox",
        "owner_evidence_status": "admitted" if owner is not None else "withheld",
        "reason": "same_scope_applicable_in_cut" if owner is not None else "no_admissible_owner_evidence",
        "packet": packet, "packet_sha256": hashlib.sha256(canonical_packet_bytes(packet)).hexdigest(),
        "grants_authority": False, "new_effect": False,
    }


def main(argv=None):
    parser = FixtureParser(description=__doc__.split("\n", 1)[0])
    parser.add_argument("--source", choices=("A", "B", "C"), default="A")
    parser.add_argument("--owner-cut", choices=("early", "late"), default="early")
    args = parser.parse_args(argv)
    try:
        result = review(args.source, args.owner_cut)
        rendered = json.dumps(result, ensure_ascii=False, indent=2)
        rendered.encode("utf-8")
    except (OSError, ValueError, TypeError, KeyError, RecursionError):
        print("owner-source-sandbox: pinned synthetic review unavailable", file=sys.stderr)
        return 2
    print(rendered)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
