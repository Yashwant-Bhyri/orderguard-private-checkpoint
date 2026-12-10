"""Verify an offline public-development evidence offer against an explicit request.

Pipe one review_handoff JSON result on stdin. Independently supply its expected
route, scope, aware knowledge instant and exact producer byte cap. The intake
resolves only that pinned route again, compares the full canonical offer and
packet, and returns those original packet values with a read-only receipt.
This is not a native receiver, trust in a self-reported hash, an authorization
or a model/advice route. A rejected offer never falls back to another route.
"""
from __future__ import annotations

import argparse
import hmac
import json
import sys

import review_handoff as handoff

coverage = handoff.coverage
ROUTES = ("broad", handoff.NARROW_ROUTE)
PACKET_FIELDS = {"case_id", "scope", "as_of", "as_of_clock", "question", "evidence"}
WIRE_LIMIT = 64 * 1024
MODE = "public_development_pinned_evidence_intake"


class IntakeRejected(ValueError):
    """An offer is not acceptable for this independently selected request."""


class IntakeParser(argparse.ArgumentParser):
    def error(self, message):
        self.exit(2, "receive-evidence: explicit route, scope, aware cut and bounded byte cap required; see --help\n")


def _require(condition, reason):
    if not condition:
        raise IntakeRejected(reason)


def _no_constants(_value):
    raise IntakeRejected("invalid evidence offer JSON")


def _decode(raw):
    _require(0 < len(raw) <= WIRE_LIMIT, "missing or oversized evidence offer")
    return json.loads(raw.decode("utf-8"), object_pairs_hook=coverage._unique, parse_constant=_no_constants)


def receive(offer, *, expected_route, expected_scope, expected_known_cut, budget_bytes):
    _require(expected_route in ROUTES and coverage._matches(coverage.CASE_SCOPE, expected_scope)
             and type(budget_bytes) is int and 0 <= budget_bytes <= coverage.MAX_BUDGET,
             "invalid independent evidence request")
    try:
        cut = coverage._time(expected_known_cut)
    except (ValueError, TypeError):
        raise IntakeRejected("invalid independent evidence knowledge cut") from None

    _require(isinstance(offer, dict) and offer.get("status") == "complete_for_declared_sources",
             "offer has no complete evidence packet")
    _require(offer.get("route") == expected_route, "offer does not match the expected route")
    _require(offer.get("grants_authority") is False and offer.get("new_effect") is False,
             "expected a read-only evidence offer")
    packet = offer.get("packet")
    _require(isinstance(packet, dict) and set(packet) == PACKET_FIELDS, "invalid evidence packet fields")
    _require(packet["scope"] == expected_scope and packet["as_of_clock"] == "knowledge_only",
             "offer does not match the expected scope or clock")
    _require(coverage._time(packet["as_of"]) == cut, "offer does not match the expected knowledge cut")

    offered = coverage._canonical_bytes(packet)
    cap = offer.get("capacity")
    _require(len(offered) <= budget_bytes, "offer exceeds the expected canonical byte cap")
    _require(isinstance(cap, dict) and cap.get("unit") == coverage.CAPACITY_UNIT
             and type(cap.get("budget_bytes")) is int and cap["budget_bytes"] == budget_bytes
             and type(cap.get("published_packet_bytes")) is int and cap["published_packet_bytes"] == len(offered),
             "offer capacity does not match the independent byte request")
    digest = coverage._hash(offered)
    _require(coverage._matches(coverage.SHA, offer.get("packet_sha256"))
             and hmac.compare_digest(digest, offer["packet_sha256"]), "offer packet digest does not verify")

    # Choose the independently expected route. The offer never supplies a
    # manifest, URL, source path or fallback for the fresh resolution.
    pinned = handoff.review(expected_route, budget_bytes)
    _require(pinned["status"] == "complete_for_declared_sources", "pinned selection unavailable for this request")
    _require(coverage._canonical_bytes(pinned["packet"]) == offered
             and hmac.compare_digest(pinned["packet_sha256"], digest)
             and coverage._canonical_bytes(pinned) == coverage._canonical_bytes(offer),
             "offer differs from the independently resolved pinned evidence")

    receipt = {
        "mode": MODE, "status": "verified_pinned_evidence_only",
        "route": expected_route, "scope": expected_scope, "knowledge_cut": packet["as_of"],
        "packet_sha256": digest, "canonical_packet_bytes": len(offered), "budget_bytes": budget_bytes,
        "read_only": True, "grants_authority": False, "new_effect": False,
    }
    if expected_route == handoff.NARROW_ROUTE:
        # Retain the already verified scope boundary, not an interpretation or
        # decision. Neither field changes any byte of the evidence packet.
        receipt.update(broad_question_status=pinned["broad_question_status"], scope_note=pinned["scope_note"])
    return {"packet": packet, "receipt": receipt}


def main(argv=None):
    parser = IntakeParser(description=__doc__.split("\n", 1)[0])
    parser.add_argument("--expect-route", choices=ROUTES, required=True)
    parser.add_argument("--expect-scope", required=True)
    parser.add_argument("--expect-known-cut", required=True, help="full ISO timestamp with timezone")
    parser.add_argument("--budget-bytes", type=int, required=True, help="independently expected producer byte cap")
    args = parser.parse_args(argv)
    try:
        result = receive(_decode(sys.stdin.buffer.read(WIRE_LIMIT + 1)),
                         expected_route=args.expect_route, expected_scope=args.expect_scope,
                         expected_known_cut=args.expect_known_cut, budget_bytes=args.budget_bytes)
        output = coverage._canonical_bytes(result)
    except IntakeRejected as exc:
        print(f"receive-evidence: {exc}", file=sys.stderr)
        return 2
    except (OSError, ValueError, TypeError, KeyError, RecursionError):
        print("receive-evidence: invalid or unavailable pinned evidence", file=sys.stderr)
        return 2
    sys.stdout.buffer.write(output + b"\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
