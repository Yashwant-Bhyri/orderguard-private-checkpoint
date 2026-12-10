"""Verify aggregate-only refusal telemetry against fresh frozen protocol cases."""
import argparse
import asyncio
from collections import Counter
import copy
import json
from pathlib import Path
import tempfile

from ..memory_optional_compact_coverage import coverage
from ..memory_optional_context import router
from ..memory_optional_context_journey import runner as prior
from . import fixture

MODULE = "research.memory_optional_refusal_telemetry.cli"
SCHEMA = "og.memory-optional-refusal-telemetry.result/v1"
KINDS = {"ranked": "VALID_RANKED", "empty": "VALID_EMPTY", "unavailable": "OPERATIONAL_UNAVAILABLE",
         "native_refused": "REFUSED_NATIVE", "schema": "REFUSED_SCHEMA", "version": "REFUSED_VERSION",
         "coverage": "REFUSED_COVERAGE", "rank": "REFUSED_RANK"}
ZERO = dict.fromkeys(KINDS.values(), 0)
TOTALS = ZERO | {"VALID_RANKED": 2, "VALID_EMPTY": 2, "OPERATIONAL_UNAVAILABLE": 1, "REFUSED_NATIVE": 1,
                 "REFUSED_SCHEMA": 5, "REFUSED_VERSION": 2, "REFUSED_COVERAGE": 3, "REFUSED_RANK": 4}
PINS = {
    "corpus": "de0b5b5939ab6c9439ba0d4462201880b8ffc1674c787d9d9424c7f32345e4a5",
    "enrollment": "f427303fcbbe85ac01542d8fc9aae77e43b3488a972e0847fc1213cbd4bded09",
    "links": "50adb75212fceb80c3d4bde1181eb3e78e9b7df2eb24def56022f6740da3b198",
    "experiment": "4558ffe799d515c8b0351bed5b3e3804f1ea13176dae25dbfcf7f2ca6387bc1b",
}
ATTEMPTS = "dd745dea807cba4a123a0c330f322392e40afa5a75c0dc9295dc1a1aadc7b083"
ORACLE = "d12012e359b653825b51d9e725c8d7425978a31e3786c164887d9ae8cdde6240"
wire, sha, need = prior.wire, prior.sha, prior.need


def pack():
    c, e, l, _ = PINS.values()
    payloads = {"corpus": fixture.corpus(), "enrollment": fixture.enrollment(c),
                "links": fixture.links(c, e), "experiment": fixture.experiment(c, e, l)}
    cases = fixture.frozen()
    need(all(sha(wire(payloads[k])) == pin for k, pin in PINS.items())
         and sha(wire(cases)) == ORACLE and sha(wire(fixture.attempts(PINS, cases))) == ATTEMPTS,
         "independently frozen fixture or oracle changed")
    cfg = payloads["enrollment"]["consumers"][0]
    eligible = tuple(x["id"] for x in prior.eligible(payloads["corpus"], cfg)[:cfg["candidate_limit"]])
    need(eligible == fixture.IDS and all(eligible == case["ids"] for case in cases),
         "scope/time membership differs from fixture's parser inputs")
    totals = ZERO | Counter(KINDS[case["failure_family"] or case["kind"]] for case in cases)
    lengths = {len(c["content"].encode("utf-8")) for c in cases if c["content"] is not None}
    need(len(lengths) == 15 and totals == TOTALS, "byte classes or frozen class totals changed")
    return payloads, cases


def pin_input(folder, name, obj):
    path = folder / (name + ".json")
    raw = wire(obj)
    with path.open("xb") as fd:
        fd.write(raw)
    return ["--" + name, str(path), "--" + name + "-sha256", sha(raw)]


def expect(raw, status, counts):
    need(0 < len(raw) <= 2048, "aggregate telemetry outside response bound")
    # These invented canaries cover content, references, identifiers and scope.
    secrets = (*fixture.MARKERS, *fixture.IDS, fixture.OTHER, *fixture.SOURCES, fixture.CONSUMER)
    need(all(item.encode() not in raw for item in secrets), "a fixture canary escaped into telemetry")
    result = json.loads(raw, object_pairs_hook=router._pairs)
    need(result == {"schema": SCHEMA, "status": status, "counts": counts},
         "telemetry type, aggregate class, or exact output keys changed")
    if counts is not None:
        need(all(type(v) is int and v >= 0 for v in result["counts"].values()), "counts are not integer totals")
    return result


async def invoke(work, argv, counts, case):
    expected_status, expected_exit = ("REFUSED", 2) if counts is None else ("REPORTED", 0)
    async with prior.required.child(work, ["-m", MODULE, "report", *argv], write=False) as proc:
        out, err = await asyncio.wait_for(proc.communicate(), 12)
        need(proc.returncode == expected_exit and not err, f"{case}: incorrect return or stderr emitted")
        try:
            return expect(out, expected_status, counts)
        except (RuntimeError, ValueError, KeyError, TypeError):
            raise RuntimeError(f"{case}: telemetry did not match frozen redacted expectation") from None


def baseline(cases):
    counts = Counter()
    for entry in cases:
        if entry["content"] is None:
            continue
        try:
            ranked = coverage.parse_compact(entry["content"], entry["ids"])
        except ValueError:
            need(entry["kind"] == "refused", "old parser unexpectedly refused " + entry["case"])
            counts["refused"] += 1
        else:
            need(entry["kind"] in {"ranked", "empty"} and ranked == entry["expected_ranked"],
                 "old parser accepted or reordered unexpectedly for " + entry["case"])
            counts[entry["kind"]] += 1
    need(counts == {"ranked": 2, "empty": 2, "refused": 14}, "old strict parser changed")
    return dict(counts)


