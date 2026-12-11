"""Observe actual process stdout/exit using inert results, never the launcher."""
import json
import os
import subprocess
import sys
import unittest


def observed(card, *, preflight=False):
    code = """
import json
import sys
from unittest.mock import patch
from research.offline_operator_wire import runner
result = json.loads(sys.argv[1])
with patch.object(runner.sys, "platform", "darwin"), patch.object(runner.sys, "version_info", (3, 11)), patch.object(runner, "run", return_value=result) as stub:
    args = ["--plan", "/must-never-open", "--plan-sha256", "0" * 64,
            "--scratch-base", "/must-not-allocate", "--scratch-dev", "1", "--scratch-ino", "1"]
    if sys.argv[2] != "preflight":
        args.insert(0, "--offline-synthetic")
    rc = runner.main(args)
    assert stub.call_count == (0 if sys.argv[2] == "preflight" else 1)
    raise SystemExit(rc)
"""
    return subprocess.run(
        [sys.executable, "-B", "-c", code, json.dumps(card),
         "preflight" if preflight else "stub"],
        capture_output=True, timeout=10, check=False,
        env={**os.environ, "PYTHONIOENCODING": "ascii:strict"},
    )


class PublicStdoutTests(unittest.TestCase):
    def test_verified_and_unavailable_are_exact_utf8_even_on_ascii_stdout(self):
        for status in ("VERIFIED_PICKUP", "CURRENT_EVIDENCE_UNAVAILABLE"):
            with self.subTest(status=status):
                card = {"kind": "evidence", "headline": "Offline · Review", "status": status}
                result = observed(card)
                expected = (b'{"headline":"Offline \xc2\xb7 Review","kind":"evidence","status":"'
                            + status.encode("ascii") + b'"}\n')
                self.assertEqual((result.returncode, result.stdout, result.stderr), (0, expected, b""))

    def test_refused_cli_never_enters_stub_and_emits_one_fixed_failure(self):
        result = observed(None, preflight=True)
        self.assertEqual((result.returncode, result.stderr), (2, b""))
        self.assertEqual(result.stdout.count(b"\n"), 1)
        self.assertTrue(result.stdout.endswith(b"\n"))
        self.assertEqual(json.loads(result.stdout)["kind"], "launch_failure")
        self.assertNotIn(b"must-never-open", result.stdout)
