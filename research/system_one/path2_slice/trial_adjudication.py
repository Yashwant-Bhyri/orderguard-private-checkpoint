"""Join frozen public-development assignment and fabricated grades; account, don't grade.

Required independently held expected SHA-256 values bind the exact design,
assignment and observations bytes. The design binds the common admitted packet
(exclude presentation ID and card) and expected route fingerprint to each
record via the frozen assignment. Hash checks detect drift, not semantic
correctness, grader independence or real model provenance. Use only fabricated
public-development receipts. The output is neither a human result nor a
product, pilot, rollout or efficacy claim.

Design: scope="public-development", grader_ids=[first, second], resolver_id,
routes={evidence_only, evidence_plus_card} (distinct SHA-256 fingerprints),
cases=[{case_id, root_id, kind, clear, packet_sha256}].
Assignments use trial_assignment's private receipt unchanged.
Observations: scope="public-development", records=[{parcel_id, reader_id,
packet_sha256, route_sha256, advice_available, status: "submitted"|"timeout",
owner_contacts, quarantined: false, grades: [first_grade, second_grade],
resolution: null|resolver_grade}].
Every grade: {grader_id, acceptable, consequential_miss, needless_contacts}.
Grade order is arbitrary; exactly the frozen two graders count. Resolution is
required only on disagreement and must come from the frozen third grader.
"""
from __future__ import annotations

import argparse
from collections import defaultdict
import hashlib
import hmac
import json
from pathlib import Path
import re
import sys

SCOPE = "public-development"
ARMS = ("evidence_only", "evidence_plus_card")
MAX_CASES = MAX_READERS = 16
MAX_BYTES = 1_048_576
DIGEST = re.compile(r"[0-9a-f]{64}")
PARCEL = re.compile(r"parcel-[A-Za-z0-9_-]{24}")
CASE = {"case_id", "root_id", "kind", "clear", "packet_sha256"}
ASSIGNMENT = {"parcel_id", "reader_id", "position", "case_id", "root_id", "kind", "surface", "advice_available"}
RECORD = {
    "parcel_id", "reader_id", "packet_sha256", "route_sha256", "advice_available",
    "status", "owner_contacts", "quarantined", "grades", "resolution",
}
METRICS = ("acceptable", "consequential_miss", "needless_contacts")
GRADE = {"grader_id", *METRICS}
PAIR_LABELS = ("card_win", "card_loss", "both_acceptable", "neither_acceptable")


class AdjudicationError(ValueError):
    """An unsafe, incomplete or inconsistent accounting input."""


def _require(condition, message):
    if not condition:
        raise AdjudicationError(message)


def _shape(value, fields, message):
    _require(isinstance(value, dict) and set(value) == fields, message)


def _label(value):
    return isinstance(value, str) and bool(value.strip()) and len(value) <= 128


def _match(pattern, value):
    return isinstance(value, str) and bool(pattern.fullmatch(value))


def _count(value):
    return type(value) is int and value >= 0


def _bool(value):
    return type(value) is bool


def _design(doc):
    _shape(doc, {"scope", "grader_ids", "resolver_id", "routes", "cases"}, "invalid frozen design fields")
    _require(doc["scope"] == SCOPE, "only fabricated public-development data is supported")
    graders, resolver = doc["grader_ids"], doc["resolver_id"]
    _require(isinstance(graders, list) and len(graders) == 2 and all(_label(g) for g in [*graders, resolver])
             and len(set([*graders, resolver])) == 3, "expected two frozen graders and a distinct resolver")
    routes = doc["routes"]
    _shape(routes, set(ARMS), "expected both frozen routes")
    _require(all(_match(DIGEST, v) for v in routes.values()) and len(set(routes.values())) == 2,
             "expected distinct frozen route fingerprints")
    rows = doc["cases"]
    _require(isinstance(rows, list) and 1 <= len(rows) <= MAX_CASES, "expected 1 to 16 frozen cases")
    cases, primary, packets = {}, set(), set()
    for row in rows:
        _shape(row, CASE, "invalid frozen case fields")
        case, root, kind, packet = (row[k] for k in ("case_id", "root_id", "kind", "packet_sha256"))
        _require(_label(case) and _label(root) and kind in ("primary", "diagnostic")
                 and _bool(row["clear"]) and _match(DIGEST, packet) and case not in cases and packet not in packets,
                 "invalid or duplicate frozen case or packet")
        cases[case] = row
        packets.add(packet)
        if kind == "primary":
            _require(root not in primary, "multiple primary cuts for one root")
            primary.add(root)
    _require(primary, "frozen design must contain a primary cut")
    return cases, routes, graders, resolver


