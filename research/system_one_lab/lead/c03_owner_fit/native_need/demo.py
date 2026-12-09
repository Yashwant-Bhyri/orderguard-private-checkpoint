"""Inspect the actual public Python method with a one-call offline double; no model or order effects."""
import json
from pathlib import Path
from orderguard_review import review_scope_and_need

D = Path(__file__).resolve().parent
REVIEW = {"period_id": "paper-week-12", "as_of": "2026-03-16T09:00:00Z"}
ORDER = {"book_id": "paper-blue", "ticker": "SYN", "side": "buy", "quantity": 40,
         "quantity_unit": "whole_units", "limit_price": 5, "trusted_price": 5, "notional_usd": 200}
MANDATE = {"symbols": ["SYN"], "sides": ["buy"], "maxOrderNotionalUsd": 300}

class Fixed:
    def ask(self, state, questions):
        return {"match": {"type": "noul", "noul": 0.95}}

def compare():
    pins = dict(line.split() for line in (D / "source_pins.txt").read_text().splitlines())
    result = []
    for arm in ("needed", "already-covered", "not-supplied"):
        source = (D / (arm + ".json")).read_bytes() if arm in pins else None
        r = review_scope_and_need(MANDATE, ORDER, "Buying forty SYN units for this week's usual purchase.",
                                  decisions=Fixed(), need_record=source, expected_need_sha256=pins.get(arm), **REVIEW)
        result.append({"arm": arm, "agent_match_probability_from_offline_double": r["agent_intent_advice"]["match_probability"],
                       "documented_need": r["documented_need"]})
    return {"reach": "public review library, not live execution", "notional_comparison": "40 x 5 = 200 vs stated 300 single-order cap only",
            "observations": result}

if __name__ == "__main__":
    print(json.dumps(compare(), indent=2, sort_keys=True))
