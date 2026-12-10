"""One frozen synthetic candidate-rescue workflow through both real CLIs."""
from pathlib import Path
import json
import subprocess
import sys
import tempfile

from ..memory_optional_context import router as r
from . import selection as s


def require(test, why):
    if not test:
        raise RuntimeError(why)


def scenario(work):
    east = {"tenant": "fictional", "book": "expedition", "generation": "two"}
    other = {**east, "generation": "one"}

    def item(id_, tick, topic, summary, *, scope=east, channel="research", expires=None):
        return {"id": id_, "scope": scope, "channel": channel, "topic": topic, "summary": summary,
                "source_ref": "fixture:optional/" + id_, "available_from": tick, "expires_at": expires}

    corpus = [
        item("decision-anchor", 25, "Current field review", "Expedition briefing cards."),
        item("recent-proof", 24, "Source evidence", "The current compaction rule should preserve provenance."),
        item("new-noise", 23, "Lunch schedule", "Dining hall opens at noon."),
        item("near-fringe", 22, "Trail maps", "Trail volunteers should bring pencils."),
        item("ambiguous", 20, "Compaction evidence", "Ambiguous old link should not qualify."),
        item("expired", 19, "Compaction evidence", "Old expired material should not qualify.", expires=25),
        item("foreign-lookalike", 18, "Compaction evidence", "Foreign generation contains unrelated policy.", scope=other),
        item("transitive-only", 17, "Compaction evidence", "No transitive closure should qualify this."),
        item("foreign-anchor-only", 16, "Compaction evidence", "Valid local row but linked only from a foreign anchor."),
        item("deep-precedent", 4, "Citation through conversation compression", "Preserve provenance through a checkpoint."),
        item("required-event", 3, "Compaction evidence", "Reserved required event.", channel=r.RESERVED),
        item("older-linked", 2, "Archive discovery", "A separate archived field note."),
    ]

    def write(name, obj):
        path = work / name
        wire = r.raw_json(obj)
        path.write_bytes(wire)
        return path, r.sha(wire)

    c_path, c_pin = write("corpus.json", {"schema": r.CORPUS, "items": corpus})
    common = {"scope": east, "channels": ["research"], "as_of_tick": 25, "candidate_limit": 4,
              "feed_limit": 2, "feed_byte_budget": 160, "need": "Preserve evidence through compaction",
              "pull_terms": ["compaction"]}
    specs = [{**common, "consumer": "reviewer"}, {**common, "consumer": "unanchored"}]
    e_path, e_pin = write("enrollment.json", {"schema": r.ENROLLMENT, "corpus_sha256": c_pin, "consumers": specs})
    pins = {"corpus_sha256": c_pin, "enrollment_sha256": e_pin}
    gold = {"schema": r.GOLD, **pins,
            "consumers": [{"consumer": x["consumer"], "relevant_ids": ["recent-proof", "deep-precedent"]}
                          for x in specs]}
    g_path, g_pin = write("gold.json", gold)
    links = {"schema": s.LINKS, **pins,
             "seeds": [{"consumer": "reviewer", "seed_ids": ["decision-anchor", "foreign-lookalike"]},
                       {"consumer": "unanchored", "seed_ids": []}],
             "edges": [{"source_id": src, "target_id": dst, "relation": rel} for src, dst, rel in (
                 ("decision-anchor", "ambiguous", "ambiguous"),
                 ("decision-anchor", "ambiguous", "decision-precedent"),
                 ("decision-anchor", "expired", "source-precedent"),
                 ("decision-anchor", "foreign-lookalike", "source-precedent"),
                 ("decision-anchor", "deep-precedent", "source-precedent"),
                 ("decision-anchor", "required-event", "decision-precedent"),
                 ("decision-anchor", "older-linked", "decision-precedent"),
                 ("deep-precedent", "transitive-only", "source-precedent"),
                 ("foreign-lookalike", "foreign-anchor-only", "source-precedent"),
             )]}
    l_path, l_pin = write("links.json", links)

    def run(module, args, code, status):
        result = subprocess.run([sys.executable, "-B", "-m", module, *map(str, args)], timeout=5,
                                capture_output=True, check=False)
        require(result.returncode == code and not result.stderr, "candidate selection CLI failed")
        value = json.loads(result.stdout)
        require(value["status"] == status and value["suggestions_only"] is True
                and value["authorizes_action"] is value["touches_mandatory_lane"] is False
                and value["sends"] == 0, "unexpected status, authority or write claims")
        require(not any(lookalike in result.stdout for lookalike in
                        (b'"foreign-lookalike"', b'"expired"', b'"required-event"', b'"foreign-anchor-only"',
                         b'"transitive-only"', b'"ambiguous"')), "excluded candidate leaked")
        return value

    args = ["--corpus", c_path, "--corpus-sha256", c_pin, "--enrollment", e_path, "--enrollment-sha256", e_pin]
    labels = ["--gold", g_path, "--gold-sha256", g_pin]
    base = run("research.memory_optional_context.cli", ["evaluate", *args, *labels], 0, "SHADOW_EVALUATED")
    module = "research.memory_optional_candidate_selection.cli"
    exact = [*args, "--links", l_path, "--links-sha256", l_pin]
    eval_ = run(module, ["evaluate", *exact, *labels], 0, "SHADOW_EVALUATED")
    probe = run(module, ["route", *exact], 0, "SHADOW_ROUTED")
    rejected = run(module, ["route", *exact[:-1], "8" * 64], 2, "REFUSED")
    require(rejected["consumers"] == [], "unapproved links emitted partial suggestions")
    for index, current in enumerate(eval_["consumers"]):
        expected = base["consumers"][index]
        arm = current["arms"]
        require(arm["recent"]["routes"] == expected["routes"] and arm["recent"]["metrics"] == expected["metrics"],
                "recency control was not exact prior baseline")
        for name, one in arm.items():
            require(one["candidate_count"] == len(one["candidate_ids"]) == 4
                    and len(set(one["candidate_ids"])) == 4, "candidate cap changed between arms")
            for feed in one["routes"].values():
                require(feed["bytes"] == len(r.raw_json(feed["items"])) <= 160 and len(feed["items"]) <= 2,
                        "reference budgets changed between arms")
            require({**probe["consumers"][index]["arms"][name]} ==
                    {k: v for k, v in one.items() if k not in ("candidate_metrics", "metrics")},
                    "labels influenced selection or ranking")
    normal, enhanced = (eval_["consumers"][0]["arms"][key] for key in ("recent", "linked"))
    require(normal["candidate_ids"] == ["decision-anchor", "recent-proof", "new-noise", "near-fringe"]
            and enhanced["historical_ids"] == ["deep-precedent"]
            and enhanced["candidate_ids"] == ["decision-anchor", "recent-proof", "new-noise", "deep-precedent"],
            "fixed quota, anchor, ambiguity or typed precedent control diverged")
    require(normal["candidate_metrics"]["true_positives"] == 1
            and enhanced["candidate_metrics"]["true_positives"] == 2
            and enhanced["metrics"]["topical"]["true_positives"] == 2,
            "compared arms did not preserve distinct candidate and feed relevance")
    require(eval_["consumers"][1]["arms"]["recent"] == eval_["consumers"][1]["arms"]["linked"],
            "unanchored role changed the production reference")
    return {"schema": "og.memory-optional-candidate-selection.local-observation/v1",
            "candidate_true_positives_recent_linked": [normal["candidate_metrics"]["true_positives"],
                                                       enhanced["candidate_metrics"]["true_positives"]],
            "topical_feed_true_positives_recent_linked": [normal["metrics"]["topical"]["true_positives"],
                                                          enhanced["metrics"]["topical"]["true_positives"]],
            "per_arm_candidate_cap": 4, "per_arm_reference_cap": 2, "per_arm_reference_byte_cap": 160,
            "old_precedents_added": enhanced["historical_ids"], "required_expired_ambiguous_and_foreign_excluded": True,
            "untrusted_or_indirect_anchor_cannot_add_candidates": True, "unanchored_role_exactly_unchanged": True,
            "legacy_recency_arm_exact": True, "gold_never_altered_selection": True, "no_messages_sent": True}


if __name__ == "__main__":
    with tempfile.TemporaryDirectory(prefix="og-optional-candidate-selection-") as root:
        print(json.dumps(scenario(Path(root).resolve()), sort_keys=True, indent=2))
