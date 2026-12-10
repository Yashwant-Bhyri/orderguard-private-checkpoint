"""Run a frozen semantic ranking fixture, optionally on an enrolled local runtime."""
import argparse
import asyncio
from collections import Counter
import json
import os
from pathlib import Path
import sys
import tempfile

from ..memory_optional_context import router
from ..memory_optional_local_ranking import ranking
from ..memory_optional_context_journey import runner as prior
from . import fixture

wire, sha, need = prior.wire, prior.sha, prior.need
CLI = "research.memory_optional_local_ranking.cli"
RESULT = "og.memory-optional-local-ranking.result/v1"
API_DIGEST = "359d7dd4bcdab3d86b87d73ac27966f4dbb9f5efdfcc75d34a8764a09474fae7"
PINS = {
    "corpus": "3aee0c93b736c6080b87130127093f83eec85fdd0ec30f6c726c9e1f74f33d46",
    "enrollment": "223ca95e65ccfc6d4ea5f79110b2050921830eaba7fcc2ef14ec6a26f1768613",
    "links": "108cc8293681d65c0f5b1a9223a2419773d338305e98c4324e35d295d3013547",
    "gold": "b9f79ece2e65d41f3235b40f36e15bab2bd6a4f7491f293cea7abc427cbd114b",
    "portable": "34557cd5e2819068f7d6ed3ecc4dd6b964ed6b4181b4a43fa17e4ec3e4dd125e",
}
LOCAL_VALID = {"LOCAL_RANKED", "LOCAL_ABSTAINED"}
LOCAL_NOT_SCORED = {"LOCAL_UNAVAILABLE", "LOCAL_REFUSED"}


def exact_file(work, name, value, *, expected=None, argname=None):
    path = work / f"{name}.json"
    raw = wire(value)
    pin = sha(raw)
    need(expected is None or pin == expected, f"preregistered {name} changed")
    path.write_bytes(raw)
    key = argname or name
    return [f"--{key}", str(path), f"--{key}-sha256", pin]


def prepare(work):
    corpus = fixture.corpus()
    enrollment = fixture.enrollment(PINS["corpus"])
    relations = fixture.links(PINS["corpus"], PINS["enrollment"])
    gold = fixture.gold(PINS["corpus"], PINS["enrollment"])
    flags = {name: exact_file(work, name, value, expected=PINS[name]) for name, value in (
        ("corpus", corpus), ("enrollment", enrollment), ("links", relations), ("gold", gold))}
    by_id = {record["id"]: record for record in corpus["items"]}
    for role, ident in fixture.ANALOGIES.items():
        record = by_id[ident]
        need(not ((prior.tokens(fixture.NEEDS[role]) - router.STOP) &
                  (prior.tokens(record["topic"] + " " + record["summary"]) - router.STOP)),
             f"{role} no-overlap case unexpectedly shares content words")
    return corpus, enrollment, flags


async def execute(work, module, options, *, port=None, expected_exit=0):
    outer = os.environ.get("OG_OPTIONAL_RANKING_ISOLATED") == "1"
    if port is not None:
        need(outer and 1024 <= port <= 65535 and os.environ.get("OG_LOCAL_RANK_PORT") == str(port)
             and os.environ.get("OG_LOCAL_RANK_MODEL") == fixture.MODEL,
             "live calls require the disposable pinned launch wrapper, not a shared service")
    if not outer:
        return await prior.required.cli(work, ["-m", module, *options], write=False, success=expected_exit)
    # Inherit the outer authenticated fixture process's OS sandbox; do not
    # nest sandbox-exec or launch another daemon from the journey.
    _, env = prior.race.props(work, "reader")
    if port is not None:
        env.update(OG_OPTIONAL_RANKING_ISOLATED="1", OG_LOCAL_RANK_PORT=str(port), OG_LOCAL_RANK_MODEL=fixture.MODEL)
    child = await asyncio.create_subprocess_exec(sys.executable, "-B", "-m", module, *options,
        cwd=prior.race.REPO, env=env, stdin=asyncio.subprocess.DEVNULL,
        stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.PIPE)
    try:
        out, err = await asyncio.wait_for(child.communicate(), 350)
        need(child.returncode == expected_exit and out, f"enrolled run failed: {out[:300]!r} {err[:300]!r}")
        return json.loads(out)
    finally:
        if child.returncode is None:
            child.kill()
            await child.wait()