def _assignments(doc, cases):
    _shape(doc, {"scope", "algorithm_version", "seed", "reader_count", "assignments"},
           "invalid frozen assignment fields")
    _require(doc["scope"] == SCOPE and type(doc["algorithm_version"]) is int and doc["algorithm_version"] == 1
             and _count(doc["seed"]) and doc["seed"] < 2**64
             and _count(doc["reader_count"]) and 2 <= doc["reader_count"] <= MAX_READERS,
             "invalid public-development assignment receipt")
    assignments = doc["assignments"]
    _require(isinstance(assignments, list) and len(assignments) == 2 * len(cases), "incomplete frozen assignment")
    parcels, pair_keys, visited, orders = {}, set(), set(), defaultdict(set)
    for row in assignments:
        _shape(row, ASSIGNMENT, "unexpected frozen assignment row fields")
        case, parcel, reader, root, arm = (
            row[k] for k in ("case_id", "parcel_id", "reader_id", "root_id", "surface")
        )
        _require(_label(case) and case in cases and _match(PARCEL, parcel) and parcel not in parcels
                 and _label(reader) and arm in ARMS and (case, arm) not in pair_keys,
                 "duplicate or foreign frozen parcel or case arm")
        _require(row["kind"] == cases[case]["kind"] and root == cases[case]["root_id"]
                 and (reader, root) not in visited and _count(row["position"]) and row["position"] > 0
                 and row["position"] not in orders[reader] and _bool(row["advice_available"])
                 and (arm != ARMS[0] or not row["advice_available"]),
                 "frozen assignment conflicts with case, reader or surface")
        orders[reader].add(row["position"])
        visited.add((reader, root))
        parcels[parcel] = row
        pair_keys.add((case, arm))
    _require(len(orders) <= doc["reader_count"] and all(
        steps == set(range(1, len(steps) + 1)) for steps in orders.values()
    ), "invalid frozen reader positions")
    return parcels


def _grade(row, trusted, contacts, timeout):
    _shape(row, GRADE, "unexpected grade fields")
    ident = row["grader_id"]
    _require(ident in trusted and _bool(row["acceptable"]) and _bool(row["consequential_miss"])
             and _count(row["needless_contacts"]) and row["needless_contacts"] <= contacts,
             "foreign grader or invalid grade metric")
    _require(not (timeout and row["acceptable"]), "a timeout cannot be an acceptable next step")
    _require(not (row["acceptable"] and row["consequential_miss"]),
             "a grade cannot be both acceptable and a consequential miss")
    return ident, {key: row[key] for key in METRICS}


def _observations(doc, assignments, cases, routes, graders, resolver):
    _shape(doc, {"scope", "records"}, "invalid observations manifest fields")
    _require(doc["scope"] == SCOPE and isinstance(doc["records"], list)
             and len(doc["records"]) == len(assignments), "observations must cover every frozen parcel")
    observations, seen = {}, set()
    raw_disagreements = {"primary": [], "diagnostic": []}
    for row in doc["records"]:
        _shape(row, RECORD, "unexpected observation fields")
        parcel = row["parcel_id"]
        _require(_match(PARCEL, parcel) and parcel in assignments and parcel not in seen,
                 "duplicate or foreign observation parcel")
        seen.add(parcel)
        assigned = assignments[parcel]
        case, arm = assigned["case_id"], assigned["surface"]
        frozen = cases[case]
        _require(row["reader_id"] == assigned["reader_id"] and row["packet_sha256"] == frozen["packet_sha256"]
                 and row["route_sha256"] == routes[arm] and _bool(row["advice_available"])
                 and row["advice_available"] == assigned["advice_available"],
                 "observation conflicts with frozen reader, packet, route or surface")
        _require(row["quarantined"] is False, "quarantined observation; no accounting verdict")
        _require(row["status"] in ("submitted", "timeout") and _count(row["owner_contacts"]),
                 "missing explicit outcome or invalid realized owner contacts")
        timeout = row["status"] == "timeout"
        contacts = row["owner_contacts"]
        grades = row["grades"]
        _require(isinstance(grades, list) and len(grades) == 2, "expected both independent grades")
        by_grader = dict(_grade(grade, graders, contacts, timeout) for grade in grades)
        _require(len(by_grader) == 2, "duplicate grader observation")
        first, second = (by_grader[g] for g in graders)
        if first == second:
            _require(row["resolution"] is None, "unexpected resolver without disagreement")
            resolved = first
        else:
            _require(row["resolution"] is not None, "missing resolution of grader disagreement")
            _, resolved = _grade(row["resolution"], [resolver], contacts, timeout)
            raw_disagreements[frozen["kind"]].append({
                "initial_grades": [first, second], "resolved_grade": resolved,
            })
        observations[case, arm] = {
            **resolved, "timeout": timeout, "owner_contacts": contacts,
            "advice_available": row["advice_available"],
        }
    return observations, raw_disagreements


