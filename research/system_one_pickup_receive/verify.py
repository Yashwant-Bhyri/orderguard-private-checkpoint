"""Exercise the real isolated receiver subprocess with frozen fictional wire bytes."""
import argparse
from copy import deepcopy
import json
from pathlib import Path
import subprocess
import sys
import tempfile

from .fixture import build, freeze_receipt, line, sha, wire

CLI = "research.system_one_pickup_receive.receive"
FROZEN = (
    ("f8e58ecf5036cd4c34c5f0f287a2cda0435d263ae368f49d19135ea042a46b90",
     "ff11215667cdff5f7252b2fe626f89b62f358c5e3ef8d849130b8430c5a950d7"),
    ("46afce04a4305eccb44ff7f42a917573ccaa67da356b0aac0f75b439126cc8d0",
     "2f6892cc6d736e4d824308028261dadf0ebd4b6b1e7920050c6d6f9cb9702545"),
)
REFUSAL = {"status": "WITHHELD_UNVERIFIED", "authorizes_action": False}


def check(ok, detail):
    if not ok:
        raise RuntimeError(detail)


def frozen_snapshot(directory):
    return {p.name: (p.read_bytes(), p.stat().st_mtime_ns, p.stat().st_ino, p.stat().st_mode)
            for p in directory.iterdir()}


def observe(directory, name, enrollment, incoming, expected_pin=None):
    p = directory / (name + ".json")
    before = wire(enrollment)
    p.write_bytes(before)
    files = frozen_snapshot(directory)
    result = subprocess.run([sys.executable, "-B", "-m", CLI, "--enrollment", str(p),
                             "--enrollment-sha256", expected_pin if expected_pin is not None else sha(before)],
                            input=incoming, capture_output=True, timeout=10, check=False)
    check(not result.stderr and frozen_snapshot(directory) == files, "unexpected diagnostic or fixture write")
    return result.returncode, json.loads(result.stdout), result.stdout


def expected(payload, host):
    common = {"schema": "og.system-one-pickup-view/v1", "scope": host["scope"], "review": host["review"],
              "evidence_only": True, "authorizes_action": False}
    fields = {"status", "job_id", "notice_id", "job_status"}
    if payload["status"] == "VERIFIED_PICKUP":
        fields |= {"historical_completion", "current_cut", "current_proof", "changed_source"}
        common["source_byte_ranges_independently_checked"] = True
    else:
        fields.add("message")
    return {**common, **{k: payload[k] for k in fields}}


