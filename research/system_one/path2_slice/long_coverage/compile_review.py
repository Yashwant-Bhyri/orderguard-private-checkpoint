"""Compile a pinned public-fiction evidence closure at one declared knowledge cut.

One per-cut manifest pins only that cut's metadata. Preflight all scope, known
times and earlier required dependencies before opening any source. A failure
emits no partial evidence, file pointer or packet digest. Complete means only
the enumerated fixture requirements, not completeness of a real source,
effective-time authority, model judgment or coverage of another cut.
"""
from __future__ import annotations

import argparse
from datetime import datetime
import hashlib
import hmac
import json
from pathlib import Path, PurePosixPath
import re
import sys

FIXTURE = Path(__file__).resolve().parent / "fixture"
VERSION = "path2-long-coverage-v1"
MODE = "public_development_long_coverage"
PINS = {
    "case-014": "aff10b83aea4c4b9a458334044b68b30ca9c56bc6bdcf8c6eddaaeb2d1e692b2",
    "case-027": "5139be9d3593654bbead69012e94bfa5c6f618e9e4b8f83f4671617158c33042",
    "case-051": "8a78c86cef0707ec8adf64abc84618a7d5e50be5646857b4d96a629df3c6546c",
}
LIMIT = 64 * 1024
SHA = re.compile(r"[a-f0-9]{64}")
CASE_SCOPE = re.compile(r"[a-z][a-z0-9-]{0,95}")
EVIDENCE_ID = re.compile(r"[A-Za-z0-9][A-Za-z0-9-]{0,31}")
PATH_COMPONENT = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,63}")
ISO = re.compile(
    r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}(?:\.[0-9]{1,6})?"
    r"(?:Z|[+-](?:[01][0-9]|2[0-3]):[0-5][0-9])"
)
CUT = {"scope", "as_of", "required_ids", "question"}
SOURCE = {"path", "sha256", "scope", "known_at", "spans"}
SPAN = {"id", "known_at", "start", "end", "sha256", "requires"}


class Unverified(ValueError):
    """The declared proof could not be established."""


class SourceUnverified(Unverified):
    """A preflight-admitted artifact failed byte verification."""

    def __init__(self, required_ids):
        self.required_ids = required_ids


class FixtureParser(argparse.ArgumentParser):
    def error(self, message):
        self.exit(2, "long-coverage: invalid fixture selector; see --help\n")


def _need(condition):
    if not condition:
        raise Unverified


def _shape(value, keys):
    _need(isinstance(value, dict) and set(value) == keys)


def _matches(pattern, value):
    return isinstance(value, str) and bool(pattern.fullmatch(value))


def _text(value):
    return isinstance(value, str) and bool(value.strip())


def _time(value):
    _need(_matches(ISO, value))
    return datetime.fromisoformat(value)


def _hash(data):
    return hashlib.sha256(data).hexdigest()


def _unique(pairs):
    item = dict(pairs)
    _need(len(pairs) == len(item))
    return item


def _path_parts(relative):
    _need(isinstance(relative, str))
    parts = PurePosixPath(relative).parts
    _need(1 <= len(parts) <= 3 and "/".join(parts) == relative and all(_matches(PATH_COMPONENT, p) for p in parts))
    return parts


def _read_pinned(relative, expected):
    _need(_matches(SHA, expected))
    parts = _path_parts(relative)
    node = FIXTURE
    _need(not node.is_symlink())
    for part in parts:
        node = node / part
        _need(not node.is_symlink())
    _need(node.is_file())
    with node.open("rb") as handle:
        data = handle.read(LIMIT + 1)
    _need(0 < len(data) <= LIMIT and hmac.compare_digest(_hash(data), expected))
    return data


def _manifest(case):
    doc = json.loads(_read_pinned(f"{case}.json", PINS[case]), object_pairs_hook=_unique)
    _shape(doc, {"version", "cut", "sources"})
    _need(doc["version"] == VERSION)
    cut = doc["cut"]
    _shape(cut, CUT)
    _need(_matches(CASE_SCOPE, cut["scope"]) and _text(cut["question"]))
    _time(cut["as_of"])
    return cut, doc["sources"]


