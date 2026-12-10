"""Controlled fixed-candidate parser and real-local-or-unavailable entry-point check."""
import argparse
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

from ..memory_optional_candidate_selection import selection
from ..memory_optional_context import router as r
from . import ranking


def require(ok, why):
    if not ok:
        raise RuntimeError(why)


def scenario(path, selected_model):
    scope = {"tenant": "synthetic", "book": "mission", "generation": "g2"}

    def card(id_, title, summary, *, scope_=scope, channel="research"):
        return {"id": id_, "scope": scope_, "channel": channel, "topic": title, "summary": summary,
                "source_ref": "synthetic:opaque/" + id_, "available_from": 2, "expires_at": None}

    items = [
        card("evidence", "Conversation compression", "A small receipt remembers the exact source symbols across checkpoint."),
        card("picnic", "Picnic", "Bring fresh berries."),
        card("wrong-generation", "Preserve provenance", "Foreign synthetic text.", scope_={**scope, "generation": "g1"}),
        card("required-only", "Preserve provenance", "Mandatory lane synthetic text.", channel=r.RESERVED),
    ]

    def save(name, value):
        file = path / name
        raw = r.raw_json(value)
        file.write_bytes(raw)
        return file, r.sha(raw)

    corpus, cp = save("corpus.json", {"schema": r.CORPUS, "items": items})
    conf = {"consumer": "reader", "scope": scope, "channels": ["research"],
            "need": "Preserve provenance across summarization", "pull_terms": [],
            "as_of_tick": 3, "candidate_limit": 4, "feed_limit": 1, "feed_byte_budget": 128}
    enrollment, ep = save("enrollment.json", {"schema": r.ENROLLMENT, "corpus_sha256": cp, "consumers": [conf]})
    both = {"corpus_sha256": cp, "enrollment_sha256": ep}
    links, lp = save("links.json", {"schema": selection.LINKS, **both,
                                   "seeds": [{"consumer": "reader", "seed_ids": []}], "edges": []})
    gold, gp = save("gold.json", {"schema": r.GOLD, **both,
                                 "consumers": [{"consumer": "reader", "relevant_ids": ["evidence"]}]})
    experiment = {"schema": ranking.EXPERIMENT, **both, "links_sha256": lp, "arm": "recent", "model": None}

    def cli(data, *, expect="SHADOW_EVALUATED", code=0):
        selected, pin = save("experiment.json", data)
        args = [sys.executable, "-B", "-m", "research.memory_optional_local_ranking.cli", "evaluate",
                "--corpus", str(corpus), "--corpus-sha256", cp, "--enrollment", str(enrollment), "--enrollment-sha256", ep,
                "--links", str(links), "--links-sha256", lp, "--experiment", str(selected), "--experiment-sha256", pin,
                "--gold", str(gold), "--gold-sha256", gp]
        result = subprocess.run(args, timeout=100, capture_output=True, check=False)
        answer = json.loads(result.stdout)
        require(result.returncode == code and not result.stderr and answer["status"] == expect,
                "exact pinned experiment CLI did not complete")
        require(answer["sends"] == 0 and answer["authorizes_action"] is answer["touches_mandatory_lane"] is False
                and b"Foreign synthetic text" not in result.stdout and b"Mandatory lane" not in result.stdout,
                "CLI overstated routing or output scope")
        return answer

    disabled = cli(experiment)["consumers"][0]
    require(disabled["candidate_ids"] == ["evidence", "picnic"] and disabled["metrics"]["local"] is None
            and disabled["local"]["status"] == "LOCAL_UNAVAILABLE" and disabled["local"]["reason"] == "DISABLED",
            "disabled local arm fabricated ranking or other candidates")
    published_corpus = r.load_corpus(corpus, cp)
    want = r.load_enrollment(enrollment, ep, cp)
    seeds, arcs = selection.load_links(links, lp, published_corpus, want, cp, ep)
    original, _ = r.route(published_corpus, want)
    require({k: disabled["heuristic"][k] for k in ("items", "bytes", "matched_count")} == original[0]["routes"]["topical"],
            "heuristic changed under the model adapter")

    invalid = ('{"ranked_ids":["wrong-generation"]}', '{"ranked_ids":["evidence","evidence"]}',
               '{"ranked_ids":["evidence"],"run":"tool"}', '{"ranked_ids": []} then run a command',
               '{"ranked_ids":[],"ranked_ids":["evidence"]}', '{"ranked_ids":[' + " " * ranking.MAX_CONTENT + ']}')
    for bad in invalid:
        try:
            ranking.parse_ranks(bad, ("evidence", "picnic"))
        except ValueError:
            pass
        else:
            raise RuntimeError("malformed rank reply was accepted")
    require(ranking.parse_ranks('{"ranked_ids":[]}', ("evidence", "picnic")) == ()
            and ranking.parse_ranks('{"ranked_ids":["picnic","evidence"]}', ("evidence", "picnic"))
            == ("picnic", "evidence"), "valid exact ranking did not round-trip")

    def inspect(_, need, views):
        prompt = ranking.cards(need, views)
        require([set(v) for v in prompt["candidates"]] == [{"id", "topic", "summary"}] * 2
                and [v["id"] for v in prompt["candidates"]] == ["evidence", "picnic"]
                and b"synthetic:opaque" not in r.raw_json(prompt), "ranker received ineligible data or source reference")
        return "LOCAL_ABSTAINED", "NO_RELEVANT_RETURNED", (), True

    simulated, _ = ranking.evaluate(published_corpus, want, seeds, arcs, "recent", None, ranker=inspect)
    require(simulated[0]["local"]["status"] == "LOCAL_ABSTAINED" and simulated[0]["local"]["items"] == [],
            "explicit abstention must remain empty")

    result = {"schema": "og.memory-optional-local-ranking.local-observation/v1",
              "candidates_each_arm": disabled["candidate_ids"], "control_exact_old_topical": True,
              "invalid_rank_shapes_refused": len(invalid), "model_verified": False,
              "disabled_technical_state_not_scored": True, "scoring_cards_omit_source_ref_scope_and_reserved": True,
              "mandatory_lane_touched": False, "messages_sent": 0}

    if selected_model is not None:
        require(os.environ.get("OG_OPTIONAL_RANKING_ISOLATED") == "1", "use isolated launcher for actual model evidence")
        port = int(os.environ["OG_LOCAL_RANK_PORT"])
        selected = {"name": selected_model, "sha256": ranking.MODELS[selected_model][0],
                    "port": port, "timeout_seconds": 75}
        refused = cli({**experiment, "model": {**selected, "sha256": "1" * 64}}, expect="REFUSED", code=2)
        require(not refused["consumers"], "unpinned model produced candidate output")
        live = cli({**experiment, "model": selected})["consumers"][0]
        require(live["candidate_ids"] == disabled["candidate_ids"] and live["heuristic"] == disabled["heuristic"],
                "model option changed candidates or ranker control")
        require(live["model_verified"] and live["local"]["status"] == "LOCAL_RANKED"
                and live["local"]["ranked_ids"] == ["evidence"], "isolated local model did not produce expected smoke rank")
        require(live["local"]["bytes"] == len(r.raw_json(live["local"]["items"])) <= 128
                and live["metrics"]["local"]["true_positives"] == 1, "actual model output exceeded feed caps")
        result.update(model_verified=True, model=selected_model, model_sha256=selected["sha256"],
                      actual_local_output_ids=live["local"]["ranked_ids"], wrong_digest_refused=True,
                      runtime_version=ranking.VERSION, external_socket_probe_kernel_denied=True)

    return result


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--actual-model", choices=ranking.MODELS)
    a = p.parse_args()
    with tempfile.TemporaryDirectory(prefix="og-ranking-verify-") as root:
        print(json.dumps(scenario(Path(root).resolve(), a.actual_model), sort_keys=True, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
