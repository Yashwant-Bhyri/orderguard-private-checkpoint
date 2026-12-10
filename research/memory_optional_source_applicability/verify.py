"""Portable schema, admission and CLI checks. No local inference or provider calls."""
import copy
import json
from pathlib import Path
import subprocess
import sys
import tempfile

from ..memory_optional_candidate_selection import selection
from ..memory_optional_context import router as r
from ..memory_optional_contrastive_no_fit import contrast as previous
from ..memory_optional_local_ranking import ranking as native
from . import applicability as a

CLI = "research.memory_optional_source_applicability.cli"


def check(ok, why):
    if not ok:
        raise RuntimeError(why)


def run(work):
    scope = {"tenant": "fictional", "book": "theatre", "generation": "one"}

    def row(key, tick, *, bound=scope, channel="research", end=None):
        return {"id": key, "scope": bound, "channel": channel, "topic": "Notes " + key,
                "summary": "Fictional display controls for " + key,
                "source_ref": "fixture:private/" + key, "available_from": tick, "expires_at": end}

    items = [row("wrong-format", 7), row("same-format", 6), row("precedent", 5), row("untyped", 4),
             row("no-backfill", 3), row("foreign", 8, bound={**scope, "book": "other"}),
             row("required", 8, channel=r.RESERVED), row("future", 9), row("expired", 7, end=8)]
    common = {"scope": scope, "channels": ["research"], "as_of_tick": 8, "candidate_limit": 4,
              "feed_limit": 3, "feed_byte_budget": 185, "pull_terms": []}
    roles = [{**common, "consumer": "typed", "need": "Check caption line breaks."},
             {**common, "consumer": "empty", "candidate_limit": 1, "feed_limit": 1, "need": "Check caption scope."},
             {**common, "consumer": "not-enrolled", "need": "Inspect an unlabeled card."}]

    def pinned(name, value):
        path = work / (name + ".json")
        wire = r.raw_json(value)
        path.write_bytes(wire)
        return path, r.sha(wire)

    corpus, cp = pinned("corpus", {"schema": r.CORPUS, "items": items})
    enrollment, ep = pinned("enrollment", {"schema": r.ENROLLMENT, "corpus_sha256": cp, "consumers": roles})
    scope_pins = {"corpus_sha256": cp, "enrollment_sha256": ep}
    links, lp = pinned("links", {"schema": selection.LINKS, **scope_pins, "edges": [],
                                 "seeds": [{"consumer": role["consumer"], "seed_ids": []} for role in roles]})
    experiment, xp = pinned("experiment", {"schema": native.EXPERIMENT, **scope_pins,
                                             "links_sha256": lp, "arm": "recent", "model": None})
    labels, gp = pinned("gold", {"schema": r.GOLD, **scope_pins, "consumers":
                                 [{"consumer": "typed", "relevant_ids": ["same-format", "precedent"]},
                                  {"consumer": "empty", "relevant_ids": []},
                                  {"consumer": "not-enrolled", "relevant_ids": []}]})
    manifest = {"schema": a.ENROLLMENT, **scope_pins,
                "requests": [{"consumer": who, "dimension": "caption-format", "value": "srt"}
                             for who in ("typed", "empty")],
                "assertions": [{"id": key, "source_ref": "fixture:private/" + key, "dimension": dimension,
                                "value": value} for key, dimension, value in
                               (("wrong-format", "caption-format", "vtt"), ("same-format", "caption-format", "srt"),
                                ("precedent", "medium", "paper"), ("foreign", "caption-format", "vtt"))]}
    meta, mp = pinned("applicability", manifest)

    def command(mode, mp, use=meta):
        settings = dict(corpus=(corpus, cp), enrollment=(enrollment, ep), links=(links, lp),
                        experiment=(experiment, xp), applicability=(use, mp))
        if mode == "evaluate":
            settings["gold"] = labels, gp
        argv = [value for key, (path, digest) in settings.items()
                for value in ("--" + key, str(path), "--" + key + "-sha256", digest)]
        return subprocess.run([sys.executable, "-B", "-m", CLI, mode, "--call-order", "treatment-first", *argv],
                              timeout=10, capture_output=True, check=False)

    evaluated = command("evaluate", mp)
    routed = command("route", mp)
    result = json.loads(evaluated.stdout)
    result_routed = json.loads(routed.stdout)
    check(evaluated.returncode == routed.returncode == 0 and not evaluated.stderr and not routed.stderr
          and result["status"] == "SHADOW_EVALUATED" and result_routed["status"] == "SHADOW_ROUTED"
          and result["sends"] == 0 and result["touches_mandatory_lane"] is result["authorizes_action"] is False
          and result["call_order"] == "treatment-first", "safe portable CLI failed")
    check(all(row_["metrics"] == {"baseline": None, "treatment": None} for row_ in result["consumers"]),
          "disabled or empty was scored")
    check([{k: v for k, v in row_.items() if k != "metrics"} for row_ in result["consumers"]]
          == result_routed["consumers"], "gold influenced candidate routing")
    check(all(phrase not in evaluated.stdout for phrase in (b"fixture:private", b'"foreign"', b'"required"',
                                                               b'"future"', b'"expired"', b'"no-backfill"',
                                                               b'caption-format', b'"vtt"', b'"srt"')),
          "protected data escaped via output")

    actual_corpus = r.load_corpus(corpus, cp)
    actual_roles = r.load_enrollment(enrollment, ep, cp)
    seeds, arcs = selection.load_links(links, lp, actual_corpus, actual_roles, cp, ep)
    req, claims = a.load_applicability(meta, mp, actual_corpus, actual_roles, cp, ep)
    attempted = []

    def order(_, need, cards):
        attempted.append((need, tuple(card.id for card in cards)))
        check(all(set(vars(card)) == {"id", "topic", "summary"} for card in cards),
              "applicability metadata reached ranker")
        return "LOCAL_RANKED", None, tuple(card.id for card in cards), True

    outputs, visible = a.compare(actual_corpus, actual_roles, seeds, arcs, "recent", None, req, claims,
                                 order, call_order="treatment-first")
    calls = list(attempted)
    controls, _ = previous.compare(actual_corpus, actual_roles, seeds, arcs, "recent", None,
                                    baseline=order, contrastive=order)
    check(all(x["baseline"] == y["baseline"] for x, y in zip(outputs, controls, strict=True)),
          "baseline differs from unchanged compact control path")
    t, e, n = outputs
    check(t["applicability"] == {"wrong-format": a.MISMATCH, "same-format": a.MATCH, "precedent": a.UNKNOWN,
                                 "untyped": a.UNKNOWN}
          and t["treatment_candidate_ids"] == ["same-format", "precedent", "untyped"]
          and set(t["treatment"]["feed_ids"]) >= {"same-format", "precedent"}
          and e["treatment"]["status"] == "LOCAL_UNAVAILABLE" and not e["treatment_candidate_ids"]
          and set(n["applicability"].values()) == {a.UNKNOWN}
          and n["candidate_ids"] == n["treatment_candidate_ids"]
          and len(calls) == 5 and calls[0][1] == tuple(t["treatment_candidate_ids"])
          and calls[1][1] == tuple(t["candidate_ids"]) and calls[2][1] == ("wrong-format",)
          and set(visible["typed"]) - set(t["candidate_ids"]) == {"no-backfill"}, "wrong treatment or cap")
    check(all(row_[key]["reference_bytes"] <= 185 and len(row_[key]["feed_ids"]) <= 3
              for row_ in outputs for key in a.ARMS), "reference cap changed")

    def bad_rank(_, need, cards):
        return "LOCAL_RANKED", None, ("wrong-format",), True

    try:
        a.compare(actual_corpus, actual_roles, seeds, arcs, "recent", None, req, claims, bad_rank)
    except r.Refused:
        returned_excluded_refused = True
    else:
        raise RuntimeError("treatment recovered an omitted entry")

    corrupt = []
    for change in (
            lambda m: m.update(corpus_sha256="0" * 64),
            lambda m: m["assertions"][0].update(source_ref="fixture:private/other-revision"),
            lambda m: m["assertions"].append({**m["assertions"][0], "value": "other"}),
            lambda m: m["requests"].append({**m["requests"][0], "value": "other"}),
            lambda m: m["assertions"][0].update(id="required", source_ref="fixture:private/required"),
            lambda m: m["assertions"][0].update(authorizes_action=True)):
        test = copy.deepcopy(manifest)
        change(test)
        corrupt.append(pinned(f"corrupt-{len(corrupt)}", test))
    for path, actual_pin in [*corrupt, (meta, "0" * 64)]:
        refused = command("route", actual_pin, path)
        check(refused.returncode == 2 and not refused.stderr
              and json.loads(refused.stdout) == a.output("REFUSED"), "invalid metadata was admitted or leaked")
    return {"schema": "og.memory-optional-source-applicability.portable-observation/v1",
            "baseline_matches_previous_path": True, "verified_mismatch_removed_before_ranking": True,
            "verified_match_and_two_unknown_kinds_retained": True, "no_candidate_backfill": True,
            "disabled_and_empty_are_unscored": True, "rights_and_caps_unchanged": True,
            "metadata_and_source_refs_withheld_from_model_and_result": True, "refused_manifest_controls": 7,
            "treatment_excluded_rank_refused": returned_excluded_refused, "model_invoked": False, "sends": 0}


if __name__ == "__main__":
    with tempfile.TemporaryDirectory(prefix="og-source-applicability-") as root:
        print(json.dumps(run(Path(root).resolve()), sort_keys=True, indent=2))
