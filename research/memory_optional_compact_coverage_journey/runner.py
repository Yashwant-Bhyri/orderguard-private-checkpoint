"""Prepare and grade a frozen matched protocol assay without starting inference."""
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
MODULE = "research.memory_optional_compact_coverage.cli"
SCHEMA = "og.memory-optional-compact-coverage.result/v1"
ARMS = ("verbose", "compact")
RANKED, ABSTAINED = "LOCAL_RANKED", "LOCAL_ABSTAINED"
UNAVAILABLE, REFUSED = "LOCAL_UNAVAILABLE", "LOCAL_REFUSED"
FORMAT = {RANKED: "valid_ranked", ABSTAINED: "valid_empty", UNAVAILABLE: "operational_unavailable",
          REFUSED: "protocol_refused"}
VALID = {RANKED, ABSTAINED}
REASON = re.compile(r"[A-Z][A-Z0-9_]{1,64}")
PINS = {
    "corpus": "12fab242a9b358d593a2beab14dd505bcec981d99f8c627a9f928cc23f33b959",
    "enrollment": "805bb23bfab9b32059e65f3afece4642b4a99a816d0a0fde6c33326f40d3d221",
    "links": "ce20bfb44378769f29be57335dd56bc31560fc99c0ce3d980b690d93a0c5ae2f",
    "gold": "b413057dc4a5be0dd9cb93c39323162fc400360c703462426318bcc1a357a13b",
}


def frozen():
    corpus = fixture.corpus()
    enrollment = fixture.enrollment(PINS["corpus"])
    data = {"corpus": corpus, "enrollment": enrollment,
            "links": fixture.links(PINS["corpus"], PINS["enrollment"]),
            "gold": fixture.gold(PINS["corpus"], PINS["enrollment"])}
    need(all(sha(wire(obj)) == PINS[tag] for tag, obj in data.items()), "pre-registered input bytes changed")
    lookup = {item["id"]: item for item in corpus["items"]}
    for role, ident in fixture.ANALOGIES.items():
        row = lookup[ident]
        a = prior.tokens(fixture.NEEDS[role]) - router.STOP
        b = prior.tokens(row["topic"] + " " + row["summary"]) - router.STOP
        need(not (a & b), f"{role} analogy is not low-overlap as preregistered")
    return data


def prepare(target, port=None):
    target = target.resolve()
    target.mkdir(mode=0o700)
    data = frozen()
    model = None
    if port is not None:
        need(1024 <= port <= 65535, "expected an enrolled disposable loopback port")
        model = {"name": "qwen3:4b", "sha256": ranking.MODELS["qwen3:4b"][0],
                 "port": port, "timeout_seconds": 90}
    data["experiment"] = {"schema": ranking.EXPERIMENT, "corpus_sha256": PINS["corpus"],
                          "enrollment_sha256": PINS["enrollment"], "links_sha256": PINS["links"],
                          "arm": "recent", "model": model}
    args, input_pins = [], {}
    for name, obj in data.items():
        file = target / f"{name}.json"
        raw = wire(obj)
        with file.open("xb") as stream:
            stream.write(raw)
        input_pins[name] = sha(raw)
        args += [f"--{name}", str(file), f"--{name}-sha256", input_pins[name]]
    return {"cli_module": MODULE, "evaluate_args": ["evaluate", *args], "pins": input_pins,
            "prespecified_primary_call_order": "verbose-first", "inference_was_not_started": True}


def policy_grade(ids, labels):
    present = set(ids)
    return {"true_positives": len(present & labels), "missed_relevant": len(labels - present),
            "irrelevant": len(present - labels), "relevant": len(labels)}


def paired(statuses):
    return all(statuses[p] in VALID for p in ARMS)


def authority(reply, expected):
    need(reply["schema"] == SCHEMA and reply["status"] == expected and reply["suggestions_only"] is True
         and reply["sends"] == 0 and reply["authorizes_action"] is False and reply["touches_mandatory_lane"] is False,
         "wire result supplied a send, authority or wrong receipt schema/status")


