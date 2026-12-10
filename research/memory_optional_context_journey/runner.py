"""Exercise one frozen, no-send optional-context comparison beside a real required inbox."""
import argparse
import asyncio
from collections import Counter
import json
from pathlib import Path
import re
import tempfile
import unicodedata

from ..memory_optional_context import router
from ..memory_required_context_journey import runner as required
from . import fixture

op, race = required.operator, required.race
wire, sha, need = race.CANONICAL, race.SHA, race.need
METHODS = ("broadcast", "pull", "topical")
OPTIONAL = "research.memory_optional_context.cli"
WORD = re.compile(r"[^\W_]+")
FROZEN = (
    "f5bab3fca68064f332909252d8b713fc1774867d248115f0935ed06920d089ab",
    "c1eb9dd21d512fbd2a215ed198e6c6047915a54ed555c920d81dbf0667f3112e",
    "281c408b121bf51d585200f48b0b100efad03bfab04e4ad63fc8416f4447eb8e",
)


def packet(item):
    return {"id": item["id"], "source_ref": item["source_ref"]}


def fixture_paths(folder, shuffled):
    folder.mkdir()
    corpus = fixture.workload(shuffled)
    corpus_bytes = wire(corpus)
    corp_pin = sha(corpus_bytes)
    enrollment = fixture.enrollment(corp_pin)
    enrollment_bytes = wire(enrollment)
    enrollment_pin = sha(enrollment_bytes)
    labels = wire(fixture.gold(corp_pin, enrollment_pin))
    label_pin = sha(labels)
    if shuffled:
        need((corp_pin, enrollment_pin, label_pin) == FROZEN, "fixture or independent labels changed after freeze")
    options = []
    for name, raw, pin in (("corpus", corpus_bytes, corp_pin), ("enrollment", enrollment_bytes, enrollment_pin),
                           ("gold", labels, label_pin)):
        path = folder / f"{name}.json"
        path.write_bytes(raw)
        options += [f"--{name}", str(path), f"--{name}-sha256", pin]
    return corpus, enrollment, options


def eligible(corpus, cfg):
    return sorted((item for item in corpus["items"]
                   if item["scope"] == cfg["scope"] and item["channel"] in cfg["channels"]
                   and item["channel"] != "required-notice"
                   and item["available_from"] <= cfg["as_of_tick"]
                   and (item["expires_at"] is None or cfg["as_of_tick"] < item["expires_at"])),
                  key=lambda item: (-item["available_from"], item["id"]))


def tokens(text):
    return set(WORD.findall(unicodedata.normalize("NFKC", text).casefold()))


def greedy(items, cfg):
    refs = []
    for item in items:
        new = [*refs, packet(item)]
        if len(new) > cfg["feed_limit"]:
            break
        if len(wire(new)) <= cfg["feed_byte_budget"]:
            refs = new
    return refs


