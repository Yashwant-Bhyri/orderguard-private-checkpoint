"""Measure the frozen recent-window vs linked-history candidate tradeoff."""
import argparse
import asyncio
from collections import Counter
import json
from pathlib import Path
import tempfile

from ..memory_optional_context import router
from ..memory_optional_context_journey import runner as prior
from . import fixture

wire, sha, need = prior.wire, prior.sha, prior.need
CLI = "research.memory_optional_candidate_selection.cli"
ARMS = ("recent", "linked")
METHODS = ("broadcast", "pull", "topical")
PINS = {
    "corpus": "2f03c7e891123a8359ebbcf2f57f290138c9a4fc325afaf750f70cd53a619b69",
    "enrollment": "52bb57e4334015577ed4ecbaf8c29c9101c8b95405a15556ee6ea88b27783477",
    "links": "d8f8a1cfe3ab53ea80ca377d7f80030c4ca4291f0e4f364a6cc19f567bb44884",
    "gold": "87ebf5231c7845232b93d47e66dd082f8fbc0e6e972069aaa5c6c69167ccd347",
}


def prepare(work):
    data = fixture.corpus()
    enrollment = fixture.enrollment(sha(wire(data)))
    corpus_pin, enrollment_pin = sha(wire(data)), sha(wire(enrollment))
    values = {"corpus": data, "enrollment": enrollment, "links": fixture.make_links(corpus_pin, enrollment_pin),
              "gold": fixture.gold(corpus_pin, enrollment_pin)}
    flags = {}
    for name, value in values.items():
        raw = wire(value)
        need(sha(raw) == PINS[name], f"pre-registered exact {name} changed")
        path = work / f"{name}.json"
        path.write_bytes(raw)
        flags[name] = [f"--{name}", str(path), f"--{name}-sha256", PINS[name]]
    return data, enrollment, flags


def guard(result, schema, status):
    need(result["schema"] == schema and result["status"] == status
         and result["suggestions_only"] is True and result["authorizes_action"] is False
         and result["sends"] == 0 and result["touches_mandatory_lane"] is False,
         "candidate experiment claimed authority, sends, or a required-lane touch")


def metrics(chosen, truth):
    return {"true_positives": len(chosen & truth), "missed_relevant": len(truth - chosen),
            "irrelevant": len(chosen - truth), "relevant": len(truth)}


def independently_pack(pool, cfg):
    views = tuple(router.ScoringItem(item["id"], item["topic"], item["summary"]) for item in pool)
    scores = router.baseline_score(cfg["need"], views)
    ranked = sorted((item for item in pool if scores[item["id"]] > 0),
                    key=lambda item: (-scores[item["id"]], -item["available_from"], item["id"]))
    query = set.union(*(prior.tokens(x) for x in cfg["pull_terms"]))
    pulls = [item for item in pool if query <= prior.tokens(item["topic"] + " " + item["summary"])]
    orders = {"broadcast": pool, "pull": pulls, "topical": ranked}
    rank = {item["id"]: i for i, item in enumerate(ranked, 1)}
    return {method: (len(ordered), prior.greedy(ordered, cfg)) for method, ordered in orders.items()}, scores, rank


