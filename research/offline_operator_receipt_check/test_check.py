import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from . import check


# New fictional inputs, not a rerun/reproduction of the accepted rehearsal.
GOLDEN = b'{"fixture":"synthetic"}\n'
DIGEST = hashlib.sha256(GOLDEN).hexdigest()
INVOCATION = "review-g17"

def encoded(record):
    return json.dumps(record, sort_keys=True, separators=(",", ":")).encode("ascii") + b"\n"


def record(**changes):
    return {
        "schema": check.SCHEMA, "subject_commit": check.SUBJECT_COMMIT,
        "subject_tree": check.SUBJECT_TREE, "command": list(check.COMMAND),
        "invocation_id": INVOCATION, "observer_id": "synthetic-reviewer", "observed_utc": "2020-08-24T13:22:16Z",
        "node": {"sha256": "a" * 64, "version": "v24.24.0"},
        "python": {"sha256": "b" * 64, "version": "3.12.16"},
        "exit_code": 0, "signal": None, "stderr_bytes": 0, "stdout_bytes": len(GOLDEN),
        "stdout_sha256": DIGEST, **changes,
    }


class Check(unittest.TestCase):
    def setUp(self):
        guard = patch.multiple(check, RECEIPT_BYTES=len(GOLDEN), RECEIPT_SHA256=DIGEST)
        guard.start()
        self.addCleanup(guard.stop)

    def admit(self, raw, *, digest=None, invocation=INVOCATION, golden=GOLDEN):
        return check.decide(golden, raw, digest or hashlib.sha256(raw).hexdigest(), invocation)

    def test_exact_golden_and_no_observation(self):
        self.assertEqual(check.decide(GOLDEN), "matches_fixture")
        for changed in (GOLDEN[:-1], GOLDEN[:-1] + b"\r\n", GOLDEN.replace(b"fixture", b"Fixture")):
            self.assertEqual(check.decide(changed), "unverified")

    def test_pinned_record(self):
        raw = encoded(record())
        self.assertEqual(self.admit(raw), "matches_pinned_observation")
        self.assertEqual(self.admit(raw, digest="c"*64), "unverified")
        self.assertEqual(self.admit(raw, invocation="review-g18"), "unverified")
        self.assertEqual(check.decide(GOLDEN, raw), "unverified")

    def test_wrong_bindings_are_denied_even_when_observer_bytes_match_pin(self):
        for change in ({
            "subject_commit": "0" * 40}, {"subject_tree": "0" * 40}, {"command": ["node", "other"]},
            {"stdout_bytes": len(GOLDEN) - 1}, {"stdout_sha256": "0" * 64},
            {"invocation_id": "review-g18"}, {"node": {"sha256": "a", "version": "v24.24.0"}},
            {"schema": "other"}, {"observer_id": "path/fragment"}, {"observed_utc": "2020-02-31T13:22:16Z"},
        ):
            with self.subTest(change=change):
                self.assertEqual(self.admit(encoded(record(**change))), "unverified")

    def test_non_normal_outcomes_and_boolean_counters(self):
        for change in ({"exit_code": 2}, {"signal": 15}, {"stderr_bytes": 1}, {"exit_code": False}, {"stderr_bytes": False}):
            with self.subTest(change=change):
                self.assertEqual(self.admit(encoded(record(**change))), "unverified")

    def test_canonical_strict_record(self):
        raw = encoded(record())
        for changed in (
            raw.rstrip(), raw + b"\n", b"\xEF\xBB\xBF" + raw,
            raw.replace(b'"exit_code":0,', b'"exit_code":0,"exit_code":0,'),
            raw.replace(b'"exit_code":0,', b'"exit_code":NaN,'),
            raw.replace(b'"exit_code":0,', b'"exit_code":0.0,'),
            b"{" + b" "*check.OBSERVATION_LIMIT + b"}\n", b"["*2000 + b"]"*2000,
        ):
            with self.subTest(changed=changed[:80]):
                self.assertEqual(self.admit(changed), "unverified")

    def test_machine_output_is_screened_for_missing_partial_and_nonregular_inputs(self):
        script = Path(check.__file__).resolve()
        with tempfile.TemporaryDirectory() as tmp:
            example = Path(tmp) / "fictional-input"
            example.write_bytes(GOLDEN)
            fifo = Path(tmp) / "fifo"
            check.os.mkfifo(fifo)
            for args in ([], [str(example)], [str(example), "--observation", str(example)], [str(fifo)],
                         ["--unknown", "private-path"], ["--help"],
                         [str(example), "--expected-invocation", INVOCATION],
                         [str(example), "--observation", str(example), "--observation", str(example),
                          "--expected-observation-sha256", "0"*64, "--expected-invocation", INVOCATION]):
                with self.subTest(args=args):
                    invocation = subprocess.run(
                        [sys.executable, "-B", str(script), *args],
                        capture_output=True, timeout=2, check=False,
                    )
                    self.assertEqual(invocation.returncode, 2)
                    self.assertEqual(invocation.stderr, b"")
                    self.assertEqual(invocation.stdout, b'{"verdict":"unverified"}\n')


if __name__ == "__main__":
    unittest.main()
