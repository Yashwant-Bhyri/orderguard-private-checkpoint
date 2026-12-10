"""Prompt-only contrastive action-fit experiment on the existing compact wire."""
from dataclasses import asdict
import json
import os
import subprocess
import sys

from ..memory_optional_action_fit import action_fit as verbose
from ..memory_optional_compact_coverage import coverage as compact
from ..memory_optional_context import router as r
from ..memory_optional_local_ranking import ranking as native


RESULT = "og.memory-optional-contrastive-no-fit.result/v1"
WORKER = "research.memory_optional_contrastive_no_fit.backend"
ARMS = ("baseline", "contrastive")


def contrast_rank(model, need, views):
    if model is None:
        return "LOCAL_UNAVAILABLE", "DISABLED", (), False
    if (os.environ.get("OG_OPTIONAL_RANKING_ISOLATED") != "1"
            or os.environ.get("OG_LOCAL_RANK_PORT") != str(model.port)
            or os.environ.get("OG_LOCAL_RANK_MODEL") != model.name):
        return "LOCAL_UNAVAILABLE", "ISOLATED_HOST_REQUIRED", (), False
    if not views:
        return "LOCAL_UNAVAILABLE", "NO_CANDIDATES", (), False
    cards = native.cards(need, views)
    if len(views) > native.MAX_CARDS or len(r.raw_json(cards)) > native.MAX_INPUT:
        return "LOCAL_UNAVAILABLE", "CARD_BUDGET", (), False
    try:
        result = subprocess.run([sys.executable, "-B", "-m", WORKER],
                                input=r.raw_json({"model": asdict(model), "cards": cards}),
                                capture_output=True, timeout=model.timeout_seconds, check=False)
    except (OSError, subprocess.TimeoutExpired):
        return "LOCAL_UNAVAILABLE", "BACKEND_TIMEOUT_OR_UNREACHABLE", (), False
    if result.returncode or result.stderr or not 0 < len(result.stdout) <= 16384:
        return "LOCAL_UNAVAILABLE", "BACKEND_REPLY_UNAVAILABLE", (), False
    verified = False
    try:
        report = json.loads(result.stdout.decode("utf-8"), object_pairs_hook=r._pairs)
        r._fields(report, "status model_verified content")
        verified = report["model_verified"] is True
        if report["status"] == "MODEL_UNVERIFIED":
            return "LOCAL_UNAVAILABLE", "MODEL_UNVERIFIED", (), False
        if report["status"] == "BACKEND_UNREACHABLE":
            return "LOCAL_UNAVAILABLE", "BACKEND_UNREACHABLE", (), verified
        if report["status"] != "REPLY" or not verified:
            return "LOCAL_REFUSED", "INVALID_NATIVE_REPLY", (), verified
        ranked = compact.parse_compact(report["content"], tuple(item.id for item in views))
    except (ValueError, TypeError, KeyError, RecursionError):
        return "LOCAL_REFUSED", "INVALID_COMPACT_COVERAGE", (), verified
    return ("LOCAL_RANKED", None, ranked, True) if ranked else ("LOCAL_ABSTAINED", "NO_ACTION_FIT", (), True)


def compare(corpus, consumers, seeds, arcs, arm, model,
            baseline=compact.compact_rank, contrastive=contrast_rank, *, call_order="baseline-first"):
    control_orders = {"baseline-first": "verbose-first", "contrastive-first": "compact-first"}
    if call_order not in control_orders:
        raise r.Refused("unsupported comparison order")
    rows, visible = compact.compare(corpus, consumers, seeds, arcs, arm, model,
                                    verbose_rank=baseline, compact=contrastive,
                                    call_order=control_orders[call_order])
    for row in rows:
        row["baseline"] = row.pop("verbose")
        row["contrastive"] = row.pop("compact")
    return rows, visible


def annotate(results, admitted, path, pin, corpus_pin, enrollment_pin):
    gold = r.load_gold(admitted, path, pin, corpus_pin, enrollment_pin)
    for row in results:
        truth = gold[row["consumer"]]
        row["metrics"] = {key: (r.comparison_metrics(row[key]["feed_ids"], truth)
                                if row[key]["status"] in verbose.VALID else None) for key in ARMS}
    return results


def output(status, rows=(), model=None, *, call_order=None):
    return {**native.output(status, rows, model), "schema": RESULT, "call_order": call_order}