def measure(data, enrollment, payload, recent_control):
    definitions = {cfg["consumer"]: cfg for cfg in enrollment["consumers"]}
    need([row["consumer"] for row in payload["consumers"]] == list(definitions)
         and [row["consumer"] for row in recent_control["consumers"]] == list(definitions), "enrolled readers changed")
    baseline = {row["consumer"]: row["routes"] for row in recent_control["consumers"]}
    workers, totals = {}, {arm: Counter() for arm in ARMS}
    for row in payload["consumers"]:
        name = row["consumer"]
        west = name == "west-audit"
        cfg = definitions[name]
        admitted = prior.eligible(data, cfg)
        expect_recent, expect_older = (fixture.RECENT_WEST if west else fixture.RECENT_EAST), fixture.OLDER[name]
        expected = {"recent": expect_recent,
                    "linked": expect_recent[:len(expect_recent) - len(expect_older)] + expect_older}
        need([item["id"] for item in admitted[:fixture.CAP]] == expect_recent and row["scope"] == cfg["scope"]
             and row["candidate_limit"] == fixture.CAP and row["eligible_count"] == len(admitted)
             and row["arms"]["recent"]["routes"] == baseline[name] and set(row["arms"]) == set(ARMS),
             "cut, scope, admission or original recent-only behavior changed")
        visible = {item["id"]: item for item in admitted}
        labels = set(fixture.RELEVANT[name])
        need(labels <= set(visible), "preregistered labels were not admitted by scope, channel and cut")
        findings = {}
        for if_arm in ARMS:
            arm = row["arms"][if_arm]
            ids = arm["candidate_ids"]
            old = expect_older if if_arm == "linked" else []
            need(ids == expected[if_arm] and arm["historical_ids"] == old
                 and arm["candidate_count"] == len(ids) <= fixture.CAP
                 and all(i in visible for i in ids), f"{name}/{if_arm} failed exact preregistered bounded pool")
            refs, scores, ranks = independently_pack([visible[item] for item in ids], cfg)
            coverage = metrics(set(ids), labels)
            need(arm["candidate_metrics"] == coverage, "candidate coverage does not match independent labels")
            for method in METHODS:
                selected = arm["routes"][method]
                n, packed = refs[method]
                wire_size = len(wire(packed))
                need(selected["items"] == packed and selected["matched_count"] == n
                     and selected["bytes"] == wire_size <= fixture.BYTE_CAP and len(packed) <= fixture.ITEM_CAP
                     and arm["metrics"][method] == metrics({item["id"] for item in packed}, labels),
                     f"{name}/{if_arm}/{method} did not retain the same scorer/cap or exact optional refs")
            suggestions = arm["routes"]["topical"]["items"]
            returned = {item["id"] for item in suggestions}
            delivery = metrics(returned, labels)
            diagnoses = {}
            for target in sorted(labels):
                state = ("FEED_REF" if target in returned else "OUTSIDE_CANDIDATE_POOL" if target not in scores
                         else "ZERO_TOPICAL_SCORE" if scores[target] == 0 else "RANKED_BUT_NOT_PACKED")
                diagnoses[target] = {"state": state, "score": scores.get(target), "rank": ranks.get(target)}
            findings[if_arm] = {"candidate_ids": ids, "historical_candidates": old,
                "useful_candidates": coverage["true_positives"], "topical_refs": [r["id"] for r in suggestions],
                "useful_topical_refs": delivery["true_positives"], "irrelevant_topical_refs": delivery["irrelevant"],
                "topical_reference_array_bytes": arm["routes"]["topical"]["bytes"],
                "hypothetical_next_checks_exposed": [fixture.CHECKS[x["id"]] for x in suggestions if x["id"] in labels],
                "exact_relevant_item_outcomes": diagnoses}
            totals[if_arm].update({"useful_candidates": coverage["true_positives"],
                                   "useful_topical_refs": delivery["true_positives"],
                                   "irrelevant_topical_refs": delivery["irrelevant"],
                                   "topical_reference_array_bytes": arm["routes"]["topical"]["bytes"],
                                   "candidate_misses": coverage["missed_relevant"],
                                   "in_pool_topical_misses": coverage["true_positives"] - delivery["true_positives"]})
        displaced = set(expect_recent) - set(expected["linked"])
        workers[name] = {"arms": findings, "useful_recent_items_displaced": sorted(displaced & labels),
                         "recent_items_displaced": sorted(displaced)}
    return workers, {arm: dict(total) for arm, total in totals.items()}


async def run(work):
    (work / "home").mkdir()
    data, enrollment, flags = prepare(work)
    inputs = flags["corpus"] + flags["enrollment"]
    tested = await prior.required.cli(work, ["-m", CLI, "evaluate", *inputs, *flags["links"], *flags["gold"]], write=False)
    ordinary = await prior.required.cli(work, ["-m", prior.OPTIONAL, "route", *inputs], write=False)
    guard(tested, "og.memory-optional-candidate-selection.result/v1", "SHADOW_EVALUATED")
    guard(ordinary, "og.memory-optional-context.result/v1", "SHADOW_ROUTED")
    by_worker, totals = measure(data, enrollment, tested, ordinary)
    return {"schema": "og.memory-optional-candidate-selection.journey/v1",
            "synthetic_only": True, "sends": 0, "authorizes_action": False, "touches_mandatory_lane": False,
            "exact_preregistration_pins_match": True, "original_recent_only_output_unchanged": True,
            "candidate_cap": fixture.CAP, "topical_reference_byte_cap": fixture.BYTE_CAP,
            "topical_reference_item_cap": fixture.ITEM_CAP, "positive_labels": sum(map(len, fixture.RELEVANT.values())),
            "totals": totals, "workers": by_worker}


def main():
    argparse.ArgumentParser(description=__doc__, allow_abbrev=False).parse_args()
    with tempfile.TemporaryDirectory(prefix="og-linked-optional-selection-") as folder:
        result = asyncio.run(run(Path(folder).resolve()))
    print(json.dumps(result, sort_keys=True, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
