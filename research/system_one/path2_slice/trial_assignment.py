"""Allocate already-screened public-development presentations to fictional readers.

Manifest: scope="public-development", readers=[label, ...], cases=[{
case_id, root_id, evidence_only, evidence_plus_card, optional kind
("primary" or "diagnostic"), optional eligible_readers=[label, ...]}].
Optional reader_capacity maps reader to a maximum count; prior_exposure maps
reader to root IDs they cannot read. An unavailable card stays in its assigned
advice arm as a null fallback. Only the steward file joins parcel to assignment.

The seed reproduces schedules, not independently random parcel names. Exactly
one pair per case, balanced reader loads and surface counts at every ordinal
(within one if odd), no repeated root per reader. This is a bounded dry run;
it is not a uniformly random draw, data isolation, rater dispatch or a pilot.
Use inputs from trial_export and screen text before distribution.
"""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from datetime import datetime
from itertools import combinations
import json
import os
from pathlib import Path
import random
import re
import secrets
import sys

MAX_CASES = MAX_READERS = 16
MAX_SEARCH_NODES = 50_000
MAX_INPUT_BYTES = 1_048_576
ARMS = ("evidence_only", "evidence_plus_card")
CASE = {"case_id", "root_id", *ARMS}
VISIBLE = {"case_id", "as_of", "question", "evidence", "review_card"}
CARD = {"disposition", "readings", "citations", "uncertainty", "follow_up"}
OPAQUE = re.compile(r"case-[A-Za-z0-9_-]{24}")
REF = re.compile(r"evidence-[0-9]{2,}")
ISO_AWARE = re.compile(
    r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}(?:\.[0-9]{1,6})?"
    r"(?:Z|[+-](?:[01][0-9]|2[0-3]):[0-5][0-9])"
)


class AssignmentError(ValueError):
    """A development assignment cannot be made safely."""


def _require(condition, message):
    if not condition:
        raise AssignmentError(message)


def _label(value):
    return isinstance(value, str) and bool(value.strip()) and len(value) <= 128


def _text(value):
    return isinstance(value, str) and bool(value.strip())


def _mapping(value, readers):
    _require(isinstance(value, dict) and set(value) <= set(readers), "invalid reader settings")
    return value


def _parse_time(value):
    message = "expected full timezone-aware ISO timestamps"
    _require(isinstance(value, str) and ISO_AWARE.fullmatch(value), message)
    try:
        return datetime.fromisoformat(value)
    except ValueError:
        raise AssignmentError(message) from None


def _view(view):
    _require(isinstance(view, dict) and set(view) == VISIBLE, "expected a neutral reader presentation")
    _require(isinstance(view["case_id"], str) and OPAQUE.fullmatch(view["case_id"])
             and _text(view["as_of"]) and _text(view["question"]) and isinstance(view["evidence"], list),
             "invalid reader presentation")
    cut = _parse_time(view["as_of"])
    sources = {}
    for row in view["evidence"]:
        _require(isinstance(row, dict) and set(row) == {"id", "known_at", "text"}
                 and isinstance(row["id"], str) and REF.fullmatch(row["id"])
                 and row["id"] not in sources and _text(row["known_at"]) and _text(row["text"]),
                 "invalid neutral evidence")
        _require(_parse_time(row["known_at"]) <= cut, "evidence is later than the review cut")
        sources[row["id"]] = row["text"]
    card = view["review_card"]
    if card is not None:
        _require(isinstance(card, dict) and set(card) == CARD
                 and isinstance(card["readings"], list) and all(_text(x) for x in card["readings"])
                 and _text(card["uncertainty"]) and (card["follow_up"] is None or _text(card["follow_up"]))
                 and card["disposition"] in ("ask", "abstain", "interpret")
                 and isinstance(card["citations"], list), "invalid neutral card")
        for cite in card["citations"]:
            _require(isinstance(cite, dict) and set(cite) == {"evidence_id", "quote"}
                     and isinstance(cite["evidence_id"], str) and cite["evidence_id"] in sources
                     and _text(cite["quote"]) and cite["quote"] in sources[cite["evidence_id"]],
                     "card citation does not match its evidence")
    return tuple(view[key] for key in ("as_of", "question", "evidence"))


