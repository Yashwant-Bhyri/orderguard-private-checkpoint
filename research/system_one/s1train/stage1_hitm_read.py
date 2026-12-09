"""Read the existing Stage 1 HITM criterion from a score file. No model, threshold fitting, or writes.

python stage1_hitm_read.py --scores <scores.json> --model <row-name>
Exit 0 = HITM arm met; 1 = measured below; 2 = not evaluable. Never decides the separate gold arm.
"""
from __future__ import annotations

import argparse
import json
import math
from pathlib import Path

from binary_scores import SCHEMA

THRESHOLD = 77.2  # Fixed Stage 1 HITM arm in CODEX_RUNBOOK.md; no fitting or override.
COUNT_FIELDS = ("expected", "with_record", "valid", "correct", "incorrect")


def nonnegative(value):
    if type(value) is not int or value < 0:
        raise ValueError("invalid count")
    return value


def _decline(reason):
    return {"status": "not_evaluable", "threshold": THRESHOLD, "gate_metric": None, "reason": reason}


def inspect_hitm(result):
    """Authenticate nothing about weights or benchmark identity; validate internal evidence for this one arm."""
    if not isinstance(result, dict) or result.get("schema") != SCHEMA:
        return _decline("No v2 HITM coverage receipt. A missing/legacy metric cannot count as below threshold.")
    try:
        cov = result["coverage"]
        pos, neg, total = [dict((k, nonnegative(cov[g][k])) for k in COUNT_FIELDS)
                           for g in ("positive", "negative", "overall")]
        if (any(pos[k] + neg[k] != total[k] for k in COUNT_FIELDS)
                or any(not g["expected"] >= g["with_record"] >= g["valid"] == g["correct"] + g["incorrect"]
                       for g in (pos, neg))
                or nonnegative(result["n"]) != total["valid"]):
            raise ValueError("inconsistent coverage")
        conf = result["confusion"]
        if [nonnegative(conf[key]) for key in ("tp","fn","tn","fp")] != [
                pos["correct"], pos["incorrect"], neg["correct"], neg["incorrect"]]:
            raise ValueError("class counts disagree with confusion matrix")
        n, v = total["expected"], total["valid"]
        if not pos["valid"] or not neg["valid"]:
            return _decline(f"At least one class has no valid answer: positive {pos['valid']}/{pos['expected']}, "
                            f"negative {neg['valid']}/{neg['expected']}. Balanced accuracy not measured for this gate.")
        if v != n:
            return _decline(f"Only {v}/{n} expected IDs had a valid answer (positive {pos['valid']}/{pos['expected']}, "
                            f"negative {neg['valid']}/{neg['expected']}). A conditional score is not the full-front result.")
        records = result["output_records"]
        if (sum(nonnegative(v) for v in result["unscored_expected"].values()) or
                nonnegative(records["received"]) != n or any(nonnegative(records[k]) for k in
                    ("unknown_id", "unattributable", "invalid_or_ambiguous_json"))):
            return _decline("Generation records do not reconcile one-to-one with the declared reference population.")
        # Match the actual scorer's reported precision. Zero is a valid measured value.
        computed = round(50 * (conf["tp"] / pos["valid"] + conf["tn"] / neg["valid"]), 1)
        x = result["bal_acc"]
        if type(x) not in (int, float) or not math.isfinite(x) or x != computed:
            raise ValueError("balanced accuracy disagrees with class counts")
    except (KeyError, TypeError, ValueError, AttributeError):
        return _decline("Missing or inconsistent v2 counts/metric. No numeric comparison made.")
    return {"status": "met" if x >= THRESHOLD else "below", "threshold": THRESHOLD, "gate_metric": x,
            "reason": f"All {n}/{n} declared IDs had valid answers; positive {pos['valid']}, negative {neg['valid']}."}


def _unique(pairs):
    obj = {}
    for k, v in pairs:
        if k in obj:
            raise ValueError("duplicate field in score file")
        obj[k] = v
    return obj


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--scores", type=Path, required=True)
    ap.add_argument("--model", required=True, help="row name in the score file, not proof of model identity")
    args = ap.parse_args(argv)
    try:
        table = json.loads(args.scores.read_text(encoding="utf-8"), object_pairs_hook=_unique)
        r = inspect_hitm(table[args.model]["hitm"])
    except (KeyError, TypeError, OSError, ValueError):
        r = _decline("Score file unreadable, ambiguous, or missing the requested HITM row.")
    state = r["status"]
    comparison = (f"measured {r['gate_metric']:.1f}% vs fixed {THRESHOLD:.1f}%" if state != "not_evaluable"
                  else "no threshold comparison")
    print(f"Stage 1 HITM arm: {state.upper()} ({comparison}). {r['reason']}")
    print("This reads a reported cohort only; it does not verify the model/front identity, select a base, or start training.")
    return {"met": 0, "below": 1, "not_evaluable": 2}[state]


if __name__ == "__main__":
    raise SystemExit(main())