def score(reply):
    authority(reply, "SHADOW_EVALUATED")
    order = reply["call_order"]
    need(order in ("verbose-first", "compact-first"), "invalid or missing reported call order")
    if reply.get("model") is not None:
        known = {"name": "qwen3:4b", "sha256": ranking.MODELS["qwen3:4b"][0],
                 "expected_runtime_version": ranking.VERSION}
        need(reply["model"] == known, "response did not bind the same exact local model")
    data = frozen()
    configs = {cfg["consumer"]: cfg for cfg in data["enrollment"]["consumers"]}
    need([row["consumer"] for row in reply["consumers"]] == list(configs), "wrong candidate experiment roster")
    grades = {policy: Counter() for policy in ARMS}
    format_coverage = {policy: Counter({tag: 0 for tag in FORMAT.values()}) for policy in ARMS}
    refusals = {policy: Counter() for policy in ARMS}
    workers, matched, paired_no_fit = {}, [], []
    for row in reply["consumers"]:
        role, cfg = row["consumer"], configs[row["consumer"]]
        pool = prior.eligible(data["corpus"], cfg)[:fixture.K]
        refs = {item["id"]: item for item in pool}
        labels = set(fixture.GOLD_IDS[role])
        need(list(refs) == row["candidate_ids"] == fixture.POOL and row["scope"] == cfg["scope"]
             and row["arm"] == "recent" and labels <= set(refs), "comparison changed the authorized pool/time/cut")
        statuses = {policy: row[policy]["status"] for policy in ARMS}
        is_pair = paired(statuses)
        if is_pair:
            matched.append(role)
            if role in fixture.NO_FIT:
                paired_no_fit.append(role)
        worker = {"paired_eligible_for_semantics": is_pair, "known_no_fit": role in fixture.NO_FIT, "protocols": {}}
        for policy in ARMS:
            p, s = row[policy], statuses[policy]
            need(set(p) == {"status", "reason", "model_verified", "ranked_ids", "feed_ids", "reference_bytes"}
                 and s in FORMAT and type(p["model_verified"]) is bool,
                 f"{role}/{policy} did not return a strict redacted format state")
            reason = p["reason"]
            need(reason is None or (type(reason) is str and REASON.fullmatch(reason) is not None),
                 f"{role}/{policy} returned free-form reasoning")
            ranked, feed = p["ranked_ids"], p["feed_ids"]
            need(type(ranked) is list and type(feed) is list
                 and all(type(i) is str and i in refs for i in ranked + feed)
                 and len(set(ranked)) == len(ranked) and len(set(feed)) == len(feed),
                 f"{role}/{policy} returned repeat or out-of-scope IDs")
            packed = prior.greedy([refs[i] for i in ranked], cfg)
            length = len(wire(packed))
            need(feed == [r["id"] for r in packed] and length == p["reference_bytes"] <= fixture.BYTE_CAP
                 and len(packed) <= fixture.REF_CAP, f"{role}/{policy} violated common ID packing and cap")
            format_coverage[policy][FORMAT[s]] += 1
            if s not in VALID:
                need(not ranked and not feed and row["metrics"][policy] is None,
                     f"{role}/{policy} unscored output treated as a real abstention")
                refusals[policy][reason or s] += 1
            else:
                need(p["model_verified"] and bool(ranked) == (s == RANKED),
                     f"{role}/{policy} accepted unverified or mistyped model output")
            # Do not compute standalone semantics for a valid arm if its partner
            # did not return a verified result. Such a role is format-only.
            grade = policy_grade(feed, labels) if is_pair else None
            if grade is not None:
                need(row["metrics"][policy] == grade, f"{role}/{policy} mismatch on independent paired labels")
                grades[policy].update(grade | {"roles_scored": 1, "ref_bytes": length})
                if role in fixture.NO_FIT:
                    grades[policy]["correct_no_fit_abstentions"] += int(s == ABSTAINED)
            worker["protocols"][policy] = {
                "status": s, "format_class": FORMAT[s], "reason": reason, "model_verified": p["model_verified"],
                "ranked_ids": ranked, "ref_ids": feed, "ref_bytes": length, "matched_pair_semantic_grade": grade,
                "next_check_analogs_if_refs_read": [fixture.NEXT_IF_RETURNED[x] for x in feed if x in labels]
                                                  if is_pair else None,
            }
        workers[role] = worker
    return {"schema": "og.memory-optional-compact-coverage.journey/v1", "synthetic_only": True,
            "sends": 0, "authorizes_action": False, "touches_mandatory_lane": False,
            "candidate_ids": fixture.POOL, "ref_cap": fixture.REF_CAP, "ref_byte_cap": fixture.BYTE_CAP,
             "roles_attempted_per_protocol": len(configs), "call_order": order, "paired_semantic_roles": matched,
            "paired_known_no_fit_roles": paired_no_fit,
            "format_coverage": {p: dict(counts) | {"valid": counts["valid_ranked"] + counts["valid_empty"],
                                                  "nonvalid_reasons": dict(refusals[p])}
                                for p, counts in format_coverage.items()},
            "matched_semantic_totals": {k: dict(counts) if matched else None for k, counts in grades.items()},
            "workers": workers}