def strict_response_boundary():
    need(ranking.parse_ranks('{"ranked_ids":[]}', fixture.POOL) == (), "valid empty response did not abstain")
    need(ranking.parse_ranks('{"ranked_ids":["museum-empty-hook"]}', fixture.POOL) == ("museum-empty-hook",),
         "exact approved identifier did not parse")
    malformed = [
        'look here: {"ranked_ids":["museum-empty-hook"]}',
        '{"ranked_ids":["west-perfect-mirror"]}',
        '{"ranked_ids":["museum-empty-hook","museum-empty-hook"]}',
        '{"ranked_ids":[3]}',
        '{"ranked_ids":[],"claimed_score":1}'
    ]
    for raw in malformed:
        try:
            ranking.parse_ranks(raw, fixture.POOL)
        except (TypeError, ValueError):
            continue
        raise RuntimeError("invalid response exposed a score or out-of-scope identifier")
    return len(malformed)


def guard(reply, status):
    need(reply["schema"] == RESULT and reply["status"] == status and reply["suggestions_only"] is True
         and reply["authorizes_action"] is False and reply["sends"] == 0
         and reply["touches_mandatory_lane"] is False, "attempt supplied authority, delivery or wrong status")


def metrics(ids, labels):
    return {"true_positives": len(ids & labels), "missed_relevant": len(labels - ids),
            "irrelevant": len(ids - labels), "relevant": len(labels)}


def assess(corpus, enrollment, response, reference):
    guard(response, "SHADOW_EVALUATED")
    defs = {cfg["consumer"]: cfg for cfg in enrollment["consumers"]}
    need([r["consumer"] for r in response["consumers"]] == list(defs), "runner changed cohort members")
    stats, aggregate = {}, {"heuristic": Counter(), "local": Counter()}
    for row in response["consumers"]:
        role = row["consumer"]
        cfg = defs[role]
        pool = prior.eligible(corpus, cfg)[:fixture.K]
        by_id = {i["id"]: i for i in pool}
        truth = set(fixture.RELEVANT[role])
        need(row["scope"] == cfg["scope"] and row["arm"] == "recent"
             and row["candidate_ids"] == [i["id"] for i in pool] == fixture.POOL
             and truth <= set(by_id), f"{role} did not share a fixed fully scoped candidate set")
        local_state = row["local"]["status"]
        sides = {}
        for side in ("heuristic", "local"):
            payload = row[side]
            ranked = payload["ranked_ids"]
            items = payload["items"]
            selected = [item["id"] for item in items]
            size = len(wire(items))
            need(len(ranked) == len(set(ranked)) and len(selected) == len(set(selected))
                 and set(ranked) <= set(by_id) and set(selected) <= set(ranked)
                 and all(item == prior.packet(by_id[item["id"]]) for item in items)
                 and size == payload["bytes"] <= fixture.BYTES and len(items) <= fixture.REFS
                 and payload["matched_count"] == len(ranked), f"{role}/{side} violated scope, IDs or cap")
            need(items == prior.greedy([by_id[i] for i in ranked], cfg),
                 "final ref packing diverged for a shared selection budget")
            if side == "heuristic":
                need(all(payload[k] == reference[role][k] for k in ("items", "bytes", "matched_count")),
                     "common pool changed original deterministic output")
            else:
                need(local_state in LOCAL_VALID | LOCAL_NOT_SCORED
                     and (bool(ranked) == (local_state == "LOCAL_RANKED")),
                     "ranker did not distinguish valid nonempty, abstain and missing score")
            grade = None if side == "local" and local_state in LOCAL_NOT_SCORED else metrics(set(selected), truth)
            need(row["metrics"][side] == grade, f"{role}/{side} metrics differ from preregistered labels")
            if grade is not None:
                aggregate[side].update(grade | {"workers_scored": 1, "reference_array_bytes": size,
                                               "refs": len(items)})
            sides[side] = {"status": payload["status"], "ranked_ids": ranked, "ref_ids": selected,
                "ref_bytes": size, "grade": grade,
                "hypothetical_next_checks_exposed": [fixture.NEXT_IF_VISIBLE[t] for t in selected if t in truth],
                "no_positive_case_abstained": not ranked if not truth and grade is not None else None}
            if side == "local":
                sides[side]["reason"] = payload.get("reason")
        need(local_state not in LOCAL_VALID or row["model_verified"] is True,
             f"{role} reported ranking/abstention without verified native model")
        sides["local"]["model_verified"] = row["model_verified"]
        stats[role] = sides
    return stats, {key: dict(v) if v else None for key, v in aggregate.items()}