def _inputs(manifest):
    required = {"scope", "readers", "cases"}
    _require(isinstance(manifest, dict) and required <= set(manifest)
             and not set(manifest) - required - {"reader_capacity", "prior_exposure"}
             and manifest["scope"] == "public-development", "public-development manifest required")
    readers, rows = manifest["readers"], manifest["cases"]
    _require(isinstance(readers, list) and 2 <= len(readers) <= MAX_READERS
             and all(_label(r) for r in readers) and len(set(readers)) == len(readers),
             "expected 2 to 16 unique fictional readers")
    _require(isinstance(rows, list) and 1 <= len(rows) <= MAX_CASES, "expected 1 to 16 development cases")
    readers = sorted(readers)
    low, remainder = divmod(2 * len(rows), len(readers))
    high = low + bool(remainder)
    cap = {r: high for r in readers}
    for reader, value in _mapping(manifest.get("reader_capacity", {}), readers).items():
        _require(type(value) is int and 0 <= value <= MAX_CASES, "invalid reader capacity")
        cap[reader] = min(value, high)
    _require(all(value >= low for value in cap.values()) and sum(cap.values()) >= 2 * len(rows),
             "capacities cannot support balanced reader loads")
    cases, primary, seen = {}, set(), set()
    for row in rows:
        _require(isinstance(row, dict) and CASE <= set(row)
                 and not set(row) - CASE - {"kind", "eligible_readers"}, "unexpected case fields")
        identifier, root = row["case_id"], row["root_id"]
        _require(_label(identifier) and _label(root) and identifier not in cases, "invalid or duplicate case ID")
        kind = row.get("kind", "primary")
        _require(kind in ("primary", "diagnostic"), "unknown case kind")
        if kind == "primary":
            _require(root not in primary, "each root may have at most one primary case")
            primary.add(root)
        choices = row.get("eligible_readers", readers)
        _require(isinstance(choices, list) and all(_label(r) for r in choices)
                 and len(set(choices)) == len(choices) and set(choices) <= set(readers),
                 "invalid case eligibility")
        left, right = (row[arm] for arm in ARMS)
        _require(_view(left) == _view(right) and left["review_card"] is None, "surfaces must have matched evidence")
        for view in (left, right):
            tag = view["case_id"]
            _require(tag not in seen, "reused presentation ID")
            seen.add(tag)
        cases[identifier] = (root, kind, set(choices), (left, right))
    roots = {record[0] for record in cases.values()}
    _require(seen.isdisjoint(set(cases) | roots | set(readers)), "presentation IDs cannot reuse private labels")
    prior = {r: set() for r in readers}
    for reader, values in _mapping(manifest.get("prior_exposure", {}), readers).items():
        _require(isinstance(values, list) and all(_label(v) for v in values)
                 and set(values) <= roots, "invalid prior exposure roots")
        prior[reader] = set(values)
    for root, _, choices, _ in cases.values():
        choices.difference_update(reader for reader in readers if root in prior[reader] or cap[reader] == 0)
        _require(len(choices) >= 2, "a case needs two eligible readers without prior root exposure")
    return readers, cases, cap, low


