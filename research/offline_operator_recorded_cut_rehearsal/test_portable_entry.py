"""Checks for the new capsule front door, not the recorded-cut adapter's prior suite."""

import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tarfile
import tempfile
import unittest

SOURCE = Path(__file__).resolve().parent
ENTRY = Path("research/offline_operator_recorded_cut_rehearsal/verify_and_run.mjs")
RECEIPT = "a7b3b6fbd7ccdf72825ce34ef5b2fd33b32a3e3a35505e1420281fc6ad34d210"
CAPSULE = "f162c8ca40c4c7067a0f3904822ae8a4b48ec8aba45c376e32aee519646a78e7"
NODE = shutil.which("node")


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


class PortableReceipt(unittest.TestCase):
    def setUp(self):
        self.scratch = tempfile.TemporaryDirectory()
        self.addCleanup(self.scratch.cleanup)
        self.temp = Path(self.scratch.name)
        self.package = self.temp / "pane.tar"
        self.root = self.temp / "extracted"
        self.root.mkdir()
        self.assertEqual(self.pack(self.package).returncode, 0)
        self.assertEqual(sha(self.package.read_bytes()), CAPSULE)
        with tarfile.open(self.package) as archive:
            for member in archive:
                path = Path(member.name)
                self.assertTrue(member.isfile() and not path.is_absolute() and ".." not in path.parts)
                full = self.root / path
                full.parent.mkdir(parents=True, exist_ok=True)
                with archive.extractfile(member) as source, full.open("xb") as output:
                    output.write(source.read())

    def pack(self, path):
        return subprocess.run([sys.executable, "-B", str(SOURCE / "pack.py"), str(path)], capture_output=True)

    def execute(self, *args):
        self.assertIsNotNone(NODE)
        return subprocess.run([NODE, str(ENTRY), *args], cwd=self.root,
                              env={"PATH": os.path.dirname(NODE)}, capture_output=True, timeout=10)

    def test_deterministic_only_pinned_regular_members(self):
        other = self.temp / "fresh.tar"
        self.assertEqual(self.pack(other).returncode, 0)
        self.assertEqual(self.package.read_bytes(), other.read_bytes())
        self.assertEqual(sha(other.read_bytes()), CAPSULE)
        with tarfile.open(other) as archive:
            names = archive.getnames()
            self.assertEqual(names, sorted(set(names)))
            self.assertEqual(len(names), 13)
            self.assertTrue(all(entry.isfile() for entry in archive))
        self.assertEqual(self.pack(other).returncode, 2)
        self.assertEqual(sha(other.read_bytes()), CAPSULE)

    def test_clean_extracted_entry_is_the_exact_screened_fixture_receipt(self):
        self.assertFalse((self.root / ".git").exists())
        result = self.execute()
        self.assertEqual((result.returncode, result.stderr), (0, b""))
        self.assertEqual(result.stdout.count(b"\n"), 1)
        self.assertEqual(sha(result.stdout), RECEIPT)
        data = json.loads(result.stdout)
        self.assertEqual(data["schema"], "orderguard.recorded-cut-rehearsal-receipt.v1")
        self.assertEqual(data["freshness"], "not_checked")
        self.assertEqual(data["recorded_cut"], {"headline_exact": True, "cut_and_literal_quotes_exact": True})
        self.assertEqual(data["lag"], {"displayed_rows": 1, "cut_or_proof_present": False})
        self.assertEqual(data["refused"], {"equal_cutoff_unchanged": True, "old_attempt_and_wrong_scope_withheld": True})
        for unreported in (b"Sequence 18", b"Leave <tag>", b"Verified at the recorded cut.", b"rc="):
            self.assertNotIn(unreported, result.stdout)

    def test_changed_package_member_or_argument_refuses_without_a_receipt(self):
        rejected = self.execute("extra")
        self.assertEqual((rejected.returncode, rejected.stdout), (2, b""))
        deployed = self.root / ENTRY.parent / "rehearse.mjs"
        deployed.write_bytes(deployed.read_bytes()[:-1])
        result = self.execute()
        self.assertEqual((result.returncode, result.stdout), (2, b""))
        self.assertEqual(result.stderr, b"OrderGuard recorded-cut synthetic rehearsal refused.\n")


if __name__ == "__main__":
    unittest.main()
