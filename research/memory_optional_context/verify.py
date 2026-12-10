"""One frozen fixture: same candidate/byte budget, explicit prefilter and misses."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile

from . import router as r


def require(condition, explanation):
    if not condition:
        raise RuntimeError(explanation)


def scenario(work):
    scope = {"tenant": "fictional", "book": "records", "generation": "g2"}
    foreign = {**scope, "generation": "g1"}

    def item(ident, tick, topic, summary, *, channel="research", visible=scope, expiry=None):
        return {"id": ident, "scope": visible, "channel": channel, "topic": topic, "summary": summary,
                "source_ref": f"fixture:refs/{ident}", "available_from": tick, "expires_at": expiry}

    corpus = [
        item("noise", 9, "Gardening rotation", "Water the potted seedlings on Thursday."),
        item("answer", 8, "Source span checkpoint", "A reviewed attribution excerpt remained exact."),
        item("old-relevant", 2, "Earlier recovery", "Keep the independent citation with the backup."),
        item("welcome", 9, "Newcomer orientation", "Read the staged bootstrap diagram.", channel="artifact"),
        item("foreign", 9, "Restore evidence", "FOREIGN BODY", visible=foreign),
        item("obligation", 9, "Restore evidence", "REQUIRED BODY", channel=r.RESERVED),
        item("late", 11, "Restore evidence", "FUTURE BODY"),
        item("expired", 8, "Restore evidence", "EXPIRED BODY", expiry=10),
    ]

    def write(name, obj):
        path = work / name
        wire = r.raw_json(obj)
        path.write_bytes(wire)
        return path, r.sha(wire)

    corpus_path, corpus_pin = write("corpus.json", {"schema": r.CORPUS, "items": corpus})
    budget = len(r.raw_json([{"id": "answer", "source_ref": "fixture:refs/answer"}]))
    cfg = {"scope": scope, "as_of_tick": 10, "candidate_limit": 2, "feed_limit": 1, "feed_byte_budget": budget}
    enrollment = [
        {**cfg, "consumer": "evidence-reader", "channels": ["research"],
         "need": "Restore evidence after restart", "pull_terms": ["restore", "evidence"]},
        {**cfg, "consumer": "new-joiner", "channels": ["artifact"],
         "need": "What does a new joiner need?", "pull_terms": []},
    ]
    enroll_path, enroll_pin = write("enrollment.json", {"schema": r.ENROLLMENT, "corpus_sha256": corpus_pin,
                                                        "consumers": enrollment})
    labels = {"schema": r.GOLD, "corpus_sha256": corpus_pin, "enrollment_sha256": enroll_pin,
              "consumers": [{"consumer": "evidence-reader", "relevant_ids": ["old-relevant", "answer"]},
                            {"consumer": "new-joiner", "relevant_ids": ["welcome"]}]}
    gold_path, gold_pin = write("gold.json", labels)

    def cli(action, *extra, expect="SHADOW_ROUTED", code=0, supplied_corpus_pin=corpus_pin):
        out = subprocess.run([sys.executable, "-B", "-m", "research.memory_optional_context.cli", action,
                              "--corpus", str(corpus_path), "--corpus-sha256", supplied_corpus_pin,
                              "--enrollment", str(enroll_path), "--enrollment-sha256", enroll_pin,
                              *map(str, extra)], capture_output=True, timeout=5, check=False)
        require(out.returncode == code and not out.stderr, f"wrong CLI status {out.returncode}")
        result = json.loads(out.stdout)
        require(result["status"] == expect and result["suggestions_only"] is True
                and result["authorizes_action"] is result["touches_mandatory_lane"] is False
                and result["sends"] == 0, "shadow result overstated authority or delivery")
        require(all(marker not in out.stdout for marker in
                    (b"FOREIGN BODY", b"REQUIRED BODY", b"FUTURE BODY", b"EXPIRED BODY", b"fixture:refs/foreign",
                     b"fixture:refs/obligation", b"fixture:refs/late", b"fixture:refs/expired")),
                "ungranted or stale content leaked")
        return result

    pure = cli("route")
    evaluated = cli("evaluate", "--gold", gold_path, "--gold-sha256", gold_pin, expect="SHADOW_EVALUATED")
    a, b = evaluated["consumers"]

    def ids(one, method):
        feed = one["routes"][method]
        require(feed["bytes"] == len(r.raw_json(feed["items"])) <= budget and len(feed["items"]) <= 1,
                "comparator exceeded common exact budget")
        return [v["id"] for v in feed["items"]]

    require((a["eligible_count"], a["candidate_count"], a["candidate_truncated"]) == (3, 2, 1),
            "candidate cap was not applied after prefilter")
    require([ids(a, k) for k in r.METHODS] == [[], ["noise"], ["answer"]], "comparison results diverged")
    require(a["metrics"]["topical"] == {"true_positives": 1, "missed_relevant": 1, "irrelevant": 0, "relevant": 2}
            and a["eligible_reference_bytes"] > budget, "old relevant miss or broadcast pressure disappeared")
    require([ids(b, k) for k in r.METHODS] == [[], [], []],
            "complete artifact not withheld when it exceeds the same byte budget")
    require([{k: v for k, v in row.items() if k != "metrics"} for row in evaluated["consumers"]]
            == pure["consumers"], "gold labels altered routing")

    candidate_views = []

    def spy(need, views):
        require(all(type(v) is r.ScoringItem and not hasattr(v, "source_ref") and not hasattr(v, "scope")
                    for v in views), "scorer exceeded narrow view contract")
        candidate_views.append([i.id for i in views])
        return r.baseline_score(need, views)

    parsed = r.load_corpus(corpus_path, corpus_pin)
    host = r.load_enrollment(enroll_path, enroll_pin, corpus_pin)
    observed, _ = r.route(parsed, host, scorer=spy)
    require(observed == pure["consumers"] and candidate_views == [["noise", "answer"], ["welcome"]],
            "scorer invoked outside host/time/channel-filtered candidates")
    try:
        r.route(parsed, host, scorer=lambda *_: {"foreign": 99})
    except r.Refused:
        pass
    else:
        raise RuntimeError("scorer invented an out-of-scope result")

    bad = {**labels, "consumers": [{**labels["consumers"][0], "relevant_ids": ["foreign"]}, labels["consumers"][1]]}
    bad_path, bad_pin = write("bad-gold.json", bad)
    require(not cli("evaluate", "--gold", bad_path, "--gold-sha256", bad_pin, expect="REFUSED",
                    code=2)["consumers"], "ungranted gold label was surfaced")
    require(not cli("route", expect="REFUSED", code=2, supplied_corpus_pin="a" * 64)["consumers"],
            "changed corpus pin output partial suggestions")
    return {"schema": "og.memory-optional-context.local-observation/v1", "scope_before_scoring": True,
            "same_budget_comparison": {k: a["metrics"][k] for k in r.METHODS},
            "archival_relevance_missed_by_common_candidate_cap": 1,
            "gold_altered_routes": False, "unapproved_scoring_result_refused": True,
            "oversized_complete_reference_withheld": True, "foreign_future_expired_required_hidden": True,
            "messages_sent": 0, "mandatory_lane_touched": False}


if __name__ == "__main__":
    with tempfile.TemporaryDirectory(prefix="og-optional-context-") as work:
        print(json.dumps(scenario(Path(work).resolve()), sort_keys=True, indent=2))
