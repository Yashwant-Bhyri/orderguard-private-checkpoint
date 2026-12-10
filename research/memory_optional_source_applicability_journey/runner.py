"""Verify an independently frozen source applicability comparison, not source truth."""
import argparse
import asyncio
from collections import Counter
import copy
import json
from pathlib import Path
import re
import tempfile

from ..memory_optional_context import router
from ..memory_optional_context_journey import runner as prior
from ..memory_optional_local_ranking import ranking
from . import fixture

MODULE = "research.memory_optional_source_applicability.cli"
OLD = "research.memory_optional_contrastive_no_fit.cli"
RESULT = "og.memory-optional-source-applicability.result/v1"
ARMS = ("baseline", "treatment")
CLASSIFICATIONS = ("VERIFIED_MATCH", "VERIFIED_MISMATCH", "UNKNOWN")
RANKED, ABSTAINED = "LOCAL_RANKED", "LOCAL_ABSTAINED"
UNAVAILABLE, REFUSED = "LOCAL_UNAVAILABLE", "LOCAL_REFUSED"
FORMAT = {RANKED: "valid_ranked", ABSTAINED: "valid_empty",
          UNAVAILABLE: "operational_unavailable", REFUSED: "protocol_refused"}
VALID = {RANKED, ABSTAINED}
REASON = re.compile(r"[A-Z][A-Z0-9_]{1,64}")
wire, sha, need = prior.wire, prior.sha, prior.need
PINS = {
    "corpus": "e64ccfecfaeb1265f26b4e9d5b43201a0893b5c8d5d3806441b8225488aaa153",
    "enrollment": "610e9b72a8a902c00d6bfb1b1f3054a3d917631fcb6ce263da923f01baa39d72",
    "links": "015914c5c598e735954be2c59be14707e54222ad3c9943fa415d00dc4fd1e6dc",
    "applicability": "525dfc78f236e4e4579517bd765356be367e09706d8247376bd1b12a71f5b2f9",
    "gold": "090538519666056738feb168434839f990f7da425dc501d2c0df195984781464",
}


def frozen():
    c, e = PINS["corpus"], PINS["enrollment"]
    data = {"corpus": fixture.corpus(), "enrollment": fixture.enrollment(c), "links": fixture.links(c, e),
            "applicability": fixture.applicability(c, e), "gold": fixture.gold(c, e)}
    need(all(sha(wire(obj)) == PINS[k] for k, obj in data.items()), "frozen input/label bytes changed")
    defs = {c["consumer"]: c for c in data["enrollment"]["consumers"]}
    pos, neg = (defs[k] for k in fixture.PAIR)
    need(pos["need"].count("MAPLE") == 1 and pos["need"].replace("MAPLE", "ALUMINUM") == neg["need"]
         and {k: v for k, v in pos.items() if k not in ("need", "consumer")}
         == {k: v for k, v in neg.items() if k not in ("need", "consumer")},
         "material twins are not matched on wording or route constraints")
    analogy = next(i for i in data["corpus"]["items"] if i["id"] == "seam-ownership-precedent")
    overlap = ((prior.tokens(analogy["topic"] + " " + analogy["summary"])
                & prior.tokens(defs["recovery-splice"]["need"])) - router.STOP)
    need(not overlap, "low-overlap retention control acquired shared content words")
    return data


def write_input(folder, name, obj):
    path, raw = folder / f"{name}.json", wire(obj)
    with path.open("xb") as fd:
        fd.write(raw)
    return [f"--{name}", str(path), f"--{name}-sha256", sha(raw)]


def prepare(folder, port=None):
    folder = folder.resolve()
    folder.mkdir(mode=0o700)
    doc = frozen()
    model = None
    if port is not None:
        need(1024 <= port <= 65535, "expected a pinned disposable loopback port")
        model = {"name": "qwen3:4b", "sha256": ranking.MODELS["qwen3:4b"][0],
                 "port": port, "timeout_seconds": 90}
    doc["experiment"] = {"schema": ranking.EXPERIMENT, "corpus_sha256": PINS["corpus"],
                         "enrollment_sha256": PINS["enrollment"], "links_sha256": PINS["links"],
                         "arm": "recent", "model": model}
    options = [a for k, v in doc.items() for a in write_input(folder, k, v)]
    return {"cli_module": MODULE, "evaluate_args": ["evaluate", *options],
            "pins": dict(PINS) | {"experiment": sha(wire(doc["experiment"]))},
            "inference_was_not_started": True, "prespecified_primary_call_order": "baseline-first"}


def authority(receipt, expected):
    need(receipt["schema"] == RESULT and receipt["status"] == expected and receipt["suggestions_only"] is True
         and receipt["sends"] == 0 and receipt["authorizes_action"] is False
         and receipt["touches_mandatory_lane"] is False, "not an inert suggestion-only receipt")