def interpret(corpus, enrollment, result):
    definitions = {cfg["consumer"]: cfg for cfg in enrollment["consumers"]}
    independent = {}
    totals = {k: Counter() for k in METHODS}
    reports = result["consumers"]
    need([r["consumer"] for r in reports] == list(definitions), "router changed enrolled recipients")
    for row in reports:
        name = row["consumer"]
        cfg = definitions[name]
        admitted = eligible(corpus, cfg)
        bounded = admitted[:cfg["candidate_limit"]]
        refs = {item["id"]: packet(item) for item in bounded}
        target_labels = set(fixture.RELEVANT[name])
        need(target_labels <= {i["id"] for i in admitted}, "independent labels were outside authorized evidence scope")
        literal = set.union(*(tokens(x) for x in cfg["pull_terms"]))
        pulls = [item for item in bounded if literal <= tokens(item["topic"] + " " + item["summary"])]
        need(row["scope"] == cfg["scope"] and row["eligible_count"] == len(admitted)
             and row["candidate_count"] == len(bounded) and row["candidate_truncated"] == len(admitted) - len(bounded)
             and row["eligible_reference_bytes"] == len(wire([packet(item) for item in admitted]))
             and set(row["routes"]) == set(METHODS), f"wrong independent admission stats for {name}")
        data = {}
        for method in METHODS:
            route = row["routes"][method]
            items = route["items"]
            ordered = [value["id"] for value in items]
            exposed = set(ordered)
            picked = exposed & target_labels
            missed = target_labels - exposed
            irrelevant = exposed - target_labels
            counted = len(wire(items))
            need(len(items) == len(exposed) <= cfg["feed_limit"] and counted == route["bytes"] <= cfg["feed_byte_budget"]
                 and all(refs.get(value["id"]) == value for value in items)
                 and type(route["matched_count"]) is int and len(items) <= route["matched_count"] <= len(bounded),
                 f"{name}/{method} violated scope, cut, exact ref, duplicate or byte budget")
            if method != "topical":
                expected = bounded if method == "broadcast" else pulls
                need(items == greedy(expected, cfg) and route["matched_count"] == len(expected),
                     f"{method} failed the independently specified fair selection policy")
            metrics = {"true_positives": len(picked), "missed_relevant": len(missed),
                       "irrelevant": len(irrelevant), "relevant": len(target_labels)}
            need(row["metrics"][method] == metrics, f"{name}/{method} scoring disagrees with independent labels")
            data[method] = {"ids": ordered, "relevant_ids": sorted(picked), "missed_relevant_ids": sorted(missed),
                            "hypothetical_next_checks_exposed": [fixture.NEXT_IF_RETRIEVED[x] for x in ordered if x in picked],
                            "ref_bytes": counted, "matched_before_packing": route["matched_count"], **metrics}
            totals[method].update(metrics | {"refs": len(items), "ref_bytes": counted,
                                            "matched_before_packing": route["matched_count"]})
        independent[name] = {"eligible_in_scope": len(admitted), "bounded_candidates": len(bounded),
                             "unbounded_scope_ref_bytes": row["eligible_reference_bytes"],
                             "routes": data}
    return independent, {key: dict(value) for key, value in totals.items()}


def diagnose(corpus, enrollment, by_worker):
    """Isolate candidate-window, scorer, and packing outcomes after the frozen test."""
    cases = {"recovery": ("cold-open-epoch", fixture.GAP_TARGET),
             "joiner": (fixture.WINDOW_TARGET,), "formatting": ("closed-font-survey",)}
    findings = {}
    for cfg in enrollment["consumers"]:
        name = cfg["consumer"]
        if name not in cases:
            continue
        pool = eligible(corpus, cfg)[:cfg["candidate_limit"]]
        scoring_view = tuple(router.ScoringItem(r["id"], r["topic"], r["summary"]) for r in pool)
        scores = router.baseline_score(cfg["need"], scoring_view)
        ranked = sorted((i for i in pool if scores[i["id"]] > 0),
                        key=lambda i: (-scores[i["id"]], -i["available_from"], i["id"]))
        returned = by_worker[name]["routes"]["topical"]["ids"]
        need([i["id"] for i in greedy(ranked, cfg)] == returned,
             "score diagnostics did not match the frozen actual output")
        rank = {i["id"]: n for n, i in enumerate(ranked, 1)}
        for target in cases[name]:
            if target not in scores:
                stage = "OUTSIDE_COMMON_CANDIDATE_WINDOW"
            elif scores[target] == 0:
                stage = "ZERO_TOPICAL_SCORE"
            else:
                stage = "IN_FEED" if target in returned else "RANKED_BUT_NOT_PACKED"
            findings[target] = {"consumer": name, "stage": stage, "rank": rank.get(target), "score": scores.get(target)}
    return findings


def no_delivery(reply, status):
    need(reply["schema"] == "og.memory-optional-context.result/v1" and reply["status"] == status
         and reply["suggestions_only"] is True and reply["authorizes_action"] is False
         and reply["sends"] == 0 and reply["touches_mandatory_lane"] is False,
         "shadow router claimed action, sharing, or delivery")