def _pairs(readers, cases, cap, low, rng):
    load = Counter({r: 0 for r in readers})
    used = defaultdict(set)
    ordered_readers = readers.copy()
    rng.shuffle(ordered_readers)
    rank = {r: i for i, r in enumerate(ordered_readers)}
    case_order = sorted(cases)
    rng.shuffle(case_order)
    paired = {}
    nodes = 0

    def solve(remaining):
        nonlocal nodes
        nodes += 1
        _require(nodes <= MAX_SEARCH_NODES, "bounded search exhausted; revise the development roster")
        if not remaining:
            return all(load[r] >= low for r in readers)
        if sum(max(0, low - load[r]) for r in readers) > 2 * len(remaining):
            return False
        alternatives, root_seats, root_count = {}, defaultdict(set), Counter()
        for case in remaining:
            root, _, choices, _ = cases[case]
            available = {
                r for r in choices if load[r] < cap[r] and r not in used[root]
            }
            if len(available) < 2:
                return False
            root_count[root] += 2
            root_seats[root].update(available)
            alternatives[case] = available
        if any(len(root_seats[root]) < seats for root, seats in root_count.items()):
            return False
        for r in readers:
            if low - load[r] > len({cases[c][0] for c in remaining if r in alternatives[c]}):
                return False
        case = min(remaining, key=lambda c: (len(alternatives[c]), -root_count[cases[c][0]]))
        root = cases[case][0]
        choices = sorted(alternatives[case], key=lambda r: (load[r], rank[r]))
        options = combinations(choices, 2)
        rest = [c for c in remaining if c != case]
        for x, y in sorted(options, key=lambda pair: sum(load[r] for r in pair)):
            load.update((x, y))
            used[root].update((x, y))
            paired[case] = (x, y)
            if solve(rest):
                return True
            load.subtract((x, y))
            used[root].difference_update((x, y))
            del paired[case]
        return False

    _require(solve(case_order), "no balanced assignment satisfies the reader constraints")
    return paired


def _orient(readers, pairs, rng):
    # Give each odd-degree vertex one dummy edge. Traversing the resulting
    # even graph as closed trails balances outgoing/control and incoming/advice.
    links = defaultdict(list)
    for ci, (a, b) in pairs.items():
        key = ("case", ci)
        links[a].append((key, b))
        links[b].append((key, a))
    for i, reader in enumerate(readers):
        if len(links[reader]) % 2:
            key = ("dummy", i)
            links[reader].append((key, None))
            links[None].append((key, reader))
    for edges in links.values():
        rng.shuffle(edges)
    used = set()
    oriented = defaultdict(lambda: [[], []])
    for start in [*readers, None]:
        node = start
        while links[node]:
            key, target = links[node].pop()
            if key in used:
                continue
            used.add(key)
            if key[0] == "case":
                oriented[node][0].append(key[1])
                oriented[target][1].append(key[1])
            node = target
    return oriented


def _order(readers, oriented, rng):
    # Alternating order gives each odd-load reader the majority arm first.
    # Even-load readers have equal counts; counterbalance their starting arms.
    permuted = readers.copy()
    rng.shuffle(permuted)
    next_even = rng.randrange(2)
    order = []
    for reader in permuted:
        arms = oriented[reader]
        for arm in arms:
            rng.shuffle(arm)
        if len(arms[0]) == len(arms[1]):
            start = next_even
            if arms[0]:
                next_even = 1 - next_even
        else:
            start = int(len(arms[1]) > len(arms[0]))
        for offset in range(sum(map(len, arms))):
            index = (start + offset) % 2
            order.append((reader, offset + 1, arms[index].pop(), index))
    return order


def _verify(order, readers, cases, cap, low):
    surfaces, positions = Counter(), defaultdict(Counter)
    per_reader, roots = defaultdict(Counter), set()
    order_positions = defaultdict(list)
    for reader, ordinal, case, arm in order:
        root, _, eligible, _ = cases[case]
        _require(reader in eligible and (reader, root) not in roots, "invalid repeated or ineligible assignment")
        roots.add((reader, root))
        surfaces[(case, arm)] += 1
        positions[ordinal][arm] += 1
        per_reader[reader][arm] += 1
        order_positions[reader].append((ordinal, arm))
    _require(surfaces == Counter({(c, arm): 1 for c in cases for arm in range(2)}), "invalid matched pairs")
    for reader in readers:
        arm = per_reader[reader]
        _require(low <= sum(arm.values()) <= cap[reader] and abs(arm[0] - arm[1]) <= 1, "invalid reader balance")
        steps = sorted(order_positions[reader])
        _require([p for p, _ in steps] == list(range(1, len(steps) + 1))
                 and all(a[1] != b[1] for a, b in zip(steps, steps[1:])), "invalid reader order")
    _require(all(abs(count[0] - count[1]) <= 1 for count in positions.values()), "invalid ordinal balance")


