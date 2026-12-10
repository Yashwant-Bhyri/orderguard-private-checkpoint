"""Replay only the pinned author's narrow repair against the unchanged independent oracle."""
import argparse
import asyncio
from hashlib import sha256
import json
from pathlib import Path
import tempfile

from ..p3_review_job_state_journey import runner as prior

CANDIDATE = "78c083c08f4aa940146adf1a1ccf8bbc2429e81b"
PARENT = "fae6494a6060739bab952502fe0b76da95670df9"
FROZEN = {
    "p3_review_job_state/state.py": "c992f15319231184b096b0136689f02eadd5b74f1f287ee7b09d4905a3555d7e",
    "p3_review_job_state_journey/PREREGISTRATION.md": "9e2696cba88b6f9238903023fb47e671892a0cd3123f84000573932d51cfc1fb",
    "p3_review_job_state_journey/audit.py": "3dc3808bec466b042181bf7dc5a3dbb9b736a8d68f51c216f424cbb7d49bac4f",
    "p3_review_job_state_journey/runner.py": "a10d1afa1d491e4effda06559326e297cb6a977e411224857917456a9c302b5a",
    "p3_review_job_state_journey/observed.json": "5a2ac9e6159274d73a738cffc2e2777bf8a9002bccac45c52b7534ed148d063c",
}


def main():
    argparse.ArgumentParser(description=__doc__).parse_args()
    research = Path(__file__).resolve().parents[1]
    prior.need(all(sha256((research / rel).read_bytes()).hexdigest() == value for rel, value in FROZEN.items()),
               "expected exact repair source and unchanged independent fixture, audit and previous failure receipt")
    old = json.loads((research / "p3_review_job_state_journey/observed.json").read_bytes())
    prior.need(old["result"] == "ACCEPTANCE_MISMATCH" and old["mismatched_cases"] == ["c1_first", "c1_repeat"],
               "expected immutable independent comparison baseline")
    with tempfile.TemporaryDirectory(prefix="og-fern-job-repair-independent-") as folder:
        new = asyncio.run(prior.run(Path(folder).resolve()))
    print(json.dumps({"schema": "og.review-job.independent-repair-replay/v1", "repair_pin": CANDIDATE,
                      "repair_author_parent": PARENT, "exact_inputs_sha256": FROZEN,
                      "previous_failure_result": old["result"], "replay": new},
                     ensure_ascii=False, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
