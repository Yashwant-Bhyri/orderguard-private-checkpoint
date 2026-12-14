"""Exercise the actual user-facing Memory CLI with a committed local WAL writer."""

from contextlib import closing
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

import test_mcp_current_evidence as frontier_fixture


class EvidenceBriefingTest(unittest.TestCase):
    def cli(self, env, *args):
        return subprocess.run([sys.executable, "-B", "-m", "orderguard_memory.evidence_briefing", *args],
                              cwd=frontier_fixture.ROOT, env={**env, "PYTHONIOENCODING": "utf-8"},
                              text=True, encoding="utf-8", capture_output=True, timeout=10, check=False)

    def quote(self, result, original, rev, head):
        raw = original.encode()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stderr, "")
        self.assertIn(f"Sampled writer frontier: {head['through']} (SHA-256 {head['source_head']})", result.stdout)
        self.assertIn(f"Source: {rev} field body bytes [0, {len(raw)})", result.stdout)
        self.assertIn(f"Span SHA-256: {hashlib.sha256(raw).hexdigest()}", result.stdout)
        rendered, = (line.removeprefix("Quote: ") for line in result.stdout.splitlines() if line.startswith("Quote: "))
        self.assertEqual(json.loads(rendered), original)
        return rendered

    def test_committed_writer_gap_withholds_previous_quote_then_rebriefs(self):
        args = ("--claim", frontier_fixture.KEY, "--valid-at", "12")
        with tempfile.TemporaryDirectory() as temp:
            fixture = frontier_fixture.Fixture(Path(temp))
            with closing(fixture.writer.db):
                self.assertEqual(fixture.writer.db.execute("PRAGMA journal_mode=WAL").fetchone(), ("wal",))
                env = fixture.environment()
                self.quote(self.cli(env, *args), frontier_fixture.OLD, "r1", fixture.initial)
                fixture.advance_writer()  # Real committed append; manifest intentionally still points to r1.
                self.assertTrue(fixture.writer_path.with_name("writer.sqlite-wal").is_file())
                seq, digest = fixture.writer.db.execute("SELECT n,hash FROM log ORDER BY n DESC LIMIT 1").fetchone()
                gap = self.cli(env, *args)
                self.assertEqual(gap.returncode, 5)
                self.assertEqual(gap.stdout, "")
                self.assertIn("Evidence unavailable: PUBLICATION_LAG", gap.stderr)
                self.assertIn(f"Sampled writer frontier: {seq} (SHA-256 {digest})", gap.stderr)
                self.assertNotIn("Quote:", gap.stderr)
                self.assertNotIn(frontier_fixture.OLD, gap.stderr)
                self.assertNotIn(frontier_fixture.NEW, gap.stderr)
                corrected = fixture.publish("corrected")
                final = self.cli(env, *args)
                self.quote(final, frontier_fixture.NEW, "r2", corrected)
                self.assertNotIn(frontier_fixture.OLD, final.stdout)

    def test_untrusted_control_and_bidi_quote_is_reversible_but_not_raw(self):
        # OSC, ESC, C1, CR/LF, backspace, bidi, line/paragraph separators, backslash
        # and an astral format tag; ordinary Unicode remains legible.
        quote = '北 "7" \\ Ω \x1b]0;fake-title\x07\x9b2J\r\n\b\u202e\u061c\u200f\u2028\u2029\U000e0001'
        with tempfile.TemporaryDirectory() as temp, patch.object(frontier_fixture, "OLD", quote):
            fixture = frontier_fixture.Fixture(Path(temp))
            with closing(fixture.writer.db):
                result = self.cli(fixture.environment(), "--claim", frontier_fixture.KEY, "--valid-at", "12")
                display = self.quote(result, quote, "r1", fixture.initial)
                self.assertIn("北", display)
                self.assertIn("Ω", display)
                self.assertIn(r"\u202e", display)
                self.assertIn(r"\u009b", display)
                for control in "\x1b\x07\x9b\r\b\u202e\u061c\u200f\u2028\u2029\U000e0001":
                    self.assertNotIn(control, result.stdout)

    def test_malformed_argv_never_echoes_terminal_controls(self):
        base = {"PYTHONPATH": str(frontier_fixture.ROOT / "python")}
        valid = ("--claim", frontier_fixture.KEY, "--valid-at", "12")
        hostile = "\x1b]0;DO-NOT-ECHO\x07\u202e"
        for args in ((*valid, "--unknown" + hostile), (*valid, hostile),
                     ("--claim", frontier_fixture.KEY, "--valid-at", hostile),
                     ("--claim", hostile, "--valid-at", "12")):
            with self.subTest(args=args):
                result = self.cli(base, *args)
                self.assertEqual(result.returncode, 2)
                self.assertEqual(result.stdout, "")
                self.assertEqual(result.stderr, "Invalid arguments. Use --help for usage.\n")

    def test_missing_evidence_bad_input_and_missing_enrollment_are_distinct(self):
        arg = ("--claim", frontier_fixture.KEY, "--valid-at", "12")
        base = {"PYTHONPATH": str(frontier_fixture.ROOT / "python")}
        missing_enrollment = self.cli(base, *arg)
        self.assertEqual(missing_enrollment.returncode, 3)
        self.assertEqual(missing_enrollment.stdout, "")
        self.assertIn("ENROLLMENT_UNAVAILABLE", missing_enrollment.stderr)
        self.assertIn("Sampled writer frontier: unavailable", missing_enrollment.stderr)
        for invalid in (("--claim", "with a space", "--valid-at", "12"),
                        ("--claim", frontier_fixture.KEY, "--valid-at", str(2**63)),
                        (*arg, "--known-cut", "2")):
            with self.subTest(invalid=invalid):
                result = self.cli(base, *invalid)
                self.assertEqual(result.returncode, 2)
                self.assertEqual(result.stdout, "")
                self.assertNotIn("Quote:", result.stderr)
        with tempfile.TemporaryDirectory() as temp:
            fixture = frontier_fixture.Fixture(Path(temp))
            with closing(fixture.writer.db):
                result = self.cli(fixture.environment(), "--claim", "unknown-claim", "--valid-at", "12")
                self.assertEqual(result.returncode, 4)
                self.assertEqual(result.stdout, "")
                self.assertIn("MISSING_EVIDENCE", result.stderr)
                self.assertIn("Sampled writer frontier: 2", result.stderr)
                self.assertNotIn("Quote:", result.stderr)


if __name__ == "__main__":
    unittest.main()