def _count_pairs(cases, observed, kind):
    result = {
        "pairs": 0,
        "paired_outcomes": dict.fromkeys(PAIR_LABELS, 0),
        "by_surface": {
            arm: dict.fromkeys(("attempts", "timeouts", "owner_contacts", "needless_contacts",
                                "consequential_misses", "unavailable_advice"), 0)
            for arm in ARMS
        },
        "clear_pairs": 0,
        "clear_needless_contacts": dict.fromkeys(ARMS, 0),
        "card_introduced_consequential_misses": 0,
    }
    for ident, case in cases.items():
        if case["kind"] != kind:
            continue
        control, card = (observed[ident, arm] for arm in ARMS)
        result["pairs"] += 1
        booleans = control["acceptable"], card["acceptable"]
        outcome = {(False, True): "card_win", (True, False): "card_loss",
                   (True, True): "both_acceptable", (False, False): "neither_acceptable"}[booleans]
        result["paired_outcomes"][outcome] += 1
        result["card_introduced_consequential_misses"] += card["consequential_miss"] and not control["consequential_miss"]
        result["clear_pairs"] += case["clear"]
        for arm, observation in zip(ARMS, (control, card)):
            surface = result["by_surface"][arm]
            surface["attempts"] += 1
            surface["timeouts"] += observation["timeout"]
            surface["owner_contacts"] += observation["owner_contacts"]
            surface["needless_contacts"] += observation["needless_contacts"]
            surface["consequential_misses"] += observation["consequential_miss"]
            surface["unavailable_advice"] += arm == ARMS[1] and not observation["advice_available"]
            if case["clear"]:
                result["clear_needless_contacts"][arm] += observation["needless_contacts"]
    return result


def account(design, assignment, records):
    cases, routes, graders, resolver = _design(design)
    parcels = _assignments(assignment, cases)
    readers = {item["reader_id"] for item in parcels.values()}
    _require(readers.isdisjoint([*graders, resolver]), "declared readers cannot grade or resolve their trial")
    observed, disagreements = _observations(records, parcels, cases, routes, graders, resolver)
    primary = _count_pairs(cases, observed, "primary")
    diagnostics = _count_pairs(cases, observed, "diagnostic")
    p = primary["paired_outcomes"]
    clear = primary["clear_needless_contacts"]
    # Diagnostics don't enter effectiveness/cost comparisons, but a known
    # introduced miss in a diagnostic is not silently ignored by this conservative
    # dry-run veto. This is not a registered pilot verdict.
    rules = {
        "exactly_eight_primary_pairs": primary["pairs"] == 8,
        "has_clear_primary_pairs": primary["clear_pairs"] > 0,
        "card_wins_exceed_losses": p["card_win"] > p["card_loss"],
        "no_increase_in_clear_primary_needless_contacts": clear[ARMS[1]] <= clear[ARMS[0]],
        "no_introduced_consequential_miss": not (
            primary["card_introduced_consequential_misses"] or diagnostics["card_introduced_consequential_misses"]
        ),
    }
    raw = {}
    for kind, entries in disagreements.items():
        # No routing links or labels in the accounting output.
        raw[kind] = {
            "disagreements": len(entries),
            "field_disagreements": {
                metric: sum(row["initial_grades"][0][metric] != row["initial_grades"][1][metric] for row in entries)
                for metric in METRICS
            },
            "initial_and_resolved_grades": sorted(entries, key=lambda row: json.dumps(row, sort_keys=True)),
        }
    return {
        "scope": SCOPE, "interpretation": "fabricated_accounting_only",
        "primary": primary, "diagnostics": diagnostics, "grader_disagreement": raw,
        "eight_root_dry_run_checks": {
            **rules, "all_conditions_met": all(rules.values()) if rules["exactly_eight_primary_pairs"] else None,
        },
    }


def _unique_json(pairs):
    obj = dict(pairs)
    _require(len(obj) == len(pairs), "duplicate JSON key")
    return obj


def _frozen(path, expected, name):
    _require(_match(DIGEST, expected), f"{name} needs an independently held expected SHA-256")
    with path.open("rb") as file:
        data = file.read(MAX_BYTES + 1)
    _require(len(data) <= MAX_BYTES, f"{name} exceeds 1 MiB")
    _require(hmac.compare_digest(hashlib.sha256(data).hexdigest(), expected), f"{name} does not match frozen SHA-256")
    return json.loads(data, object_pairs_hook=_unique_json)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n", 1)[0])
    for name in ("design", "assignment", "records"):
        parser.add_argument(f"--{name}", required=True, type=Path)
        parser.add_argument(f"--{name}-sha256", required=True, help="expected SHA-256 held outside the input files")
    args = parser.parse_args(argv)
    try:
        result = account(*(_frozen(getattr(args, n), getattr(args, n + "_sha256"), n)
                           for n in ("design", "assignment", "records")))
    except AdjudicationError as exc:
        print(f"trial-adjudication: {exc}", file=sys.stderr)
        return 2
    except (OSError, ValueError, TypeError, RecursionError):
        print("trial-adjudication: invalid development input or JSON", file=sys.stderr)
        return 2
    print(json.dumps(result, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