async def run(work, port=None, repeat=False):
    (work / "home").mkdir(exist_ok=True)
    corpus, enrollment, inputs = prepare(work)
    common = inputs["corpus"] + inputs["enrollment"]
    baseline = await execute(work, prior.OPTIONAL, ["route", *common])
    prior.no_delivery(baseline, "SHADOW_ROUTED")
    reference = {row["consumer"]: row["routes"]["topical"] for row in baseline["consumers"]}
    fixture_inputs = common + inputs["links"] + inputs["gold"]
    pins = (PINS["corpus"], PINS["enrollment"], PINS["links"])
    portable = exact_file(work, "portable", fixture.experiment(*pins), expected=PINS["portable"], argname="experiment")
    offline = await execute(work, CLI, ["evaluate", *fixture_inputs, *portable])
    heuristic, portable_totals = assess(corpus, enrollment, offline, reference)
    need(all(row["local"]["status"] == "LOCAL_UNAVAILABLE" and row["local"]["grade"] is None
             for row in heuristic.values()), "no-inference replay invented a score")
    unsupported = exact_file(work, "unsupported",
        fixture.experiment(*pins, model={"name": "not-in-pinned-local-allowlist", "sha256": API_DIGEST,
                                        "port": 49154, "timeout_seconds": 60}), argname="experiment")
    bad = await execute(work, CLI, ["evaluate", *fixture_inputs, *unsupported], expected_exit=2)
    guard(bad, "REFUSED")
    need(not bad["consumers"], "unsupported enrollment published comparisons")
    live = None
    if port is not None:
        model = {"name": fixture.MODEL, "sha256": API_DIGEST, "port": port, "timeout_seconds": 90}
        options = exact_file(work, "live", fixture.experiment(*pins, model=model), argname="experiment")
        live_cmd = ["evaluate", *fixture_inputs, *options]
        resolved = await execute(work, CLI, live_cmd, port=port)
        need(resolved["model"] == {"name": fixture.MODEL, "sha256": API_DIGEST,
                                    "expected_runtime_version": ranking.VERSION},
             "local execution did not bind the requested model/version")
        rows, local_totals = assess(corpus, enrollment, resolved, reference)
        agreement = None
        if repeat:
            repeated = await execute(work, CLI, live_cmd, port=port)
            rows_again, _ = assess(corpus, enrollment, repeated, reference)
            agreement = {role: rows[role]["local"] == rows_again[role]["local"] for role in rows}
            repeat_rows = rows_again
        else:
            repeat_rows = None
        live = {"api_model_digest": API_DIGEST, "installed_manifest_sha256": fixture.INSTALLED_MANIFEST_DIGEST,
                "model": fixture.MODEL, "workers": rows, "totals": local_totals,
                "same_fixed_manifest_repeat_outcome_equal": agreement, "repeated_workers": repeat_rows}
    return {"schema": "og.memory-optional-local-ranking.journey/v1", "synthetic_only": True,
            "authorizes_action": False, "sends": 0, "touches_mandatory_lane": False, "candidate_ids": fixture.POOL,
            "max_ref_array_bytes_per_worker": fixture.BYTES, "max_refs_per_worker": fixture.REFS,
            "analogy_content_tokens_do_not_overlap": True, "wrong_scope_future_expired_ungrounded_not_admitted": True,
             "model_reply_is_strict_allowlisted_id_json_not_confidence": True,
            "invalid_reply_controls_refused": strict_response_boundary(),
            "unsupported_model_refused_before_any_comparison": True, "portable_no_model_totals": portable_totals,
            "portable_no_model_workers": heuristic, "local": live}


def main():
    p = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    p.add_argument("--local-port", type=int)
    p.add_argument("--repeat", action="store_true")
    args = p.parse_args()
    if args.repeat and args.local_port is None:
        p.error("--repeat requires --local-port")
    with tempfile.TemporaryDirectory(prefix="og-optional-semantic-") as path:
        result = asyncio.run(run(Path(path).resolve(), args.local_port, args.repeat))
    print(json.dumps(result, indent=2, sort_keys=True, ensure_ascii=False))


if __name__ == "__main__":
    main()
