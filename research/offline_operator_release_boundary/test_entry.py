from hashlib import sha256
import os
from pathlib import Path
from subprocess import run
import sys
from tempfile import TemporaryDirectory
from time import monotonic
import unittest
from unittest.mock import patch

from . import entry


class BoundaryTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.public_source = Path(os.environ["ORDERGUARD_PUBLIC_EXPORT"])

    def test_exact_cli_delivers_only_independently_pinned_public_transcript(self):
        result = run([sys.executable, "-B", "-m", "research.offline_operator_release_boundary",
                      str(self.public_source)], capture_output=True, timeout=8)
        self.assertEqual(result.returncode, 0)
        self.assertEqual(result.stderr, b"")
        self.assertEqual(sha256(result.stdout).hexdigest(), entry._PUBLIC_SHA256)
        self.assertNotIn(b"private evidence handoff", result.stdout)
        self.assertNotIn(b"records reopened", result.stdout)

    def test_later_failure_or_earlier_wrong_bytes_never_emit_private_status(self):
        for replies, calls in (((b"untrusted private detail",), 1),
                               ((entry._PRIVATE_OUTPUT, b"truncated public"), 2),
                               ((entry._PRIVATE_OUTPUT, entry.Unavailable()), 2)):
            with self.subTest(calls=calls), patch.object(entry, "_invoke", side_effect=replies) as invoke:
                self.assertEqual(entry.run(self.public_source), entry.NEUTRAL)
                self.assertEqual(invoke.call_count, calls)

    def test_missing_or_mutated_source_fails_before_processes(self):
        with TemporaryDirectory() as workspace, patch.object(entry, "_invoke") as invoke:
            source = Path(workspace)
            for name, _ in entry.PUBLIC_FILES:
                staged = source / name
                staged.parent.mkdir(parents=True, exist_ok=True)
                staged.write_bytes((self.public_source / name).read_bytes())
            with (source / entry._PUBLIC_SCRIPT).open("ab") as changed:
                changed.write(b"\n")
            self.assertEqual(entry.run(source), entry.NEUTRAL)
            self.assertEqual(entry.run(source / "missing"), entry.NEUTRAL)
            invoke.assert_not_called()

    def test_real_process_refusal_bounds(self):
        with TemporaryDirectory() as directory:
            for script, budget in (
                ("import time; time.sleep(5)", 0.15),
                ("import sys; sys.stderr.write('never expose this')", 2),
                ("print('x'*8192)", 2),
                ("raise SystemExit(2)", 2),
            ):
                with self.subTest(script=script), self.assertRaises(entry.Unavailable):
                    entry._invoke([sys.executable, "-I", "-B", "-c", script],
                                  Path(directory), monotonic() + budget)