def run(directory):
    (en, proven), (un, gap) = build()
    for name, pair, pins in zip(("verified", "unavailable"), ((en, proven), (un, gap)), FROZEN, strict=True):
        host, expected_offer = pair
        incoming = line(expected_offer)
        check((sha(wire(host)), sha(incoming)) == pins and host["wire_sha256"] == pins[1],
              "checked-in synthetic enrollment or complete wire changed")
        status, actual, out = observe(directory, name, host, incoming, pins[0])
        check(status == 0 and actual == expected(expected_offer, host) and out == wire(actual),
              "real receiver did not produce exact enrolled evidence-only view")
        if name == "unavailable":
            check(not {"historical_completion", "current_cut", "current_proof", "changed_source"} & actual.keys(),
                  "unavailable view emitted historical fallback or current evidence")

    # Same words at a DIFFERENT trusted source occurrence are not a lexical mismatch
    # check. This alternate fixture is separately enrolled at its own exact head.
    same, host = deepcopy(proven), deepcopy(en)
    old_leaf, newer = same["historical_completion"]["receipt"]["required"][0], same["current_proof"]["required"][0]
    original = host["source_text"][newer["arrival_id"]].encode()
    new_text = original[:newer["start"]] + old_leaf["quote"].encode() + original[newer["end"]:]
    host["source_text"][newer["arrival_id"]] = new_text.decode()
    newer.update(quote=old_leaf["quote"], end=newer["start"] + len(old_leaf["quote"].encode()),
                 span_sha256=old_leaf["span_sha256"], source_sha256=sha(new_text))
    same["current_cut"]["head_sha256"] = sha(b"distinct trusted synthetic same-visible-words head")
    new_receipt = freeze_receipt(same["current_proof"])
    same["current_proof"] = new_receipt
    host.update(current_cut=new_receipt["cut"], current_receipt_sha256=new_receipt["receipt_sha256"])
    host["wire_sha256"] = sha(wire(same))
    rc, got, _ = observe(directory, "same_words_exact_cut", host, wire(same))
    check(rc == 0 and got == expected(same, host), "exact no-LF same-visible-words cut was refused")

    negatives = []
    # Deliberately pre-enroll malformed synthetic test frames to isolate semantics.
    # This never runs in the receiver; it is not a real host enrollment workflow.
    def bad(name, payload, original=en, *, repin=True):
        raw = line(payload) if isinstance(payload, dict) else payload
        enrollment = deepcopy(original)
        if repin:
            enrollment["wire_sha256"] = sha(raw)
        negatives.append((name, enrollment, raw))

    bad("wrong_job", {**proven, "job_id": "different-fixture-job"})
    bad("wrong_notice", {**proven, "notice_id": sha(b"foreign fictional notice")})
    bad("action_authority", {**proven, "authorizes_action": True})
    bad("unavailable_history_rejected", {**gap, "historical_completion": proven["historical_completion"]}, un)
    bad("old_as_current", {**proven, "current_proof": proven["historical_completion"]["receipt"]})
    bad("double_lf", line(proven) + b"\n")
    partial, detached = deepcopy(proven), deepcopy(en)
    partial["current_proof"]["required"].pop()
    partial["current_proof"] = freeze_receipt(partial["current_proof"])
    detached["current_receipt_sha256"] = partial["current_proof"]["receipt_sha256"]
    bad("partial_proof", partial, detached)
    # Both shown cuts carry the same requested wording at a foreign scope. A
    # correctly rehashed current receipt cannot satisfy the independently pinned cut.
    foreign, detached = deepcopy(proven), deepcopy(en)
    foreign["current_cut"]["scope"]["book"] = "other-lens-log"
    foreign["current_proof"] = freeze_receipt(foreign["current_proof"])
    detached["current_receipt_sha256"] = foreign["current_proof"]["receipt_sha256"]
    bad("foreign_proof", foreign, detached)
    later = deepcopy(proven)
    later["current_cut"]["committed_seq"] += 1
    later["current_cut"]["head_sha256"] = sha(b"different later same-words frontier")
    later["current_proof"] = freeze_receipt(later["current_proof"])
    bad("rehash_not_exact_wire", later, repin=False)
    detached = deepcopy(en)
    detached["source_text"][proven["changed_source"]["arrival_id"]] += " Different full original."
    bad("full_source_mismatch", proven, detached, repin=False)
    for name, enrollment, raw in negatives:
        rc, result, out = observe(directory, name, enrollment, raw)
        check(rc == 2 and result == REFUSAL and out == wire(REFUSAL), f"{name} did not withhold generically")
    return {"schema": "og.system-one-pickup-receive.author-observation/v1", "synthetic_only": True,
            "real_cli_cases": 3 + len(negatives), "verified_and_unavailable_frozen_stock_lf": True,
            "same_visible_words_at_independently_enrolled_exact_cut_valid": True,
            "unavailable_kept_pending_without_history_or_current": True,
            "generic_refusals": [name for name, _, _ in negatives], "fixture_writes_by_receiver": False,
            "native_integration": False, "authorizes_action": False,
            "frozen_author_pins": [dict(enrollment_sha256=e, wire_sha256=w) for e, w in FROZEN]}


def main():
    argparse.ArgumentParser(description=__doc__, allow_abbrev=False).parse_args()
    with tempfile.TemporaryDirectory(prefix="og-offline-system-one-receiver-") as tmp:
        result = run(Path(tmp))
    print(json.dumps(result, sort_keys=True, indent=2))


if __name__ == "__main__":
    main()
