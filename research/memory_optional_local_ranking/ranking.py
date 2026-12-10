"""Compare one fixed candidate list: existing heuristic versus optional local Qwen3."""
from dataclasses import asdict, dataclass
import json
import os
from pathlib import Path
import subprocess
import sys

from ..memory_optional_candidate_selection import selection
from ..memory_optional_context import router as r


EXPERIMENT = "og.memory-optional-local-ranking.experiment/v1"
RESULT = "og.memory-optional-local-ranking.result/v1"
MODELS = {
    "qwen3:4b": ("359d7dd4bcdab3d86b87d73ac27966f4dbb9f5efdfcc75d34a8764a09474fae7",
                 "31d9857b5705086d352d4d6db04e86c5d0f6a2b5d59a4dc7ce5cdb271ccf9141"),
    "qwen3:0.6b": ("7df6b6e09427a769808717c0a93cadc4ae99ed4eb8bf5ca557c90846becea435",
                   "6f76d4346c34ba89df6e137fb661b4bb4daf322c1151b6ef0dfda981070a851f"),
}
VERSION = "0.40.18"
MAX_CARDS = 16
MAX_INPUT = 4096
MAX_CONTENT = 2048
MAX_ROLES = 12
PRIVATE_WORKER = "research.memory_optional_local_ranking.backend"


@dataclass(frozen=True)
class Model:
    name: str
    sha256: str
    port: int
    timeout_seconds: int


def model_config(data):
    r._fields(data, "name sha256 port timeout_seconds")
    name = data["name"]
    if type(name) is not str or name not in MODELS or data["sha256"] != MODELS[name][0]:
        raise r.Refused("unapproved exact local model")
    return Model(name, data["sha256"], r._int(data["port"], 1024, 65535), r._int(data["timeout_seconds"], 5, 120))


def load_experiment(path: Path, pin: str, corpus_pin: str, enrollment_pin: str, links_pin: str):
    data = r._pinned(path, pin, 4096)
    r._fields(data, "schema corpus_sha256 enrollment_sha256 links_sha256 arm model")
    if ((data["schema"], data["corpus_sha256"], data["enrollment_sha256"], data["links_sha256"])
            != (EXPERIMENT, corpus_pin, enrollment_pin, links_pin) or data["arm"] not in ("recent", "linked")):
        raise r.Refused("experiment pins or arm differ")
    return data["arm"], None if data["model"] is None else model_config(data["model"])


def cards(need, views):
    # ScoringItem has no source reference, scope, links or transcript.
    return {"need": need, "candidates": [asdict(item) for item in views]}


def parse_ranks(content, ids):
    """One strict compact response. Do not salvage a plausible prefix."""
    if type(content) is not str or not 0 < len(content.encode("utf-8")) <= MAX_CONTENT:
        raise r.Refused("model content outside size bound")
    reply = json.loads(content, object_pairs_hook=r._pairs)
    r._fields(reply, "ranked_ids")
    ordered = tuple(r._match(x) for x in r._list(reply["ranked_ids"], len(ids)))
    if len(set(ordered)) != len(ordered) or not set(ordered) <= set(ids):
        raise r.Refused("nonmember or repeated candidate")
    return ordered


