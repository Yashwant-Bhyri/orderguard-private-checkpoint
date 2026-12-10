"""Compact versioned eligibility map under the unchanged shadow action-fit rubric."""
from dataclasses import asdict
import json
import os
import subprocess
import sys

from ..memory_optional_action_fit import action_fit as verbose
from ..memory_optional_context import router as r
from ..memory_optional_local_ranking import ranking as native


RESULT = "og.memory-optional-compact-coverage.result/v1"
VERSION = 1
CODES = tuple(f"{letter}{support}{effect}" for letter in "DTNU" for support in "01" for effect in "01")
WORKER = "research.memory_optional_compact_coverage.backend"
ARMS = ("verbose", "compact")


def parse_compact(content, ids):
    """Full exact ID coverage plus gate-consistent order, or entirely refused."""
    if type(content) is not str or not 0 < len(content.encode("utf-8")) <= verbose.MAX_REVIEW:
        raise r.Refused("invalid compact review length")
    ordered_ids = tuple(r._match(i) for i in ids)
    expected = set(ordered_ids)
    if len(expected) != len(ordered_ids) or len(expected) > native.MAX_CARDS:
        raise r.Refused("invalid selected input IDs")
    data = json.loads(content, object_pairs_hook=r._pairs)
    r._fields(data, "v eligibility ranked_ids")
    if type(data["v"]) is not int or data["v"] != VERSION:
        raise r.Refused("unknown compact review version")
    slots = data["eligibility"]
    if type(slots) is not dict or set(slots) != expected:
        raise r.Refused("incomplete or foreign candidate coverage")
    if any(type(value) is not str or value not in CODES for value in slots.values()):
        raise r.Refused("invalid typed eligibility code")
    ranked = native.parse_ranks(r.raw_json({"ranked_ids": data["ranked_ids"]}).decode("utf-8"), ordered_ids)
    positive = {ident for ident, code in slots.items() if code in ("D11", "T11")}
    if set(ranked) != positive:
        raise r.Refused("ranked IDs contradict one or more eligibility gates")
    return ranked


def compact_rank(model, need, views):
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
        run = subprocess.run([sys.executable, "-B", "-m", WORKER],
                             input=r.raw_json({"model": asdict(model), "cards": cards}),
                             capture_output=True, timeout=model.timeout_seconds, check=False)
    except (OSError, subprocess.TimeoutExpired):
        return "LOCAL_UNAVAILABLE", "BACKEND_TIMEOUT_OR_UNREACHABLE", (), False
    if run.returncode or run.stderr or not 0 < len(run.stdout) <= 16384:
        return "LOCAL_UNAVAILABLE", "BACKEND_REPLY_UNAVAILABLE", (), False
    verified = False
    try:
        response = json.loads(run.stdout.decode("utf-8"), object_pairs_hook=r._pairs)
        r._fields(response, "status model_verified content")
        verified = response["model_verified"] is True
        if response["status"] == "MODEL_UNVERIFIED":
            return "LOCAL_UNAVAILABLE", "MODEL_UNVERIFIED", (), False
        if response["status"] == "BACKEND_UNREACHABLE":
            return "LOCAL_UNAVAILABLE", "BACKEND_UNREACHABLE", (), verified
        if response["status"] != "REPLY" or not verified:
            return "LOCAL_REFUSED", "INVALID_NATIVE_REPLY", (), verified
        ranked = parse_compact(response["content"], tuple(item.id for item in views))
    except (ValueError, TypeError, KeyError, RecursionError):
        return "LOCAL_REFUSED", "INVALID_COMPACT_COVERAGE", (), verified
    return ("LOCAL_RANKED", None, ranked, True) if ranked else ("LOCAL_ABSTAINED", "NO_ACTION_FIT", (), True)


def compare(corpus, consumers, seeds, arcs, arm, model,
            verbose_rank=verbose.fit_rank, compact=compact_rank, *, call_order="verbose-first"):
    # Reuse both exact candidate materialization and old response packing.
    if call_order not in ("verbose-first", "compact-first"):
        raise r.Refused("unsupported comparison order")
    if call_order == "verbose-first":
        ordered = ("verbose", "compact")
        first, second = verbose_rank, compact
    else:
        ordered = ("compact", "verbose")
        first, second = compact, verbose_rank
    results, visible = verbose.compare(corpus, consumers, seeds, arcs, arm, model,
                                       rank_only=first, action_fit=second)
    for row in results:
        row[ordered[0]] = row.pop("rank_only")
        row[ordered[1]] = row.pop("action_fit")
    return results, visible


def annotate(results, admitted, path, pin, corpus_pin, enrollment_pin):
    gold = r.load_gold(admitted, path, pin, corpus_pin, enrollment_pin)
    for row in results:
        truth = gold[row["consumer"]]
        row["metrics"] = {key: (r.comparison_metrics(row[key]["feed_ids"], truth)
                                if row[key]["status"] in verbose.VALID else None) for key in ARMS}
    return results


def output(status, results=(), model=None, *, call_order=None):
    return {**native.output(status, results, model), "schema": RESULT, "call_order": call_order}
