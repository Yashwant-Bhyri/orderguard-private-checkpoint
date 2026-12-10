"""Choose a bounded public-fiction review route; a blocked broad route never falls back.

The narrow route considers only coordinator reports about the proposed drill
and reported use of a scorecard. It is not a smaller answer to the broad
owner-purpose question. Neither route models decisions or grants authority.
"""
from __future__ import annotations

import argparse
import json
import sys

import compile_review as coverage

BROAD_CASE = "case-027"
NARROW_ROUTE = "reported-scorecard-scope"
NARROW_CASE = "case-reported-scorecard-scope"
NARROW_PIN = "43754788e6afb06424db3a4877716e06e45608207cdce5aae4230236fe11b905"
NARROW_SCOPE = "mina-incident-review"
NARROW_CUT = "2026-11-23T12:00:00Z"
NARROW_IDS = ["P04", "P06"]
SCOPE_NOTE = (
    "These coordinator reports describe a proposal and its reported application. "
    "They are not independent corroboration or proof of the owner's purpose, an actual result, or permission."
)


class RouteParser(argparse.ArgumentParser):
    def error(self, message):
        self.exit(2, "review-handoff: expected an explicit valid route and bounded byte budget; see --help\n")


def _narrow_manifest():
    doc = json.loads(coverage._read_pinned(f"{NARROW_CASE}.json", NARROW_PIN), object_pairs_hook=coverage._unique)
    coverage._shape(doc, {"version", "cut", "sources"})
    cut, sources = doc["cut"], doc["sources"]
    coverage._shape(cut, coverage.CUT)
    coverage._need(doc["version"] == coverage.VERSION and cut["scope"] == NARROW_SCOPE
                   and cut["as_of"] == NARROW_CUT and cut["required_ids"] == NARROW_IDS
                   and coverage._text(cut["question"]) and isinstance(sources, list) and len(sources) == 1)
    source = sources[0]
    coverage._shape(source, coverage.SOURCE)
    coverage._need(source["path"] == "chapter-b.txt" and isinstance(source["spans"], list)
                   and all(isinstance(row, dict) for row in source["spans"])
                   and [row.get("id") for row in source["spans"]] == NARROW_IDS
                   and source["spans"][0].get("requires") == []
                   and source["spans"][1].get("requires") == ["P04"])
    return cut, sources


def _narrow(budget_bytes):
    common = {
        "mode": "public_development_review_handoff", "route": NARROW_ROUTE,
        "broad_question_status": "not_evaluated_by_this_route",
        "grants_authority": False, "new_effect": False,
    }
    cut, sources = _narrow_manifest()
    locator = {"case_id": NARROW_CASE, "scope": cut["scope"], "as_of": cut["as_of"]}
    unavailable = {**common, "status": "unavailable", "reason": "declared_evidence_coverage_unverified", "locator": locator}
    try:
        evidence = coverage._evidence(cut, sources)
    except coverage.SourceUnverified as exc:
        return {**unavailable, "required_source_ids": exc.required_ids}
    except (OSError, ValueError, TypeError, KeyError, RecursionError):
        return unavailable
    packet = {**locator, "as_of_clock": "knowledge_only", "question": cut["question"], "evidence": evidence}
    exact = coverage._canonical_bytes(packet)
    capacity = {"unit": coverage.CAPACITY_UNIT, "budget_bytes": budget_bytes, "required_packet_bytes": len(exact)}
    if len(exact) > budget_bytes:
        return {**common, "status": "blocked_required_context_budget", "reason": "required_packet_exceeds_budget",
                "locator": locator, "capacity": capacity}
    return {
        **coverage._publish_packet(common, packet, exact),
        "capacity": {**capacity, "published_packet_bytes": len(exact)},
        "scope_note": SCOPE_NOTE,
    }


def review(route, budget_bytes):
    coverage._need(route in ("broad", NARROW_ROUTE)
                   and type(budget_bytes) is int and 0 <= budget_bytes <= coverage.MAX_BUDGET)
    if route == NARROW_ROUTE:
        return _narrow(budget_bytes)
    result = {**coverage.compile_review(BROAD_CASE, budget_bytes=budget_bytes), "route": "broad"}
    if result["status"] == "blocked_required_context_budget":
        result["selection_suggestion"] = {
            "route": NARROW_ROUTE, "requires_explicit_selection": True,
            "scope_note": (
                "That separate route asks only what the coordinator reports say. "
                "It was not evaluated here and does not answer the broad owner question."
            ),
        }
    return result


def main(argv=None):
    parser = RouteParser(description=__doc__.split("\n", 1)[0])
    parser.add_argument("--route", choices=("broad", NARROW_ROUTE), required=True)
    parser.add_argument("--budget-bytes", type=int, required=True, help="maximum exact canonical UTF-8 packet bytes")
    args = parser.parse_args(argv)
    if not 0 <= args.budget_bytes <= coverage.MAX_BUDGET:
        parser.error("budget outside allowed fixture range")
    try:
        data = review(args.route, args.budget_bytes)
        rendered = json.dumps(data, ensure_ascii=False, sort_keys=True, indent=2)
        rendered.encode("utf-8")
    except (OSError, ValueError, TypeError, KeyError, RecursionError):
        print("review-handoff: pinned synthetic route unavailable", file=sys.stderr)
        return 2
    print(rendered)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
