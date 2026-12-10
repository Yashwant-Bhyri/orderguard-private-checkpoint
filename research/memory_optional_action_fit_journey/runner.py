"""Prepare and independently grade the frozen action-fit comparison, without inference."""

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

wire, sha, need = prior.wire, prior.sha, prior.need
SCORER = "research.memory_optional_action_fit.cli"
RESULT = "og.memory-optional-action-fit.result/v1"
POLICIES = ("rank_only", "action_fit")
RANKED, ABSTAINED = "LOCAL_RANKED", "LOCAL_ABSTAINED"
UNSCORED = {"LOCAL_UNAVAILABLE", "LOCAL_REFUSED"}
PINS = {
    "corpus": "4caf50c559cdbb74c01953a6c52e2c5f7dff952af5d827f56a957ed77510bf2b",
    "enrollment": "2aec68766be8e020591294e927cfc0a08783a3d266a341ce7348fdf35e7909f7",
    "links": "fc4967fa30355e9f2c685c330bff4aaa94ca2b81e2e64d4d3ce8207328bbd922",
    "gold": "8551607d75be0fc691a31003bd347ea4a245c9294bbb2f9c48f961139d905c73",
}
CONJUNCTIONS = {"before", "either"}
REASON = re.compile(r"[A-Z][A-Z0-9_]{1,64}")


def frozen():
    corpus = fixture.corpus()
    enrollment = fixture.enrollment(PINS["corpus"])
    out = {"corpus": corpus, "enrollment": enrollment,
           "links": fixture.links(PINS["corpus"], PINS["enrollment"]),
           "gold": fixture.gold(PINS["corpus"], PINS["enrollment"])}
    need(all(sha(wire(obj)) == PINS[key] for key, obj in out.items()), "frozen case bytes changed")
    by_id = {item["id"]: item for item in corpus["items"]}
    for role, ident in fixture.ANALOGIES.items():
        item = by_id[ident]
        stop = router.STOP | CONJUNCTIONS
        need(not ((prior.tokens(fixture.NEEDS[role]) - stop) &
                  (prior.tokens(item["topic"] + " " + item["summary"]) - stop)),
             "a supposedly low-lexical analogy shares substantive words with its task")
    return out


def prepare(target, port=None):
    # Creation is exclusive; never overwrite any existing author or model files.
    target = target.resolve()
    target.mkdir(mode=0o700)
    out = frozen()
    model = None
    if port is not None:
        need(1024 <= port <= 65535, "expected a separately enrolled loopback port")
        model = {"name": "qwen3:4b", "sha256": ranking.MODELS["qwen3:4b"][0],
                 "port": port, "timeout_seconds": 90}
    out["experiment"] = {"schema": ranking.EXPERIMENT, "corpus_sha256": PINS["corpus"],
                          "enrollment_sha256": PINS["enrollment"], "links_sha256": PINS["links"],
                          "arm": "recent", "model": model}
    args, pins = [], {}
    for name, value in out.items():
        file = target / f"{name}.json"
        raw = wire(value)
        with file.open("xb") as stream:
            stream.write(raw)
        pins[name] = sha(raw)
        args.extend((f"--{name}", str(file), f"--{name}-sha256", pins[name]))
    return {"cli_module": SCORER, "evaluate_args": ["evaluate", *args], "pins": pins,
            "inference_was_not_started": True}


def measure(selected, relevant):
    return {"true_positives": len(selected & relevant), "missed_relevant": len(relevant - selected),
            "irrelevant": len(selected - relevant), "relevant": len(relevant)}


def authority(reply):
    need(reply["suggestions_only"] is True and reply["sends"] == 0
         and reply["authorizes_action"] is False and reply["touches_mandatory_lane"] is False,
         "comparison exposed authority or touched delivery")


