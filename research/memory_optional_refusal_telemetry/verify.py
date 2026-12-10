"""Exercise the aggregate telemetry CLI and compare against the pinned parser."""
import copy
import json
from pathlib import Path
import subprocess
import sys
import tempfile

from ..memory_optional_candidate_selection import selection
from ..memory_optional_compact_coverage import coverage
from ..memory_optional_context import router as r
from ..memory_optional_local_ranking import ranking as native
from . import telemetry as t


def check(ok, message):
    if not ok:
        raise RuntimeError(message)


def reply(version, codes, ranked):
    return r.raw_json({"v": version, "eligibility": codes, "ranked_ids": ranked}).decode()


def parser_parity():
    checked = 0
    for code in (*coverage.CODES, "other-secret", None):
        for ranked in ([], ["one"], ["two"], ["one", "one"], "one"):
            content = reply(1, {"one": code}, ranked)
            try:
                parsed = coverage.parse_compact(content, ("one",))
            except t.PARSE_FAILURE:
                expected = None
            else:
                expected = "VALID_RANKED" if parsed else "VALID_EMPTY"
            actual = t.classify_reply(content, ("one",))
            check(actual in t.CLASSES
                  and (actual == expected if expected else actual.startswith("REFUSED_")), "parser acceptance changed")
            checked += 1
    check(t.classify_reply('{"v":1,"v":1,"eligibility":{"one":"N00"},"ranked_ids":[]}', ("one",))
          == "REFUSED_SCHEMA" and t.classify_reply("\ud800", ("one",)) == "REFUSED_SCHEMA",
          "ambiguous and unencodable wire must be schema refusals")
    return checked + 2


def run(work):
    cap = 185
    scope = {"tenant": "synthetic-redact-tenant", "book": "synthetic-redact-book",
             "generation": "synthetic-redact-generation"}
    names = ["synthetic-redact-card", "synthetic-redact-foreign", "synthetic-redact-required", "synthetic-redact-future"]
    first, foreign, required, future = names

    def item(name, *, bound=scope, channel="research", tick=1):
        return {"id": name, "scope": bound, "channel": channel, "topic": "synthetic-redact-topic",
                "summary": "synthetic-redact-summary", "source_ref": "fixture:synthetic-redact-source/" + name,
                "available_from": tick, "expires_at": None}

    data = [item(first), item(foreign, bound={**scope, "book": "other"}), item(required, channel=r.RESERVED),
            item(future, tick=8)]
    cases = [
        ("REPLY", reply(1, {first: "D11"}, [first])),
        ("REPLY", reply(1, {first: "N00"}, [])),
        ("OPERATIONAL_UNAVAILABLE", None),
        ("REPLY", "synthetic-redact-unstructured-output"),
        ("REPLY", reply(2, {first: "D11"}, [first])),
        ("REPLY", reply(1, {foreign: "D11"}, [foreign])),
        ("REPLY", reply(1, {first: "D11"}, [required])),
        ("NATIVE_REFUSED", None),
        ("REPLY", reply(1, {first: "invalid-sensitive-code"}, [])),
        ("REPLY", reply(1, {first: "N00", future: "T11"}, [future])),
        ("REPLY", reply(1, {first: "D11"}, [])),
    ]
    roles = [{"consumer": f"synthetic-redact-consumer-{i}", "scope": scope, "channels": ["research"],
              "need": "synthetic-redact-need", "pull_terms": [], "as_of_tick": 2,
              "candidate_limit": 2, "feed_limit": 1, "feed_byte_budget": cap} for i in range(len(cases))]

    def pinned(name, obj):
        path = work / f"{name}.json"
        payload = r.raw_json(obj)
        path.write_bytes(payload)
        return path, r.sha(payload)

    inputs = {}
    inputs["corpus"] = pinned("corpus", {"schema": r.CORPUS, "items": data})
    cp = inputs["corpus"][1]
    inputs["enrollment"] = pinned("enrollment", {"schema": r.ENROLLMENT, "corpus_sha256": cp, "consumers": roles})
    cohort = {"corpus_sha256": cp, "enrollment_sha256": inputs["enrollment"][1]}
    inputs["links"] = pinned("links", {"schema": selection.LINKS, **cohort, "edges": [],
                                      "seeds": [{"consumer": i["consumer"], "seed_ids": []} for i in roles]})
    exact = {**cohort, "links_sha256": inputs["links"][1]}
    manifest = {"schema": native.EXPERIMENT, **exact, "arm": "recent", "model": None}
    inputs["experiment"] = pinned("experiment", manifest)
    event_file = {"schema": t.ATTEMPTS, **exact, "experiment_sha256": inputs["experiment"][1],
                  "attempts": [dict(consumer=role["consumer"], state=state, content=content)
                               for role, (state, content) in zip(roles, cases, strict=True)]}
    inputs["attempts"] = pinned("attempts", event_file)

    def call(changed=None):
        argv = [arg for key, (path, digest) in {**inputs, **(changed or {})}.items()
                for arg in ("--" + key, str(path), "--" + key + "-sha256", digest)]
        return subprocess.run([sys.executable, "-B", "-m", "research.memory_optional_refusal_telemetry.cli",
                               "report", *argv], capture_output=True, check=False, timeout=10)

    observed = call()
    expected = dict(zip(t.CLASSES, (1, 1, 1, 2, 1, 2, 2, 1), strict=True))
    check(observed.returncode == 0 and not observed.stderr and json.loads(observed.stdout) == t.output(expected)
          and b"synthetic-redact" not in observed.stdout and b"invalid-sensitive-code" not in observed.stdout,
          "aggregate diagnosis or redaction incorrect")

    for_bad = [
        lambda o: o.update(experiment_sha256="0" * 64),
        lambda o: o["attempts"].append(dict(o["attempts"][0])),
        lambda o: o["attempts"].pop(),
        lambda o: o["attempts"][0].update(consumer="synthetic-redact-nonmember"),
        lambda o: o["attempts"][0].update(state="OPERATIONAL_UNAVAILABLE"),
    ]
    refused = []
    for i, make_bad in enumerate(for_bad):
        bad = copy.deepcopy(event_file)
        make_bad(bad)
        refused.append({"attempts": pinned(f"bad-{i}", bad)})
    refused.append({"attempts": (inputs["attempts"][0], "0" * 64)})
    refused.append({"experiment": pinned("enabled", {**manifest, "model": {
        "name": "qwen3:4b", "sha256": native.MODELS["qwen3:4b"][0], "port": 49154, "timeout_seconds": 60}})})
    for bad in refused:
        response = call(bad)
        check(response.returncode == 2 and not response.stderr and json.loads(response.stdout) == t.output(),
              "malformed envelope produced partial/sensitive telemetry")
    return {"schema": "og.memory-optional-refusal-telemetry.portable-observation/v1",
            "scoped_attempt_counts": expected, "parser_parity_checks": parser_parity(),
            "invalid_envelopes_refused": len(refused), "aggregate_only": True,
            "no_inference": True, "sends": 0}


if __name__ == "__main__":
    with tempfile.TemporaryDirectory(prefix="og-refusal-telemetry-") as root:
        print(json.dumps(run(Path(root).resolve()), sort_keys=True, indent=2))