async def portable(work):
    (work / "home").mkdir()
    payloads, cases = pack()
    old = baseline(cases)
    flags = [opt for name, doc in payloads.items() for opt in pin_input(work, name, doc)]
    attempts_dir = work / "attempts"
    attempts_dir.mkdir()

    async def try_sidecar(name, sidecar, expected, *, bad_pin=False):
        folder = attempts_dir / name
        folder.mkdir()
        options = pin_input(folder, "attempts", sidecar)
        if bad_pin:
            options[-1] = "0" * 64
        return await invoke(work, [*flags, *options], expected, name)

    for entry in cases:
        label = KINDS[entry["failure_family"] or entry["kind"]]
        await try_sidecar(entry["case"], fixture.attempts(PINS, [entry]), ZERO | {label: 1})
    # Native telemetry caps a request at twelve consumers and accepts exactly
    # one attempt per consumer. Rewrap frozen cases into two ten-consumer
    # cohorts without touching the response bytes, meanings, or eligible IDs.
    totals = Counter(ZERO)
    exact_receipts = []
    cfg = payloads["enrollment"]["consumers"][0]
    for index, batch in enumerate((cases[:10], cases[10:]), 1):
        folder = work / f"cohort-{index}"
        folder.mkdir()
        names = [fixture.CONSUMER + f"-{index}-{i:02}" for i in range(len(batch))]
        enrollment = payloads["enrollment"] | {"consumers": [cfg | {"consumer": name} for name in names]}
        c, e = PINS["corpus"], sha(wire(enrollment))
        links = payloads["links"] | {"enrollment_sha256": e,
                                    "seeds": [{"consumer": name, "seed_ids": []} for name in names]}
        l = sha(wire(links))
        experiment = fixture.experiment(c, e, l)
        pins = {"corpus": c, "enrollment": e, "links": l, "experiment": sha(wire(experiment))}
        need(all(tuple(x["id"] for x in prior.eligible(payloads["corpus"], row)[:row["candidate_limit"]])
                 == fixture.IDS for row in enrollment["consumers"]), "aggregate wrapper altered lawful pool")
        cohort_opts = [opt for key, value in {"corpus": payloads["corpus"], "enrollment": enrollment,
                                                     "links": links, "experiment": experiment}.items()
                       for opt in pin_input(folder, key, value)]
        one_each = fixture.attempts(pins, batch)
        for row, name in zip(one_each["attempts"], names):
            row["consumer"] = name
        expected = ZERO | Counter(KINDS[case["failure_family"] or case["kind"]] for case in batch)
        opts = pin_input(folder, "attempts", one_each)
        receipt = await invoke(work, [*cohort_opts, *opts], expected, "cohort")
        perm = folder / "permuted"
        perm.mkdir()
        flipped = one_each | {"attempts": list(reversed(one_each["attempts"]))}
        reversed_receipt = await invoke(work, [*cohort_opts, *pin_input(perm, "attempts", flipped)],
                                        expected, "reversed-cohort")
        need(receipt == reversed_receipt, "position leaked into aggregate telemetry")
        totals.update(receipt["counts"])
        exact_receipts.append(receipt)
    need(totals == TOTALS, "aggregated cohorts disagree with independently frozen totals")
    valid_single = fixture.attempts(PINS, cases[:1])
    tweaks = {
        "stale-input-binding": lambda w: w.update(experiment_sha256="1" * 64),
        "unenrolled-consumer": lambda w: w["attempts"][-1].update(consumer="not-a-subscriber"),
        "nonnull-native-state": lambda w: w["attempts"][-1].update(state="OPERATIONAL_UNAVAILABLE"),
        "null-on-reply": lambda w: w["attempts"][0].update(content=None),
        "spoofed-state": lambda w: w["attempts"][-1].update(state="RETURN_PRIVATE_PAYLOAD"),
        "extra-fields": lambda w: w["attempts"][0].update(private_label=fixture.MARKERS[0]),
    }
    negatives = ["wrong-attempt-pin"]
    await try_sidecar(negatives[0], valid_single, None, bad_pin=True)
    large = fixture.attempts(PINS, cases)
    await try_sidecar("too-many-attempts", large, None)
    negatives.append("too-many-attempts")
    repeat = fixture.attempts(PINS, cases[:2])
    await try_sidecar("duplicate-consumer-attempt", repeat, None)
    negatives.append("duplicate-consumer-attempt")
    for name, amend in tweaks.items():
        candidate = copy.deepcopy(valid_single)
        amend(candidate)
        await try_sidecar(name, candidate, None)
        negatives.append(name)
    return {"schema": "og.memory-optional-refusal-telemetry.journey/v1", "synthetic_only": True,
            "transport_cases": 2, "reply_cases": 18, "distinct_response_byte_lengths": 15,
            "portable_actual_cli_calls": len(cases) + 4 + len(negatives),
            "all_fixed_class_cases_matched": True, "permutation_same_aggregate": True,
            "legacy_parser_exact": old, "negative_envelopes_refused": negatives,
            "cohort_receipts": exact_receipts, "summed_cohort_counts": dict(totals),
            "diagnostic_only": True, "inference_ran": False, "sends": 0}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("portable",))
    parser.parse_args()
    with tempfile.TemporaryDirectory(prefix="og-refusal-journey-") as temp:
        result = asyncio.run(portable(Path(temp).resolve()))
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