def make_assignment(manifest, seed):
    """Return a private receipt and an opaque-ID-to-presentation file set."""
    _require(type(seed) is int and 0 <= seed < 2**64, "seed must be a nonnegative 64-bit integer")
    readers, cases, cap, low = _inputs(manifest)
    rng = random.Random(seed)
    pairs = _pairs(readers, cases, cap, low, rng)
    order = _order(readers, _orient(readers, pairs, rng), rng)
    _verify(order, readers, cases, cap, low)
    parcels, assignments = {}, []
    for reader, position, case, arm in sorted(order):
        root, kind, _, views = cases[case]
        view = views[arm]
        parcel = "parcel-" + secrets.token_urlsafe(18)
        _require(parcel not in parcels, "opaque routing ID collision")
        parcels[parcel] = view
        assignments.append({
            "parcel_id": parcel, "reader_id": reader, "position": position, "case_id": case,
            "root_id": root, "kind": kind, "surface": ARMS[arm],
            "advice_available": view["review_card"] is not None,
        })
    return {
        "scope": "public-development", "algorithm_version": 1, "seed": seed,
        "reader_count": len(readers), "assignments": assignments,
    }, parcels


def _read_object(pairs):
    record = dict(pairs)
    _require(len(record) == len(pairs), "duplicate JSON fields")
    return record


def _write(path, payload):
    descriptor = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    try:
        with os.fdopen(descriptor, "wb") as file:
            file.write(payload)
    except BaseException:
        path.unlink(missing_ok=True)
        raise


def _encode(object):
    return (json.dumps(object, ensure_ascii=False, indent=2) + "\n").encode("utf-8")


def _publish(parcel_dir, map_file, receipt, parcels):
    # Resolve parent aliases; the custody file cannot live within a reader bundle.
    parcel_dir = parcel_dir.parent.resolve() / parcel_dir.name
    map_file = map_file.parent.resolve() / map_file.name
    _require(not map_file.is_relative_to(parcel_dir)
             and not parcel_dir.is_relative_to(map_file), "parcel directory and steward map must be separate")
    _require(not any(p.exists() or p.is_symlink() for p in (parcel_dir, map_file)), "output paths must be new")
    description = _encode(receipt)
    encoded = {parcel: _encode(view) for parcel, view in parcels.items()}
    parcel_dir.mkdir(mode=0o700)
    written = []
    try:
        for parcel in sorted(encoded):
            path = parcel_dir / f"{parcel}.json"
            _write(path, encoded[parcel])
            written.append(path)
        _write(map_file, description)
    except BaseException:
        for path in written:
            path.unlink(missing_ok=True)
        parcel_dir.rmdir()
        raise


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n", 1)[0])
    parser.add_argument("--manifest", type=Path, required=True)
    parser.add_argument("--parcels-dir", type=Path, required=True)
    parser.add_argument("--private-map", type=Path, required=True)
    parser.add_argument("--seed", type=int, help="optional private 64-bit schedule seed")
    args = parser.parse_args(argv)
    try:
        with args.manifest.open("rb") as file:
            source = file.read(MAX_INPUT_BYTES + 1)
        _require(len(source) <= MAX_INPUT_BYTES, "development manifest exceeds 1 MiB")
        manifest = json.loads(source, object_pairs_hook=_read_object)
        receipt, parcels = make_assignment(manifest, args.seed if args.seed is not None else secrets.randbits(64))
        _publish(args.parcels_dir, args.private_map, receipt, parcels)
    except AssignmentError as exc:
        print(f"trial-assignment: {exc}", file=sys.stderr)
        return 2
    except (OSError, ValueError, TypeError, KeyError, RecursionError):
        print("trial-assignment: invalid development input or output location", file=sys.stderr)
        return 2
    print(f"Created {len(parcels)} anonymous public-development parcels. Steward alone distributes them.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