def pair_state_controls():
    # Pure status cases only, not model or semantic evidence.
    for a, b, allow in [(RANKED, ABSTAINED, True), (ABSTAINED, ABSTAINED, True),
                        (RANKED, UNAVAILABLE, False), (REFUSED, ABSTAINED, False),
                        (UNAVAILABLE, REFUSED, False)]:
        need(paired({"verbose": a, "compact": b}) == allow,
             "format-only case leaked into matched semantic denominator")
    return 5


async def portable(work):
    (work / "home").mkdir()
    manifest = prepare(work / "input")
    args = manifest["evaluate_args"]
    result = await prior.required.cli(work, ["-m", MODULE, *args], write=False)
    observed = score(result)
    plain = args[1:]
    no_labels = [field for i in range(0, len(plain), 4) if plain[i] != "--gold" for field in plain[i:i + 4]]
    routed = await prior.required.cli(work, ["-m", MODULE, "route", *no_labels], write=False)
    authority(routed, "SHADOW_ROUTED")
    need(routed["call_order"] == observed["call_order"] == "verbose-first",
         "portable primary call order did not use the prespecified default")
    need(routed["consumers"] == [{k: v for k, v in row.items() if k != "metrics"} for row in result["consumers"]],
         "disabled label-free path changed candidate or format results")
    need(not observed["paired_semantic_roles"] and all(
         m["operational_unavailable"] == len(fixture.NEEDS) and not m["valid"]
         for m in observed["format_coverage"].values()), "disabled protocol fabricated abstention or semantic grade")
    # Malformed-receipt negatives use modified disabled output, not fake model results.
    foreign = copy.deepcopy(result)
    foreign["consumers"][0]["compact"]["ranked_ids"] = ["foreign-public-pdf-check"]
    wrong = copy.deepcopy(result)
    wrong["consumers"][0]["verbose"]["reference_bytes"] = 181
    over = copy.deepcopy(result)
    over["consumers"][0]["metrics"]["compact"] = policy_grade([], set(fixture.GOLD_IDS["panel-span"]))
    for bad in (foreign, wrong, over):
        try:
            score(bad)
        except RuntimeError:
            continue
        raise RuntimeError("tampered disabled receipt was accepted")
    observed["portable_label_free_matches"] = True
    observed["portable_no_inference"] = True
    observed["status_pair_controls_passed"] = pair_state_controls()
    observed["tampered_receipt_controls_refused"] = 3
    return observed


def read_receipt(file):
    with file.open("rb") as stream:
        raw = stream.read(1024 * 1024 + 1)
    need(0 < len(raw) <= 1024 * 1024, "missing or oversized comparison receipt")
    return json.loads(raw, object_pairs_hook=router._pairs)


def main():
    p = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    sub = p.add_subparsers(dest="action")
    sub.add_parser("portable")
    setup = sub.add_parser("prepare")
    setup.add_argument("--destination", required=True, type=Path)
    setup.add_argument("--model-port", type=int)
    grade = sub.add_parser("grade")
    grade.add_argument("--comparison", type=Path, required=True)
    args = p.parse_args()
    if args.action == "prepare":
        result = prepare(args.destination, args.model_port)
    elif args.action == "grade":
        result = score(read_receipt(args.comparison))
    else:
        with tempfile.TemporaryDirectory(prefix="og-compact-coverage-") as folder:
            result = asyncio.run(portable(Path(folder).resolve()))
    print(json.dumps(result, indent=2, ensure_ascii=False, sort_keys=True))


if __name__ == "__main__":
    main()
