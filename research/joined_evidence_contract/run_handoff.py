"""Run the synthetic, pinned Path 1 → Path 2 evidence handoff with no network."""
import argparse
from copy import deepcopy
from hashlib import sha256
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
MEMORY_PIN = "80679d7093396f7fce59cd3620a67a65b6cbbb63"
SYSTEM_ONE_BASE = "d833005f9c6023b04306499077a85bbc148d5200"
RUN = ["/usr/bin/sandbox-exec", "-p", "(version 1) (allow default) (deny network*)"]
SCOPE = "fictional/joined-evidence/paper-work"
CLAIM = "purpose/root"
KEYS = ["purpose/appendix", CLAIM]


def canonical(value):
    return json.dumps(value, sort_keys=True, ensure_ascii=False, separators=(",", ":"), allow_nan=False).encode()


def need(condition, reason):
    if not condition:
        raise RuntimeError(reason)


def run(memory_repo):
    need(sys.platform == "darwin" and Path(RUN[0]).is_file(), "NEED_NETWORK_DENIAL_SANDBOX")
    with tempfile.TemporaryDirectory(prefix="og-evidence-handoff-") as work:
        home = Path(work).resolve()
        env = {"HOME": str(home), "TMPDIR": str(home), "PATH": os.defpath, "PYTHONDONTWRITEBYTECODE": "1"}
        def command(args, data=None):
            return subprocess.run(RUN + args, input=data, cwd=home, env=env, capture_output=True,
                                  check=False, timeout=35)
        def produce(phase, mode):
            result = command([sys.executable, "-B", str(HERE / "test_memory_export.py"),
                              "--repo", str(memory_repo), "--phase", phase, mode])
            need(result.returncode == 0, "MEMORY_FIXTURE_FAILED_" + mode.removeprefix("--").replace("-", "_").upper())
            return result.stdout

        for git_args, expected in ((["rev-parse", "HEAD"], MEMORY_PIN.encode() + b"\n"),
                                   (["status", "--porcelain", "--untracked-files=all", "--", "python", "research/memory_architecture"], b"")):
            observed = command(["/usr/bin/git", "-C", str(memory_repo), *git_args])
            need(observed.returncode == 0 and observed.stdout == expected, "MEMORY_CHECKOUT_NOT_AT_REVIEWED_PIN")

        enrollment = home / "enrollment.json"
        def consume(raw, request, sources, expected_code=0):
            # In this research fixture the coordinator creates a separate
            # enrollment from its verified local producer stream. This is not
            # cryptographic owner or source authentication in a deployed system.
            enrollment.write_bytes(canonical({"request": request, "packet_sha256": sha256(raw).hexdigest(),
                                              "source_text": sources}))
            result = command([sys.executable, "-B", str(HERE / "system_one_read.py"),
                              "--enrollment", str(enrollment)], raw)
            need(result.returncode == expected_code, "UNEXPECTED_EVIDENCE_CONSUMER_RESULT")
            if expected_code:
                need(not result.stdout, "CONTRADICTED_PACKET_EMITTED_OUTPUT")
                return None
            value = json.loads(result.stdout)
            need(value["authorizes_action"] is False, "EVIDENCE_CANNOT_AUTHORIZE_ACTION")
            return value

        cases = {}
        for phase, cut, status in (("prior", 3, "RESOLVED"), ("lag", 5, "UNAVAILABLE"),
                                    ("corrected", 5, "RESOLVED")):
            # These coordinates are frozen here rather than adopted from the packet.
            expected = {"scope": SCOPE, "claim_key": CLAIM, "valid_at": 46,
                        "known_cut": cut, "required_keys": KEYS}
            require_fixture = json.loads(produce(phase, "--emit-request"))
            need(require_fixture == expected, "UNEXPECTED_FIXTURE_ENROLLMENT")
            sources = json.loads(produce(phase, "--emit-sources"))
            raw = produce(phase, "--emit-fixture")
            packet = json.loads(raw)
            need(packet["status"] == status and packet["request"] == expected
                 and raw == canonical(packet) and packet["authorizes_action"] is False, "PRODUCER_RESULT_MISMATCH")
            result = consume(raw, expected, sources)
            need(result["status"] == status, "CONSUMER_STATUS_MISMATCH")
            spans = packet["spans"]
            if status == "RESOLVED":
                need([span["key"] for span in spans] == KEYS, "DECLARED_CLOSURE_NOT_OBSERVED")
                for span in spans:
                    source = sources[span["source_id"]].encode("utf-8")
                    quote = source[span["start"]:span["end"]]
                    need(sha256(source).hexdigest() == span["source_sha256"]
                         and quote.decode("utf-8") == span["quote"]
                         and sha256(quote).hexdigest() == span["span_sha256"], "SOURCE_RANGE_MISMATCH")
                need(result["spans"] == spans and result["source_byte_ranges_independently_checked"] is True
                     and result["evidence_only"] is True, "EVIDENCE_NOT_DELIVERED_TO_LOCAL_CONSUMER")
            else:
                need(not spans and not result.get("spans") and not result.get("evidence"), "GAP_LEAKED_A_PARTIAL_PACKET")
            cases[phase] = {"request": expected, "status": status, "packet": packet, "sources": sources,
                            "raw": raw, "result": result, "spans": spans}

        old = cases["prior"]
        new = cases["corrected"]
        need(old["spans"] != new["spans"], "CORRECTION_DID_NOT_CHANGE_DECLARED_EVIDENCE")
        consume(old["raw"], new["request"], old["sources"], expected_code=2)
        narrower = deepcopy(new["packet"])
        narrower["request"]["required_keys"] = [CLAIM]
        narrower["spans"] = [span for span in narrower["spans"] if span["key"] == CLAIM]
        consume(canonical(narrower), new["request"], new["sources"], expected_code=2)
        omitted = deepcopy(new["packet"])
        omitted["spans"] = [span for span in omitted["spans"] if span["key"] == CLAIM]
        consume(canonical(omitted), new["request"], new["sources"], expected_code=2)
        return {"schema": "orderguard.joined-evidence-fixture/v1", "memory_pin": MEMORY_PIN,
                "system_one_base": SYSTEM_ONE_BASE,
                "phases": {name: {"status": case["status"], "declared_spans": len(case["spans"]),
                                  "canonical_wire_bytes": len(case["raw"]),
                                  "canonical_wire_sha256": sha256(case["raw"]).hexdigest()}
                           for name, case in cases.items()},
                "contradicted_packets_emitted_no_output": ["wrong_knowledge_cut", "same_cut_narrower_claim",
                                                            "truncated_declared_closure"],
                "authorizes_action": False, "product_default_changed": False,
                "proves_model_receipt": False, "independent_real_source_authentication": False}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--memory-repo", required=True, type=Path)
    args = parser.parse_args()
    try:
        print(json.dumps(run(args.memory_repo.resolve()), sort_keys=True, indent=2))
    except RuntimeError as exc:
        print(json.dumps({"status": "FIXTURE_FAILED", "reason": str(exc)}))
        raise SystemExit(1)
