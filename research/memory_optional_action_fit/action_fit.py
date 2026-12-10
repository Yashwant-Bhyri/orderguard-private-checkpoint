"""Strict shadow-only action-fit eligibility with an unchanged rank-only control."""
from dataclasses import asdict
import json
import os
import subprocess
import sys

from ..memory_optional_candidate_selection import selection
from ..memory_optional_context import router as r
from ..memory_optional_local_ranking import ranking as native


RESULT = "og.memory-optional-action-fit.result/v1"
FIT = frozenset(("direct", "transfer", "none", "uncertain"))
VALID = frozenset(("LOCAL_RANKED", "LOCAL_ABSTAINED"))
MAX_REVIEW = 8192
WORKER = "research.memory_optional_action_fit.backend"
ARMS = ("rank_only", "action_fit")


def parse_review(content, ids):
    """Fail the whole review if even one scoped input row or gate is inconsistent."""
    if type(content) is not str or not 0 < len(content.encode("utf-8")) <= MAX_REVIEW:
        raise r.Refused("invalid review content length")
    expected = set(ids)
    reply = json.loads(content, object_pairs_hook=r._pairs)
    r._fields(reply, "reviews ranked_ids")
    reviewed, admitted = set(), set()
    for row in r._list(reply["reviews"], len(ids), len(ids)):
        r._fields(row, "id fit support effect")
        ident = r._match(row["id"])
        fit = row["fit"]
        if (ident not in expected or ident in reviewed or type(fit) is not str or fit not in FIT
                or type(row["support"]) is not bool or type(row["effect"]) is not bool):
            raise r.Refused("missing, repeated, unscoped, or invalid review")
        reviewed.add(ident)
        if fit in ("direct", "transfer") and row["support"] and row["effect"]:
            admitted.add(ident)
    if reviewed != expected:
        raise r.Refused("not every candidate was reviewed")
    ranked = native.parse_ranks(r.raw_json({"ranked_ids": reply["ranked_ids"]}).decode("utf-8"), ids)
    if set(ranked) != admitted:
        raise r.Refused("ranked IDs must exactly match the assessed eligible set")
    return ranked


def fit_rank(model, need, views):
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
        reply = json.loads(result.stdout.decode("utf-8"), object_pairs_hook=r._pairs)
        r._fields(reply, "status model_verified content")
        verified = reply["model_verified"] is True
        if reply["status"] == "MODEL_UNVERIFIED":
            return "LOCAL_UNAVAILABLE", "MODEL_UNVERIFIED", (), False
        if reply["status"] == "BACKEND_UNREACHABLE":
            return "LOCAL_UNAVAILABLE", "BACKEND_UNREACHABLE", (), verified
        if reply["status"] != "REPLY" or not verified:
            return "LOCAL_REFUSED", "INVALID_NATIVE_REPLY", (), verified
        ranked = parse_review(reply["content"], tuple(item.id for item in views))
    except (ValueError, TypeError, KeyError, RecursionError):
        return "LOCAL_REFUSED", "INVALID_ACTION_FIT_REVIEW", (), verified
    return ("LOCAL_RANKED", None, ranked, True) if ranked else ("LOCAL_ABSTAINED", "NO_ACTION_FIT", (), True)


def _redact(verdict, by_id, consumer):
    status, reason, ranked, verified = verdict
    if (len(set(ranked)) != len(ranked) or not set(ranked) <= set(by_id)
            or status not in VALID | {"LOCAL_UNAVAILABLE", "LOCAL_REFUSED"}
            or (status in VALID and verified is not True)
            or (status == "LOCAL_RANKED") != bool(ranked)):
        raise r.Refused("ranker returned an out-of-scope or incoherent outcome")
    packed = r._pack(tuple(by_id[id_] for id_ in ranked), consumer)
    return {"status": status, "reason": reason, "model_verified": verified, "ranked_ids": list(ranked),
            # Match previous source-reference wire caps without exposing references.
            "feed_ids": [item["id"] for item in packed["items"]], "reference_bytes": packed["bytes"]}


def compare(corpus, consumers, seeds, arcs, arm, model,
            rank_only=native.model_rank, action_fit=fit_rank):
    if len(consumers) > native.MAX_ROLES:
        raise r.Refused("too many roles for one bounded experiment")
    out, admitted = [], {}
    for consumer in consumers:
        visible = r.eligible(corpus, consumer)
        recent, linked, _ = selection.candidate_pools(visible, consumer, seeds[consumer.consumer], arcs)
        chosen = recent if arm == "recent" else linked
        by_id = {item.id: item for item in chosen}
        cards = tuple(r.ScoringItem(item.id, item.topic, item.summary) for item in chosen)
        # An empty pool cannot make a model claim. Inference errors are not
        # relabeled as evidence-based empty votes or replaced with a fallback.
        verdicts = (rank_only(model, consumer.need, cards), action_fit(model, consumer.need, cards)) if cards else (
            ("LOCAL_UNAVAILABLE", "NO_CANDIDATES", (), False),) * 2
        out.append({"consumer": consumer.consumer, "scope": asdict(consumer.scope), "arm": arm,
                    "candidate_ids": list(by_id),
                    **{key: _redact(verdict, by_id, consumer) for key, verdict in zip(ARMS, verdicts, strict=True)}})
        admitted[consumer.consumer] = frozenset(item.id for item in visible)
    return out, admitted


def annotate(results, admitted, path, pin, corpus_pin, enrollment_pin):
    gold = r.load_gold(admitted, path, pin, corpus_pin, enrollment_pin)
    for row in results:
        truth = gold[row["consumer"]]
        row["metrics"] = {key: (r.comparison_metrics(row[key]["feed_ids"], truth)
                                if row[key]["status"] in VALID else None) for key in ARMS}
    return results


def output(status, results=(), model=None):
    return {**native.output(status, results, model), "schema": RESULT}