def counts(pool, labels):
    ids = set(pool)
    return {"true_positives": len(ids & labels), "missed_relevant": len(labels - ids),
            "irrelevant": len(ids - labels), "relevant": len(labels)}


def score(reply):
    authority(reply, "SHADOW_EVALUATED")
    need(reply["call_order"] in {"baseline-first", "treatment-first"}, "unknown call order")
    if reply["model"] is not None:
        need(reply["model"] == {"name": "qwen3:4b", "sha256": ranking.MODELS["qwen3:4b"][0],
                                "expected_runtime_version": ranking.VERSION}, "wrong model declaration")
    frozen_inputs = frozen()
    cfgs = {c["consumer"]: c for c in frozen_inputs["enrollment"]["consumers"]}
    need([r["consumer"] for r in reply["consumers"]] == list(cfgs), "changed consumer roster")
    total_candidates = {arm: Counter() for arm in ARMS}
    total_semantics = {arm: Counter() for arm in ARMS}
    coverage = {arm: Counter({tag: 0 for tag in FORMAT.values()}) for arm in ARMS}
    classification_totals = Counter({k: 0 for k in CLASSIFICATIONS})
    by_consumer = {}
    paired_roles, paired_no_fit = [], []
    for row in reply["consumers"]:
        who = row["consumer"]
        cfg = cfgs[who]
        pool = prior.eligible(frozen_inputs["corpus"], cfg)[:fixture.K]
        refs = {r["id"]: r for r in pool}
        ordered = list(refs)
        need(ordered == fixture.POOL == row["candidate_ids"] and row["scope"] == cfg["scope"]
             and row["arm"] == "recent", f"{who} changed independent scope/window/base pool")
        drops, exact = fixture.EXPECTED_DROP[who], fixture.EXPECTED_EXACT[who]
        kept = [i for i in ordered if i not in drops]
        expected = {i: "VERIFIED_MISMATCH" if i in drops else "VERIFIED_MATCH" if i in exact else "UNKNOWN"
                    for i in ordered}
        need(row["applicability"] == expected and row["treatment_candidate_ids"] == kept,
             f"{who} did not retain exactly the independently specified applicability partition")
        classification_totals.update(expected.values())
        labels = set(fixture.GOLD_IDS[who])
        need(labels <= set(kept), f"{who} discarded a useful candidate")
        statuses = {arm: row[arm]["status"] for arm in ARMS}
        matched = all(s in VALID for s in statuses.values())
        if matched:
            paired_roles.append(who)
            if not labels:
                paired_no_fit.append(who)
        view = {"scope": cfg["scope"], "baseline_candidates": ordered, "treatment_candidates": kept,
                "applicability": expected, "candidate_counts": {}, "protocols": {}}
        for arm, ids in (("baseline", ordered), ("treatment", kept)):
            c = counts(ids, labels)
            view["candidate_counts"][arm] = c | {"candidate_count": len(ids)}
            total_candidates[arm].update(view["candidate_counts"][arm])
            model, status = row[arm], statuses[arm]
            need(set(model) == {"status", "reason", "model_verified", "ranked_ids", "feed_ids", "reference_bytes"}
                 and status in FORMAT and type(model["model_verified"]) is bool, f"{who}/{arm} invalid redaction")
            reason = model["reason"]
            need(reason is None or (type(reason) is str and REASON.fullmatch(reason) is not None),
                 f"{who}/{arm} did not use a typed status reason")
            ranked, feed = model["ranked_ids"], model["feed_ids"]
            need(type(ranked) is list and type(feed) is list
                 and all(type(i) is str and i in ids for i in ranked + feed)
                 and len(set(ranked)) == len(ranked) and len(set(feed)) == len(feed),
                 f"{who}/{arm} ranked outside its scope or post-treatment pool")
            packed = prior.greedy([refs[i] for i in ranked], cfg)
            size = len(wire(packed))
            need(feed == [x["id"] for x in packed] and model["reference_bytes"] == size <= fixture.BYTE_CAP
                 and len(packed) <= fixture.REF_CAP, f"{who}/{arm} changed reference bytes or cap")
            coverage[arm][FORMAT[status]] += 1
            if status not in VALID:
                need(not ranked and not feed and row["metrics"][arm] is None,
                     f"{who}/{arm} operational failure treated as valid abstention")
            else:
                need(reply["model"] is not None and model["model_verified"] and bool(ranked) == (status == RANKED)
                     and row["metrics"][arm] == counts(feed, labels), f"{who}/{arm} unverified or misgraded output")
            matched_grade = counts(feed, labels) if matched else None
            if matched_grade is not None:
                total_semantics[arm].update(matched_grade | {"roles_scored": 1, "reference_bytes": size})
                if not labels:
                    total_semantics[arm]["correct_no_fit_abstentions"] += int(status == ABSTAINED)
            view["protocols"][arm] = model | {"matched_semantic_grade": matched_grade}
        by_consumer[who] = view
    need(dict(classification_totals) == {"VERIFIED_MATCH": 1, "VERIFIED_MISMATCH": 3, "UNKNOWN": 20},
         "candidate applicability totals contradict the frozen oracle")
    return {"schema": "og.memory-optional-source-applicability.journey/v1", "status": "VERIFIED_COMPARISON",
            "synthetic_only": True, "sends": 0, "authorizes_action": False, "touches_mandatory_lane": False,
            "call_order": reply["call_order"], "reference_caps": {"items": fixture.REF_CAP, "bytes": fixture.BYTE_CAP},
            "candidate_totals": {arm: dict(c) for arm, c in total_candidates.items()},
            "classification_totals": dict(classification_totals),
            "low_overlap_label_kept_unknown": True, "untrusted_card_label_kept_unknown": True,
            "format_coverage": {arm: dict(c) for arm, c in coverage.items()},
            "paired_semantic_roles": paired_roles, "paired_known_no_fit_roles": paired_no_fit,
            "matched_semantic_totals": {arm: dict(c) if paired_roles else None for arm, c in total_semantics.items()},
            "consumers": by_consumer}


