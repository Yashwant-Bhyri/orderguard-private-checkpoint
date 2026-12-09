"""Replay frozen expectations against producer archive and independently read receiver bytes."""
import base64
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile

from frozen import COMPACT, CURRENT, EXPECTED_IDS_NEW, EXPECTED_IDS_OLD, FRESH
from harness import HERE, Ledger, PIN

CASES = {"fresh": (FRESH, EXPECTED_IDS_OLD, 6),
         "compact": (COMPACT, EXPECTED_IDS_OLD, 6),
         "resumed": (COMPACT, EXPECTED_IDS_OLD, 6),
         "current": (CURRENT, EXPECTED_IDS_NEW, 8)}
MUTANTS = {"reordered": (6, "wire_ids"), "dropped": (6, "wire_ids"),
           "aliased": (6, "wire_ids"), "stale": (8, "wire_ids"),
           "pretransport_tap_trims": (6, "archive_vs_wire"), "posttransport_trims": (6, "archive_vs_wire"),
           "wrong_cut_label": (6, "metadata")}
SCOPE_ORACLE = {"book": "A", "tenant": "demo", "role": "review"}


def require(ok, why):
    if not ok: raise ValueError(why)


def sha(b): return hashlib.sha256(b).hexdigest()


def observed_ids(raw):
    # Independent decoder: retain order and duplicates, unlike a bag of text or set of refs.
    return tuple(line.split(b"\t")[1].decode("utf-8") for line in raw.splitlines() if b"\t" in line)


def inspect(c, folder, name, oracle):
    desired, expected_ids, cut = oracle
    packet = c.call("packet", packet=name)
    archived = base64.b64decode(packet["body_b64"], validate=True)
    actual = (folder / (name + ".wire")).read_bytes()
    state = c.call("status", packet=name)
    checks = {
        "archive_vs_wire": archived == actual,
        "archive_bytes": archived == desired, "wire_bytes": actual == desired,
        "archive_ids": observed_ids(archived) == expected_ids,
        "wire_ids": observed_ids(actual) == expected_ids,
        "metadata": (packet["cut"], packet["scope"], packet["boundary"], packet["recipient"], packet["packet"])
                    == (cut, SCOPE_ORACLE, "model_request", "local-synthetic-sink", name),
        "digest": sha(desired) == sha(actual) == sha(archived) == packet["digest"],
        "no_receipt_claim": state["status"] == "captured_only" and state["human_read"] is None,
    }
    return {"observed_sha256": sha(actual), "archived_sha256": sha(archived),
            "observed_bytes": len(actual), "evidence_ids": list(observed_ids(actual)),
            "issues": sorted(key for key, val in checks.items() if not val)}


def execute(folder, *args):
    subprocess.run([sys.executable, "-B", str(HERE / "harness.py"), str(folder), *args],
                   check=True, timeout=30)


def run():
    with tempfile.TemporaryDirectory() as temp:
        p = Path(temp)
        execute(p, "initial")
        with Ledger(p / "ledger.db") as c:
            early = {n: inspect(c, p, n, CASES[n]) for n in ("fresh", "compact")}
        require(all(not d["issues"] for d in early.values()), "pre-restart baseline failed")
        require(set(json.loads((p/"session.json").read_text())) == {"summary"}, "history not evicted")
        execute(p, "resume")
        for mutant in MUTANTS: execute(p, "mutant", mutant)
        crash = subprocess.run([sys.executable, "-B", str(HERE / "harness.py"), str(p),
                                "mutant", "exit_after_capture"], timeout=30)
        require(crash.returncode == 71, "simulated crash did not occur at requested boundary")
        # A new candidate process reopens the same SQLite file for independent replay.
        with Ledger(p / "ledger.db") as c:
            orphan = c.call("packet", packet="exit_after_capture")
            orphan_state = c.call("status", packet="exit_after_capture")
            require(base64.b64decode(orphan["body_b64"], validate=True) == COMPACT,
                    "orphan capture not durably archived")
            require(not (p/"exit_after_capture.wire").exists(), "sink unexpectedly ran")
            require(orphan_state["status"] == "captured_only" and orphan_state["human_read"] is None,
                    "orphan was incorrectly upgraded to delivery")
            final = {n: inspect(c, p, n, e) for n,e in CASES.items()}
            require(all(not d["issues"] for d in final.values()), final)
            require(all(early[n] == final[n] for n in early), "earlier archive changed")
            require((p/"compact.wire").read_bytes() == (p/"resumed.wire").read_bytes(),
                    "same-cut compacted request changed on resume")
            require((p/"fresh.wire").read_bytes() != (p/"compact.wire").read_bytes(),
                    "compaction control didn't change context bytes")
            killed = {}
            for mutant, (cut, discriminator) in MUTANTS.items():
                report = inspect(c, p, mutant, CASES["current" if cut == 8 else "compact"])
                require(discriminator in report["issues"], f"mutant survived: {mutant} {report}")
                killed[mutant] = report["issues"]
            for name, e in CASES.items():
                require(final[name] == inspect(c, p, name, e), f"post-mutant retest changed: {name}")
        return {"boundary": "local process stdin; not OpenCode/provider/model",
                "interrupted_after_archive_before_local_dispatch":
                    "archive present; receiver file absent; captured_only; human_read unknown",
                "candidate_sha256": PIN, "distinct_positive_packets": len(final),
                "negative_controls_detected": len(killed),
                "positive_archive_replay_and_retest": "pass",
                "packets":final, "negative_control_failures_as_expected":killed}


if __name__ == "__main__": print(json.dumps(run(), ensure_ascii=False, indent=2, sort_keys=True))
