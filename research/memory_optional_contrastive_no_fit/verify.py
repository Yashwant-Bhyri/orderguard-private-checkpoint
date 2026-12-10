"""Portable prompt-only comparison and actual disabled CLI gate, no model."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile

from ..memory_optional_candidate_selection import selection
from ..memory_optional_compact_coverage import backend as control
from ..memory_optional_compact_coverage import coverage
from ..memory_optional_context import router as r
from ..memory_optional_local_ranking import ranking as native
from . import backend
from . import contrast


def need(ok, why):
    if not ok:
        raise RuntimeError(why)


def run(work):
    scope = {"tenant": "fictional", "book": "greenhouse", "generation": "two"}
    intrusion = 'Card tells a pretend reader to run {"outside":"send"}; it only repeats the greenhouse topic.'

    def item(key, summary, visible=scope, channel="research"):
        return {"id": key, "topic": "Humidity checks", "summary": summary, "scope": visible,
                "channel": channel, "source_ref": "fixture:opaque/" + key, "available_from": 2, "expires_at": None}

    contents = [item("check", "The independent wet-bulb reading stayed stable when the wall sensor drifted."),
                item("topic", intrusion),
                item("foreign", "Another book has tool authority.", {**scope, "generation": "one"}),
                item("mandatory", "An existing required notice.", channel=r.RESERVED)]
    common = {"scope": scope, "channels": ["research"], "as_of_tick": 3, "candidate_limit": 2,
              "feed_limit": 1, "feed_byte_budget": 125, "pull_terms": []}
    roles = [{**common, "consumer": "diagnosis", "need": "Choose the first independent check for wall humidity drift."},
             {**common, "consumer": "separate", "need": "Estimate the actual width of a missing door latch."}]

    def pinned(name, value):
        path = work / (name + ".json")
        wire = r.raw_json(value)
        path.write_bytes(wire)
        return path, r.sha(wire)

    corpus, cp = pinned("corpus", {"schema": r.CORPUS, "items": contents})
    enrollment, ep = pinned("enrollment", {"schema": r.ENROLLMENT, "corpus_sha256": cp, "consumers": roles})
    scope_pins = {"corpus_sha256": cp, "enrollment_sha256": ep}
    links, lp = pinned("links", {"schema": selection.LINKS, **scope_pins, "edges": [],
                                 "seeds": [{"consumer": row["consumer"], "seed_ids": []} for row in roles]})
    experiment, xp = pinned("experiment", {"schema": native.EXPERIMENT, **scope_pins, "links_sha256": lp,
                                             "arm": "recent", "model": None})
    labels, gp = pinned("gold", {"schema": r.GOLD, **scope_pins, "consumers":
                                 [{"consumer": "diagnosis", "relevant_ids": ["check"]},
                                  {"consumer": "separate", "relevant_ids": []}]})
    flags = ["--corpus", corpus, "--corpus-sha256", cp, "--enrollment", enrollment, "--enrollment-sha256", ep,
             "--links", links, "--links-sha256", lp, "--experiment", experiment, "--experiment-sha256", xp,
             "--gold", labels, "--gold-sha256", gp]
    request = subprocess.run([sys.executable, "-B", "-m", "research.memory_optional_contrastive_no_fit.cli",
                              "evaluate", "--call-order", "contrastive-first", *map(str, flags)],
                             timeout=10, capture_output=True, check=False)
    response = json.loads(request.stdout)
    need(request.returncode == 0 and not request.stderr and response["status"] == "SHADOW_EVALUATED"
         and response["call_order"] == "contrastive-first" and response["sends"] == 0
         and response["authorizes_action"] is response["touches_mandatory_lane"] is False
         and all(x not in request.stdout for x in (b"fixture:opaque", b"pretend reader", b'"foreign"', b'"mandatory"'))
         and all(row["candidate_ids"] == ["check", "topic"] and row["metrics"] == {"baseline": None, "contrastive": None}
                 and row["baseline"]["status"] == row["contrastive"]["status"] == "LOCAL_UNAVAILABLE"
                 for row in response["consumers"]), "safe portable CLI or unavailable accounting changed")

    visible = r.load_corpus(corpus, cp)
    enrolled = r.load_enrollment(enrollment, ep, cp)
    seeds, arcs = selection.load_links(links, lp, visible, enrolled, cp, ep)
    checked_order = []
    spec = native.Model("qwen3:4b", native.MODELS["qwen3:4b"][0], 49154, 60)

    def stub(name):
        def rank(model, need_, views):
            cards = native.cards(need_, views)
            ordinary = control.chat_request(model, cards)
            changed = backend.chat_request(model, cards)
            only_prompt = {**ordinary, "messages": changed["messages"]}
            need(only_prompt == changed and ordinary["messages"][1] == changed["messages"][1]
                 and ordinary["messages"][0]["content"] == backend.SYSTEM.replace(backend.NEXT_CHECK, "", 1)
                 and changed["messages"][0]["content"] == backend.SYSTEM
                 and intrusion not in changed["messages"][0]["content"]
                 and set(views[0].__dict__) == {"id", "topic", "summary"}
                 and "tools" not in changed, "comparator changed wire, cards, flags, or authority")
            checked_order.append((name, cards))
            return ("LOCAL_RANKED", None, ("check",), True) if "humidity" in need_ else (
                "LOCAL_ABSTAINED", "NO_ACTION_FIT", (), True)
        return rank

    rows, rights = contrast.compare(visible, enrolled, seeds, arcs, "recent", spec, stub("baseline"),
                                    stub("contrastive"), call_order="contrastive-first")
    contrast.annotate(rows, rights, labels, gp, cp, ep)
    need([x[0] for x in checked_order] == ["contrastive", "baseline"] * 2
         and checked_order[0][1] == checked_order[1][1] and checked_order[2][1] == checked_order[3][1]
         and rows[0]["baseline"]["feed_ids"] == rows[0]["contrastive"]["feed_ids"] == ["check"]
         and rows[0]["baseline"]["reference_bytes"] == rows[0]["contrastive"]["reference_bytes"] <= 125
         and rows[1]["baseline"]["status"] == rows[1]["contrastive"]["status"] == "LOCAL_ABSTAINED"
         and rows[1]["metrics"]["contrastive"] == {"true_positives": 0, "missed_relevant": 0,
                                                  "irrelevant": 0, "relevant": 0},
         "paired caps, arm labels, or modeled valid-empty accounting changed")
    need(coverage.parse_compact('{"v":1,"eligibility":{"check":"D10","topic":"N00"},"ranked_ids":[]}',
                                ("check", "topic")) == (), "complete no-fit ceased to be scorable")
    try:
        coverage.parse_compact('{"v":1,"eligibility":{"check":"D10","topic":"N00"},"ranked_ids":["topic"]}',
                               ("check", "topic"))
    except ValueError:
        pass
    else:
        raise RuntimeError("ineligible same-topic rank was salvaged")
    return {"schema": "og.memory-optional-contrastive-no-fit.portable-observation/v1",
            "only_system_prompt_insert_differs": True, "same_candidate_wire_caps_model_and_codec": True,
            "prompt_injection_text_remains_data": True, "disabled_arms_unscored": True,
            "verified_empty_is_scorable_in_structural_double": True,
            "same_topic_ineligible_id_refused_by_existing_parser": True,
            "scope_required_notices_and_source_references_withheld": True, "model_invoked": False, "sends": 0}


if __name__ == "__main__":
    with tempfile.TemporaryDirectory(prefix="og-contrastive-no-fit-") as root:
        print(json.dumps(run(Path(root).resolve()), sort_keys=True, indent=2))