def omit(options, *drop):
    return [flag for i in range(0, len(options), 4)
            if options[i][2:] not in drop for flag in options[i:i + 4]]


async def portable(work):
    (work / "home").mkdir()
    setup = prepare(work / "inputs")
    options = setup["evaluate_args"][1:]
    invoke = prior.required.cli
    reply = await invoke(work, ["-m", MODULE, "evaluate", *options], write=False)
    result = score(reply)
    need(reply["model"] is None and reply["call_order"] == "baseline-first"
         and all(c["operational_unavailable"] == len(fixture.NEEDS) for c in result["format_coverage"].values())
         and not result["paired_semantic_roles"], "disabled control manufactured model output")
    control = await invoke(work, ["-m", MODULE, "route", *omit(options, "gold")], write=False)
    authority(control, "SHADOW_ROUTED")
    need(control["consumers"] == [{k: v for k, v in row.items() if k != "metrics"}
                                 for row in reply["consumers"]], "gold influenced routing")
    unchanged = await invoke(work, ["-m", OLD, "evaluate", *omit(options, "applicability")], write=False)
    need(unchanged["status"] == "SHADOW_EVALUATED" and len(unchanged["consumers"]) == len(reply["consumers"])
         and all(all(r[k] == old[k] for k in ("consumer", "scope", "candidate_ids", "baseline"))
                 for r, old in zip(reply["consumers"], unchanged["consumers"])),
         "new baseline does not match the published compact comparator")
    raw = frozen()["applicability"]
    bad_digest = copy.deepcopy(raw)
    stale_corpus = copy.deepcopy(raw)
    stale_corpus["corpus_sha256"] = "0" * 64
    wrong_source = copy.deepcopy(raw)
    wrong_source["assertions"][0]["source_ref"] = raw["assertions"][1]["source_ref"]
    duplicate = copy.deepcopy(raw)
    duplicate["assertions"].append(duplicate["assertions"][0] | {"value": "invented-stock"})
    negative_tests = []
    for name, obj in (("wrong_pin", bad_digest), ("stale_corpus", stale_corpus),
                      ("swapped_source_ref", wrong_source), ("conflicting_duplicate", duplicate)):
        path = work / name
        path.mkdir()
        args = write_input(path, "applicability", obj)
        if name == "wrong_pin":
            args[-1] = "f" * 64
        denied = await invoke(work, ["-m", MODULE, "evaluate", *omit(options, "applicability"), *args],
                              write=False, success=2)
        authority(denied, "REFUSED")
        need(not denied["consumers"], "bad metadata produced a routable partial result")
        negative_tests.append(name)
    return result | {"portable_only": True, "label_free_equal": True, "published_baseline_equal": True,
                     "malformed_metadata_refused": negative_tests}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="mode", required=True)
    sub.add_parser("portable")
    setup = sub.add_parser("prepare")
    setup.add_argument("--destination", type=Path, required=True)
    setup.add_argument("--model-port", type=int)
    grade = sub.add_parser("grade")
    grade.add_argument("--comparison", type=Path, required=True)
    args = parser.parse_args()
    if args.mode == "prepare":
        result = prepare(args.destination, args.model_port)
    elif args.mode == "grade":
        with args.comparison.open("rb") as fd:
            raw = fd.read(1024 * 1024 + 1)
        need(0 < len(raw) <= 1024 * 1024, "missing or oversized comparison receipt")
        result = score(json.loads(raw, object_pairs_hook=router._pairs))
    else:
        with tempfile.TemporaryDirectory(prefix="og-applicability-eval-") as temp:
            result = asyncio.run(portable(Path(temp).resolve()))
    print(json.dumps(result, indent=2, sort_keys=True, ensure_ascii=False))


if __name__ == "__main__":
    main()