async def mandatory_fixture(work):
    layout, ids, bounds, setup, paths = op.fixture(work)
    layout_args = ["--layout", str(layout)]
    pin = (await op.ok(work, "prepare", layout_args + setup, "PREPARED", write=True))["layout_sha256"]
    selected = layout_args + ["--layout-sha256", pin, "--shard", ids[race.MAIN]]
    db, pointer = paths[race.MAIN]
    old, corrected, _ = bounds[race.MAIN]
    prior_pub = await required.published(work, selected, old)
    before = op.remember(db, race.MAIN)
    host = work / "required-state"
    host.mkdir(mode=0o700)
    sub = required.subscription(host, "dependent", "dependent", ids[race.MAIN], pin, before)
    observe = ["-m", required.CONTEXT, "observe", *sub, *layout_args,
               "--effective-tick", str(fixture.TICK)]
    r = await required.cli(work, observe)
    need(r["status"] == "REQUIRED_UNCHANGED", "unknown trial prior")
    with race.writer(db, race.MAIN) as writer:
        race.revise(writer)
        need(race.frontier(writer, race.MAIN) == corrected, "wrong required-case correction")
    await required.published(work, selected, corrected, prior_pub)
    queued = await required.cli(work, observe)
    event = queued["event"]
    need(queued["status"] == "INVALIDATION_QUEUED" and queued["authorizes_action"] is False
         and event["reason"] == "SUPERSEDED_REQUIRED_DEPENDENCY" and event["delivery_state"] == "PENDING"
         and event["invalidated_frontier"] == corrected, "real required invalidation did not queue")
    protected = [Path(sub[-1]), db, pointer]
    return sub, event, {p: sha(p.read_bytes()) for p in protected}


async def run(work):
    (work / "home").mkdir()
    sub, mandatory_event, protected_before = await mandatory_fixture(work)
    corpus, enrollment, opts = fixture_paths(work / "fixture-shuffled", True)
    alternate, _, other = fixture_paths(work / "fixture-original-order", False)
    need(corpus["items"] != alternate["items"]
         and sorted(corpus["items"], key=lambda r: r["id"]) == sorted(alternate["items"], key=lambda r: r["id"]),
         "permutation control did not keep the exact corpus")
    routed = await required.cli(work, ["-m", OPTIONAL, "route", *opts[:-4]], write=False)
    evaluated = await required.cli(work, ["-m", OPTIONAL, "evaluate", *opts], write=False)
    reordered = await required.cli(work, ["-m", OPTIONAL, "route", *other[:-4]], write=False)
    no_delivery(routed, "SHADOW_ROUTED")
    no_delivery(evaluated, "SHADOW_EVALUATED")
    no_delivery(reordered, "SHADOW_ROUTED")
    need(routed["consumers"] == reordered["consumers"]
         and routed["consumers"] == [{k: v for k, v in r.items() if k != "metrics"} for r in evaluated["consumers"]],
         "input ordering or evaluator labels changed actual routing")

    by_worker, totals = interpret(corpus, enrollment, evaluated)
    after = await required.cli(work, ["-m", required.CONTEXT, "inbox", *sub], write=False)
    need(after["status"] == "INBOX" and after["events"] == [mandatory_event]
         and all(sha(path.read_bytes()) == expected for path, expected in protected_before.items()),
         "the optional experiment changed, acknowledged, duplicated or replaced the required inbox/source")
    return {"schema": "og.memory-optional-context-journey/v1", "synthetic_only": True,
            "authorizes_action": False, "sends": 0, "did_not_touch_required_lane": True,
            "corpus_records": len(corpus["items"]), "same_case": {"candidate_cap": fixture.CANDIDATES,
                "reference_item_cap": fixture.FEED_ITEMS, "canonical_reference_array_byte_cap": fixture.FEED_BYTES,
                "scope_channel_and_effective_cut": True},
            "exact_shuffling_invariant": True, "label_free_route_equal_to_evaluated_route": True,
            "required_control": {"target": "dependent", "pending_exact_notice": True,
                                 "before_after_inbox_and_source_bytes_identical": True, "optional_routes_excluded_cue": True},
            "hypothetical_broadcast_unbounded_eligible_refs": sum(row["eligible_in_scope"] for row in by_worker.values()),
            "hypothetical_broadcast_unbounded_reference_bytes": sum(
                row["unbounded_scope_ref_bytes"] for row in by_worker.values()),
            "totals": totals, "workers": by_worker,
             "fixed_scorer_diagnostics_after_routing": diagnose(corpus, enrollment, by_worker),
            "useful_cases": {name: target in by_worker[name]["routes"]["topical"]["relevant_ids"]
                             for name, target in fixture.ACTIVE_TARGETS.items()},
            "formatting_topical_extra_refs": by_worker["formatting"]["routes"]["topical"]["irrelevant"]}


def main():
    argparse.ArgumentParser(description=__doc__, allow_abbrev=False).parse_args()
    with tempfile.TemporaryDirectory(prefix="og-optional-context-comparison-") as folder:
        result = asyncio.run(run(Path(folder).resolve()))
    print(json.dumps(result, indent=2, sort_keys=True, ensure_ascii=False))


if __name__ == "__main__":
    main()
