"""Pure accounting for the authored scope set. A missing response is not a scored decision."""
from __future__ import annotations

from collections import Counter
from math import isfinite

SCHEMA = "og.scope-evaluation/v2"
CLASSES = ("matching", "mismatching")


def rate(n, d):
    return round(n / d, 4) if d else None


def counts(rows, warn_at):
    """Count opportunities, not merely returned actions ('none' also occurs on failed calls)."""
    scored = [r for r in rows if r["mismatch"] is not None]
    correct = sum((r["mismatch"] >= warn_at) == bool(r["label"]) for r in scored)
    return {"submitted": len(rows), "scored": len(scored), "no_advice": len(rows) - len(scored),
            "correct": correct, "incorrect": len(scored) - correct,
            "holds": sum(r["action"] == "hold" for r in scored),
            "warnings_or_holds": sum(r["action"] in ("warn", "hold") for r in scored)}


def coverage(rows, warn_at):
    return {"overall": counts(rows, warn_at), **{
        name: counts([r for r in rows if r["label"] == label], warn_at)
        for label, name in enumerate(CLASSES)}}


def route_counts(results):
    """One observed route per invocation incl. no-advice. Configuration and live inference are distinct."""
    tally = Counter()
    for r in results:
        o = r["advice"].get("origin") or {}
        tally[(o.get("configured_model"), o.get("request_model"), o.get("route", "unobserved"),
               o.get("live_model_inference_this_call"))] += 1
    return [{"configured_model": c, "request_model": q, "route": k, "live_inference_this_call": live, "calls": n}
            for (c, q, k, live), n in tally.items()]


def checked_coverage(report):
    """Read a versioned or pre-v2 report. Count old rows, never trust a rounded zero as an opportunity."""
    rows = report["rows"]
    if (not isinstance(rows, list) or len(rows) != report["n"] or
            len({r["id"] for r in rows}) != len(rows) or
            any(type(r["label"]) is not int or r["label"] not in (0, 1) or
                r["action"] not in ("none", "warn", "hold") or
                (r["mismatch"] is not None and (type(r["mismatch"]) not in (int, float) or
                 not isfinite(r["mismatch"]) or not 0 <= r["mismatch"] <= 1)) for r in rows)):
        raise ValueError("invalid scope rows")
    c = coverage(rows, report["warn_at"])
    if report["no_advice"] != c["overall"]["no_advice"] or ("coverage" in report and report["coverage"] != c):
        raise ValueError("scope summary does not match rows")
    if "schema" in report and report["schema"] != SCHEMA:
        raise ValueError("unsupported scope report schema")
    if report.get("schema") == SCHEMA:
        origins = report["observed_routes"]
        if ("coverage" not in report or
                any(type(o["calls"]) is not int or o["calls"] <= 0 for o in origins) or
                sum(o["calls"] for o in origins) != len(rows)):
            raise ValueError("incomplete scope receipt")
    return c


def readback(report):
    """Text suitable for both the CLI and the models evidence report; does not run the evaluator."""
    c = checked_coverage(report)
    all_ = c["overall"]
    n, s, k = (all_[key] for key in ("submitted", "scored", "correct"))
    lines = [f"Coverage: {s}/{n} submitted cases scored; {n-s} with no advice.",
             (f"Correct among scored: {k}/{s} ({k/s:.1%})." if s else "Correct among scored: not measured (no scored cases).")
             + f" Of {n} submitted, {k} received a scored correct answer. Unanswered cases are neither correct nor incorrect."]
    for name in CLASSES:
        g = c[name]
        value = (f'{g["holds"]}/{g["scored"]} scored cases' if g["scored"] else "not measured")
        lines.append(f'Hold recommendations on {name}: {value} ({g["scored"]}/{g["submitted"]} submitted cases scored).')
    pairs = c["matching"]["scored"] * c["mismatching"]["scored"]
    a = report["auc"]
    lines.append(f"AUC: {a:.2f} ({pairs} cross-class pairs)." if pairs and a is not None
                 else "AUC: not measured (requires scored examples in both classes)." if not pairs else "AUC: not reported.")
    lines.append(f'Configured model label: {report["model"]}.')
    if "observed_routes" in report:
        for o in report["observed_routes"]:
            live = {None: "unverified", False: "no", True: "yes"}[o["live_inference_this_call"]]
            q, configured = o.get("request_model"), o.get("configured_model")
            lines.append(f'Observed route: {o["route"]} ({o["calls"]} calls; live inference: {live}'
                         + (f"; configured on call: {configured}" if configured != report["model"] else "")
                         + (f"; request model: {q}" if q is not None else "") + ").")
    else:
        lines.append("Observed route: not recorded in this report. A configured label does not identify who answered.")
    return lines