def score(reply, expect_live=False):
    authority(reply)
    need(reply["schema"] == RESULT and reply["status"] == "SHADOW_EVALUATED",
         "expected an actual matched comparison receipt")
    source = frozen()
    configs = {item["consumer"]: item for item in source["enrollment"]["consumers"]}
    need([row["consumer"] for row in reply["consumers"]] == list(configs), "cohort enrollment changed")
    reports, sum_grades = {}, {p: Counter() for p in POLICIES}
    paired_roles, paired_grades = [], {p: Counter() for p in POLICIES}
    for row in reply["consumers"]:
        role, cfg = row["consumer"], configs[row["consumer"]]
        actual_pool = prior.eligible(source["corpus"], cfg)[:fixture.K]
        by_id = {item["id"]: item for item in actual_pool}
        truth = set(fixture.GOLD_IDS[role])
        need(row["arm"] == "recent" and row["scope"] == cfg["scope"]
             and row["candidate_ids"] == list(by_id) == fixture.POOL and truth <= set(by_id),
             "comparison changed the scoped time/channel candidate set")
        outcomes = {}
        for policy in POLICIES:
            packet, grade = row[policy], row["metrics"][policy]
            need(set(packet) == {"status", "reason", "model_verified", "ranked_ids", "feed_ids", "reference_bytes"},
                 f"{role}/{policy} escaped the allowed redacted result fields")
            status, reason = packet["status"], packet["reason"]
            need(reason is None or (type(reason) is str and REASON.fullmatch(reason)),
                 f"{role}/{policy} returned free-form rationale instead of a typed reason")
            ranked, refs = packet["ranked_ids"], packet["feed_ids"]
            need(type(ranked) is list and type(refs) is list
                 and all(type(x) is str and x in by_id for x in ranked + refs)
                 and len(set(ranked)) == len(ranked) and len(set(refs)) == len(refs),
                 f"{role}/{policy} returned a forbidden, non-typed or duplicate ID")
            expected_refs = prior.greedy([by_id[ident] for ident in ranked], cfg)
            length = len(wire(expected_refs))
            need([obj["id"] for obj in expected_refs] == refs and packet["reference_bytes"] == length <= fixture.BYTE_CAP
                 and len(refs) <= fixture.REF_CAP, f"{role}/{policy} failed exact common ref packing")
            need(status in {RANKED, ABSTAINED} | UNSCORED and type(packet["model_verified"]) is bool,
                 f"{role}/{policy} did not return an explicit typed status")
            if status in UNSCORED:
                need(not ranked and not refs and grade is None, f"{role}/{policy} unscored is not an abstention")
                scored = None
            else:
                need(packet["model_verified"] is True and bool(ranked) == (status == RANKED),
                     f"{role}/{policy} reported scored output without a verified model")
                scored = measure(set(refs), truth)
                need(grade == scored, f"{role}/{policy} diverged from independently authored labels")
                sum_grades[policy].update(scored | {"roles_scored": 1, "ref_bytes": length})
            if expect_live:
                need(status not in UNSCORED, f"{role}/{policy} paired condition unscored; cannot make a complete live comparison")
            outcomes[policy] = {"status": status, "reason": packet["reason"], "model_verified": packet["model_verified"],
                "ranked_ids": ranked, "ref_ids": refs, "ref_bytes": length, "grade": scored,
                "next_check_analogs_if_refs_read": [fixture.NEXT_IF_RETURNED[x] for x in refs if x in truth],
                "correct_abstention_on_known_no_fit": status == ABSTAINED if role == fixture.NO_FIT and scored is not None
                                                      else None}
        reports[role] = outcomes
        if all(outcomes[p]["grade"] is not None for p in POLICIES):
            paired_roles.append(role)
            for policy in POLICIES:
                paired_grades[policy].update(outcomes[policy]["grade"] | {"roles_scored": 1,
                                            "ref_bytes": outcomes[policy]["ref_bytes"]})
    return {"schema": "og.memory-optional-action-fit.journey/v1", "synthetic_only": True,
            "authorizes_action": False, "sends": 0, "touches_mandatory_lane": False, "candidate_ids": fixture.POOL,
            "ref_cap": fixture.REF_CAP, "reference_array_byte_cap": fixture.BYTE_CAP,
            "positive_labels": sum(map(len, fixture.GOLD_IDS.values())),
             "workers": reports, "totals": {policy: dict(t) if t else None for policy, t in sum_grades.items()},
            "paired_scored_roles": paired_roles,
            "paired_totals": {policy: dict(t) if t else None for policy, t in paired_grades.items()}}


async def portable(work):
    (work / "home").mkdir()
    setup = prepare(work / "input")
    receipt = await prior.required.cli(work, ["-m", SCORER, *setup["evaluate_args"]], write=False)
    result = score(receipt)
    args = setup["evaluate_args"][1:]
    label_free = [value for i in range(0, len(args), 4) if args[i] != "--gold" for value in args[i:i + 4]]
    routed = await prior.required.cli(work, ["-m", SCORER, "route", *label_free], write=False)
    authority(routed)
    need(routed["status"] == "SHADOW_ROUTED" and routed["schema"] == RESULT
         and routed["consumers"] == [{k: v for k, v in row.items() if k != "metrics"} for row in receipt["consumers"]],
         "portable label-free and graded receipt diverged")
    need(all(p["status"] == "LOCAL_UNAVAILABLE" and p["grade"] is None
             for role in result["workers"].values() for p in role.values()),
         "disabled model case invented inference or labeled failures as abstention")
    # Negative-control receipt mutations, not simulated model samples. The
    # original model-disabled result stays untouched.
    intruder = copy.deepcopy(receipt)
    intruder["consumers"][0]["action_fit"]["ranked_ids"] = ["foreign-perfect-quiet-test"]
    illegal = copy.deepcopy(receipt)
    illegal["sends"] = 1
    bad_metric = copy.deepcopy(receipt)
    bad_metric["consumers"][0]["metrics"]["action_fit"] = measure(set(), {"judging-only-survivors"})
    for value in (intruder, illegal, bad_metric):
        try:
            score(value)
        except RuntimeError:
            continue
        raise RuntimeError("independent grader accepted a tampered negative-control receipt")
    result["portable_no_model_inference"] = True
    result["portable_label_free_route_matched"] = True
    result["tampered_receipt_controls_refused"] = 3
    return result


def slim(reply_path):
    with reply_path.open("rb") as file:
        raw = file.read(1024 * 1024 + 1)
    need(0 < len(raw) <= 1024 * 1024, "missing or oversized scorer receipt")
    return json.loads(raw, object_pairs_hook=router._pairs)


def main():
    cli = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    sub = cli.add_subparsers(dest="action")
    sub.add_parser("portable")
    p = sub.add_parser("prepare")
    p.add_argument("--destination", type=Path, required=True)
    p.add_argument("--model-port", type=int, default=None)
    g = sub.add_parser("grade")
    g.add_argument("--comparison", type=Path, required=True)
    g.add_argument("--expect-live", action="store_true")
    args = cli.parse_args()
    if args.action == "prepare":
        result = prepare(args.destination, args.model_port)
    elif args.action == "grade":
        result = score(slim(args.comparison), expect_live=args.expect_live)
    else:
        with tempfile.TemporaryDirectory(prefix="og-optional-action-fit-") as d:
            result = asyncio.run(portable(Path(d).resolve()))
    print(json.dumps(result, indent=2, sort_keys=True, ensure_ascii=False))


if __name__ == "__main__":
    main()
