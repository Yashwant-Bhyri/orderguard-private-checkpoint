"""Exercise the unchanged receiver with four offline wire inputs; not a pickup replay."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
CLI = ROOT / "joined_evidence_contract/system_one_read.py"
RECEIPT = ROOT / "p3_review_job_pickup_journey/observed.json"
ALIAS = "actual_operator_output_alias_after_exact_match"

def pin(data):
    return hashlib.sha256(data).hexdigest()

def wire(obj):
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()

def main():
    raw = RECEIPT.read_bytes()
    assert pin(raw) == "cc0b42a28f7f30c97d2bf5f88335ec4415f6378929bca65d945806bbdab9af38"
    captured = json.loads(raw)["standalone_operator_cases"]
    known = captured["verified_exact_C3"][ALIAS]
    unavailable = captured["same_words_new_attested_C4"][ALIAS]
    assert known["job_status"] == unavailable["job_status"] == "pending"
    assert (known["job_id"], known["notice_id"]) == (unavailable["job_id"], unavailable["notice_id"])
    quote = "Depth: 8 mm"
    source = ("Proof: " + quote + ".").encode()
    evidence = quote.encode()
    request = {"scope": "fictional-depth-check", "claim_key": "depth", "valid_at": 12,
               "known_cut": 17, "required_keys": ["depth"]}
    valid = {"schema": "orderguard.joined-evidence/v1", "status": "RESOLVED",
             "request": request, "authorizes_action": False,
             "spans": [{"key": "depth", "revision": "r1", "source_id": "sheet",
                        "source_sha256": pin(source), "start": 7, "end": 7 + len(evidence),
                        "quote": quote, "span_sha256": pin(evidence)}]}
    results = {}
    with tempfile.TemporaryDirectory() as tmp:
        for name, payload in (("native_control", valid), ("pickup_capture_exact", known),
                              ("pickup_capture_unavailable", unavailable),
                              ("extracted_inner_proof", known["current_proof"])):
            # Exact digests here isolate the decoder check in this fixed fixture.
            # A real host cannot promote a sender-provided digest to trusted enrollment.
            expected = pin(wire(payload))
            enrollment = Path(tmp) / "expected.json"
            enrollment.write_bytes(wire({"request": request, "packet_sha256": expected,
                                         "source_text": {"sheet": source.decode()}}))
            p = subprocess.run([sys.executable, "-B", str(CLI), "--enrollment", str(enrollment)],
                               input=wire(payload), capture_output=True, timeout=10, check=False)
            if name == "native_control":
                view = json.loads(p.stdout)
                assert p.returncode == 0 and view["evidence_only"] is True
                assert view["authorizes_action"] is False and view["spans"] == valid["spans"]
                assert view["source_byte_ranges_independently_checked"] is True
            else:
                assert p.returncode == 2 and p.stdout == b""
            results[name] = {"status": p.returncode, "stdout_bytes": len(p.stdout),
                             "input_sha256": expected}
    print(json.dumps(results, sort_keys=True, indent=2))

if __name__ == "__main__":
    main()