def _plan(cut, sources):
    required = cut["required_ids"]
    _need(isinstance(required, list) and 1 <= len(required) <= 32
          and all(_matches(EVIDENCE_ID, ident) for ident in required) and len(set(required)) == len(required))
    _need(isinstance(sources, list) and 1 <= len(sources) <= 8)
    cut_time = _time(cut["as_of"])
    found = {}
    selected_paths = set()
    for source in sources:
        _shape(source, SOURCE)
        known = _time(source["known_at"])
        _need(_matches(CASE_SCOPE, source["scope"]))
        if source["scope"] != cut["scope"] or known > cut_time:
            continue  # Never open a disjoint or post-cut file.
        spans = source["spans"]
        _need(isinstance(spans, list) and 1 <= len(spans) <= 32)
        declared_times = []
        row_ranges = []
        for span in spans:
            _shape(span, SPAN)
            _need(_matches(EVIDENCE_ID, span["id"]) and _matches(SHA, span["sha256"]))
            seen = _time(span["known_at"])
            _need(seen <= known)
            declared_times.append(seen)
            start, end = span["start"], span["end"]
            _need(type(start) is int and type(end) is int and 0 <= start < end <= LIMIT)
            row_ranges.append((start, end))
        # A file isn't admitted if its own known-at header would hide a later span.
        _need(known == max(declared_times))
        ranges = sorted(row_ranges)
        _need(all(left[1] <= right[0] for left, right in zip(ranges, ranges[1:])))
        active = [span for span in spans if span["id"] in required]
        if not active:
            continue
        _path_parts(source["path"])
        _need(_matches(SHA, source["sha256"]) and source["path"] not in selected_paths)
        selected_paths.add(source["path"])
        for span in active:
            ident = span["id"]
            _need(ident not in found)
            found[ident] = (source, span)

    _need(set(found) == set(required))
    earlier = set()
    for ident in required:
        _, span = found[ident]
        links = span["requires"]
        _need(isinstance(links, list) and all(isinstance(link, str) and link in earlier for link in links)
              and len(set(links)) == len(links))
        _need(all(_time(found[link][1]["known_at"]) <= _time(span["known_at"]) for link in links))
        earlier.add(ident)
    return [found[ident] for ident in required]


def _evidence(cut, sources):
    plan = _plan(cut, sources)
    files, ids_by_path = {}, {}
    for source, span in plan:
        ids_by_path.setdefault(source["path"], []).append(span["id"])
    evidence = []
    for source, span in plan:
        path, source_hash = source["path"], source["sha256"]
        start, end = span["start"], span["end"]
        try:
            if path not in files:
                files[path] = _read_pinned(path, source_hash)
            data = files[path]
            text = data[start:end]
            _need(end <= len(data) and hmac.compare_digest(_hash(text), span["sha256"]))
            text = text.decode("utf-8")
            _need(_text(text))
        except (OSError, ValueError, TypeError):
            # Only opaque, preflight-admitted IDs from this exact file; never
            # return its contents, metadata or a partial coverage packet.
            raise SourceUnverified(ids_by_path[path]) from None
        evidence.append({
            "id": span["id"], "known_at": span["known_at"], "text": text, "requires": span["requires"],
            "source": {"path": path, "sha256": source_hash, "span": {"start": start, "end": end, "sha256": span["sha256"]}},
        })
    return evidence

def compile_review(case):
    cut, sources = _manifest(case)
    locator = {"case_id": case, "scope": cut["scope"], "as_of": cut["as_of"]}
    common = {"mode": MODE, "grants_authority": False, "new_effect": False}
    unavailable = {**common, "status": "unavailable", "reason": "declared_evidence_coverage_unverified", "locator": locator}
    try:
        evidence = _evidence(cut, sources)
    except SourceUnverified as exc:
        return {**unavailable, "required_source_ids": exc.required_ids}
    except (OSError, ValueError, TypeError, KeyError, RecursionError):
        return unavailable
    packet = {**locator, "as_of_clock": "knowledge_only", "question": cut["question"], "evidence": evidence}
    canonical = json.dumps(packet, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return {**common, "status": "complete_for_declared_sources", "packet": packet, "packet_sha256": _hash(canonical)}


def main(argv=None):
    parser = FixtureParser(description=__doc__.split("\n", 1)[0])
    parser.add_argument("--case", choices=tuple(PINS), required=True)
    args = parser.parse_args(argv)
    try:
        result = compile_review(args.case)
        rendered = json.dumps(result, ensure_ascii=False, sort_keys=True, indent=2)
        rendered.encode("utf-8")
    except (OSError, ValueError, TypeError, KeyError, RecursionError):
        print("long-coverage: pinned synthetic case manifest unavailable", file=sys.stderr)
        return 2
    print(rendered)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
