"""Compile a pinned public-fiction evidence closure at one declared knowledge cut.

One per-cut manifest pins only that cut's metadata. Preflight all scope, known
times and earlier required dependencies before opening any source. A failure
emits no partial evidence, file pointer or packet digest. Complete means only
the enumerated fixture requirements, not completeness of a real source,
effective-time authority, model judgment or coverage of another cut. Optional
budgeting counts exact canonical UTF-8 packet bytes, not CLI display or tokens.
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
MAX_BUDGET = 1024 * 1024
CAPACITY_UNIT = "canonical_utf8_packet_bytes"
OPTIONAL_CASE = "case-027"
# Independent pin for one optional fictional inventory note. Existing per-cut
# manifests are unchanged and no unbudgeted path consults this fixture.
OPTIONAL_SOURCE = {
    "path": "chapter-extra.txt",
    "sha256": "c3ebdf8100dbc3bee796cb73da345587694ded4c39de39a232b343795c2ba58d",
    "scope": "mina-incident-review",
    "known_at": "2026-11-23T11:45:00Z",
    "spans": [{
        "id": "P08", "known_at": "2026-11-23T11:45:00Z", "start": 0, "end": 181,
        "sha256": "c30006ade9a611be907bd48b24acf64941751c96c07bcc7c4a2be24d5cc88daa", "requires": [],
    }],
}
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

def _canonical_bytes(packet):
    return json.dumps(packet, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")


def _publish_packet(common, packet, canonical):
    return {**common, "status": "complete_for_declared_sources", "packet": packet, "packet_sha256": _hash(canonical)}


def _with_optional(case, cut, packet):
    if case != OPTIONAL_CASE:
        return None, "no_optional_source_for_cut"
    try:
        source = OPTIONAL_SOURCE
        ident = source["spans"][0]["id"]
        # A newly required candidate must be reclassified in a newly pinned
        # manifest. The required preflight rejects undeclared dependencies;
        # this optional path never promotes them dynamically.
        if ident in cut["required_ids"] or any(ident in row["requires"] for row in packet["evidence"]):
            return None, "optional_is_already_required"
        if source["scope"] != cut["scope"] or _time(source["known_at"]) > _time(cut["as_of"]):
            return None, "optional_outside_cut_or_scope"
        extra = _evidence({**cut, "required_ids": [ident]}, [source])
        return {**packet, "evidence": [*packet["evidence"], *extra]}, "optional_verified"
    except (OSError, ValueError, TypeError, KeyError, IndexError, RecursionError):
        return None, "optional_source_unverified"


def _apply_capacity(case, cut, locator, common, packet, canonical, budget_bytes, capacity_probe):
    capacity = {"unit": CAPACITY_UNIT, "required_packet_bytes": len(canonical)}
    if not capacity_probe:
        capacity["budget_bytes"] = budget_bytes
        if budget_bytes < len(canonical):
            return {**common, "status": "blocked_required_context_budget", "reason": "required_packet_exceeds_budget",
                    "locator": locator, "capacity": capacity}
        if budget_bytes == len(canonical):
            # There is no room to append any row. This is not a verification
            # outcome for optional content; don't read the optional file.
            return {
                **_publish_packet(common, packet, canonical),
                "capacity": {
                    **capacity, "published_packet_bytes": len(canonical), "optional_status": "omitted",
                    "optional_reason": ("optional_omitted_required_only_budget" if case == OPTIONAL_CASE
                                        else "no_optional_source_for_cut"),
                },
            }

    grown, optional_reason = _with_optional(case, cut, packet)
    full_bytes = _canonical_bytes(grown) if grown is not None else None
    if capacity_probe:
        return {**common, "status": "capacity_measured_for_declared_sources", "locator": locator,
                "capacity": {**capacity, "with_optional_packet_bytes": len(full_bytes) if full_bytes is not None else None,
                             "optional_status": "verified" if full_bytes is not None else "omitted",
                             "optional_reason": optional_reason}}
    included = full_bytes is not None and len(full_bytes) <= budget_bytes
    if included:
        packet, canonical = grown, full_bytes
        optional_reason = "verified_optional_packet_fits"
    elif full_bytes is not None:
        optional_reason = "verified_optional_packet_exceeds_budget"
    return {
        **_publish_packet(common, packet, canonical),
        "capacity": {**capacity, "published_packet_bytes": len(canonical),
                     "optional_status": "included" if included else "omitted", "optional_reason": optional_reason},
    }


def compile_review(case, *, budget_bytes=None, capacity_probe=False):
    _need(budget_bytes is None or (type(budget_bytes) is int and 0 <= budget_bytes <= MAX_BUDGET and not capacity_probe))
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
    canonical = _canonical_bytes(packet)
    if budget_bytes is None and not capacity_probe:
        return _publish_packet(common, packet, canonical)
    return _apply_capacity(case, cut, locator, common, packet, canonical, budget_bytes, capacity_probe)


def main(argv=None):
    parser = FixtureParser(description=__doc__.split("\n", 1)[0])
    parser.add_argument("--case", choices=tuple(PINS), required=True)
    capacity = parser.add_mutually_exclusive_group()
    capacity.add_argument("--capacity-probe", action="store_true", help="measure verified compact UTF-8 packet bytes")
    capacity.add_argument("--budget-bytes", type=int, help="maximum compact UTF-8 packet bytes")
    args = parser.parse_args(argv)
    if args.budget_bytes is not None and not 0 <= args.budget_bytes <= MAX_BUDGET:
        parser.error("budget outside allowed fixture range")
    try:
        result = compile_review(args.case, budget_bytes=args.budget_bytes, capacity_probe=args.capacity_probe)
        rendered = json.dumps(result, ensure_ascii=False, sort_keys=True, indent=2)
        rendered.encode("utf-8")
    except (OSError, ValueError, TypeError, KeyError, RecursionError):
        print("long-coverage: pinned synthetic case manifest unavailable", file=sys.stderr)
        return 2
    print(rendered)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