def model_rank(model, need, views):
    if model is None:
        return "LOCAL_UNAVAILABLE", "DISABLED", (), False
    if (os.environ.get("OG_OPTIONAL_RANKING_ISOLATED") != "1"
            or os.environ.get("OG_LOCAL_RANK_PORT") != str(model.port)
            or os.environ.get("OG_LOCAL_RANK_MODEL") != model.name):
        return "LOCAL_UNAVAILABLE", "ISOLATED_HOST_REQUIRED", (), False
    if not views:
        return "LOCAL_ABSTAINED", "NO_CANDIDATES", (), False
    payload = cards(need, views)
    if len(views) > MAX_CARDS or len(r.raw_json(payload)) > MAX_INPUT:
        return "LOCAL_UNAVAILABLE", "CARD_BUDGET", (), False
    wire = r.raw_json({"model": asdict(model), "cards": payload})
    try:
        worker = subprocess.run([sys.executable, "-B", "-m", PRIVATE_WORKER], input=wire, capture_output=True,
                                timeout=model.timeout_seconds, check=False)
    except (OSError, subprocess.TimeoutExpired):
        return "LOCAL_UNAVAILABLE", "BACKEND_TIMEOUT_OR_UNREACHABLE", (), False
    if worker.returncode or worker.stderr or not 0 < len(worker.stdout) <= 8192:
        return "LOCAL_UNAVAILABLE", "BACKEND_REPLY_UNAVAILABLE", (), False
    verified = False
    try:
        report = json.loads(worker.stdout.decode("utf-8"), object_pairs_hook=r._pairs)
        r._fields(report, "status model_verified content")
        result = report["status"]
        verified = report["model_verified"] is True
        if result == "MODEL_UNVERIFIED":
            return "LOCAL_UNAVAILABLE", "MODEL_UNVERIFIED", (), False
        if result == "BACKEND_UNREACHABLE":
            return "LOCAL_UNAVAILABLE", "BACKEND_UNREACHABLE", (), verified
        if result != "REPLY" or not verified:
            return "LOCAL_REFUSED", "INVALID_NATIVE_REPLY", (), verified
        ordered = parse_ranks(report["content"], tuple(item.id for item in views))
    except (ValueError, KeyError, TypeError, RecursionError):
        return "LOCAL_REFUSED", "INVALID_RANKS", (), verified
    if not ordered:
        return "LOCAL_ABSTAINED", "NO_RELEVANT_RETURNED", (), True
    return "LOCAL_RANKED", None, ordered, True


def evaluate(corpus, consumers, seeds, arcs, arm, model, ranker=model_rank):
    if len(consumers) > MAX_ROLES:
        raise r.Refused("too many roles for one bounded local experiment")
    out, admitted = [], {}
    for consumer in consumers:
        seen = r.eligible(corpus, consumer)
        recent, linked, _ = selection.candidate_pools(seen, consumer, seeds[consumer.consumer], arcs)
        pool = recent if arm == "recent" else linked
        candidates = tuple(r.ScoringItem(item.id, item.topic, item.summary) for item in pool)
        by_id = {item.id: item for item in pool}
        # Exact old scoring function and tie break, with independent equal caps.
        scores = r.baseline_score(consumer.need, candidates)
        heuristic = tuple(item.id for item in sorted((item for item in pool if scores.get(item.id, 0) > 0),
                                                       key=lambda item: (-scores[item.id], -item.available_from, item.id)))
        status, reason, local, verified = ranker(model, consumer.need, candidates)
        if len(set(local)) != len(local) or not set(local) <= set(by_id):
            raise r.Refused("ranker attempted to request an unadmitted id")
        out.append({"consumer": consumer.consumer, "scope": asdict(consumer.scope), "arm": arm,
                    "candidate_ids": list(by_id), "model_verified": verified,
                    "heuristic": {"status": "HEURISTIC", "ranked_ids": list(heuristic),
                                  **r._pack(tuple(by_id[i] for i in heuristic), consumer)},
                    "local": {"status": status, "reason": reason, "ranked_ids": list(local),
                              **r._pack(tuple(by_id[i] for i in local), consumer)}})
        admitted[consumer.consumer] = frozenset(item.id for item in seen)
    return out, admitted


def annotate(outcomes, admitted, path, pin, corpus_pin, enrollment_pin):
    gold = r.load_gold(admitted, path, pin, corpus_pin, enrollment_pin)
    for row in outcomes:
        truth = gold[row["consumer"]]
        row["metrics"] = {key: (r.comparison_metrics((x["id"] for x in row[key]["items"]), truth)
                                if key == "heuristic" or row[key]["status"] in ("LOCAL_RANKED", "LOCAL_ABSTAINED")
                                else None)
                          for key in ("heuristic", "local")}
    return outcomes


def output(status, outcomes=(), model=None):
    return {**r.result(status, outcomes), "schema": RESULT,
            "model": None if model is None else {"name": model.name, "sha256": model.sha256,
                                                 "expected_runtime_version": VERSION}}
