"""Inert function tests only; never start a verifier CLI or a candidate module."""
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

# Load the authored verifier at an explicit trusted filename, not a candidate
# directory, and leave the candidate tree out of sys.path.
spec = importlib.util.spec_from_file_location("pinned_verifier_review_test", Path(__file__).with_name("verify.py"))
v = importlib.util.module_from_spec(spec)
spec.loader.exec_module(v)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def wire(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")


class InertTreeTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory(prefix="og-inert-preimport-", dir=Path("/tmp").resolve())
        self.addCleanup(temp.cleanup)
        self.home = Path(temp.name).resolve()
        self.root = self.home / "candidate"
        self.manifest = self.home / "external.json"
        self.marker = self.home / "candidate-executed"
        self.helper = self.root / "helpers" / "math.py"  # shadows a standard name if mistakenly imported
        self.sentinel = self.root / "sentinel.py"
        for folder in (self.root, self.root / "helpers", self.root / "empty"):
            folder.mkdir(mode=0o700)
        self.payload = f"open({str(self.marker)!r}, 'wb').close()\nraise RuntimeError('must not import')\n".encode()
        self.sentinel.write_bytes(self.payload)
        self.sentinel.chmod(0o600)
        self.helper.write_bytes(b"raise RuntimeError('untrusted helper was imported')\n")
        self.helper.chmod(0o640)
        entries = [dict(path=name, kind="directory", mode=0o700) for name in (".", "empty", "helpers")]
        for name, source, mode in (("helpers/math.py", self.helper, 0o640), ("sentinel.py", self.sentinel, 0o600)):
            raw = source.read_bytes()
            entries.append(dict(path=name, kind="file", mode=mode, size=len(raw), sha256=sha(raw)))
        self.record = {"schema": "og.offline-operator.package-tree/v1", "entries": entries}
        self.pin = self.seal(self.record)

    def seal(self, record):
        raw = wire(record)
        self.manifest.write_bytes(raw)
        return sha(raw)

    def verify(self):
        return v.verify(self.root, self.manifest, self.pin)

    def refuse(self):
        with self.assertRaises(v.Unverified):
            self.verify()
        self.assertFalse(self.marker.exists())

    def test_whole_tree_accepts_inert_files_including_empty_dir_without_import(self):
        expected = {"status": "PACKAGE_TREE_VERIFIED", "entries": 5, "directories": 3, "files": 2,
                    "file_bytes": len(self.payload) + len(self.helper.read_bytes())}
        original = {item: (item.stat().st_mtime_ns, item.read_bytes()) for item in (self.helper, self.sentinel)}
        self.assertEqual(self.verify(), expected)
        self.assertEqual(original, {item: (item.stat().st_mtime_ns, item.read_bytes()) for item in original})
        self.assertFalse(self.marker.exists())

    def test_bad_external_hash_precedes_manifest_interpretation_or_checked_root_open(self):
        self.pin = "0" * 64
        with patch.object(v, "interpret", side_effect=AssertionError("parsed unauthenticated manifest")), \
                patch.object(v, "verify_tree", side_effect=AssertionError("untrusted root opened")):
            self.refuse()

    def test_canonical_shape_duplicate_and_manifest_count_bounds_before_tree(self):
        correct = self.manifest.read_bytes()
        bad = (correct + b"\n", b'{"entries":[],"entries":[],"schema":"og.offline-operator.package-tree/v1"}',
               wire({**self.record, "unexpected": True}), wire({**self.record, "entries": self.record["entries"][::-1]}))
        with patch.object(v, "verify_tree", side_effect=AssertionError("untrusted root opened")):
            for raw in bad:
                self.manifest.write_bytes(raw)
                self.pin = sha(raw)
                self.refuse()
            self.pin = self.seal(self.record)
            with patch.object(v, "MAX_ENTRIES", 4):
                self.refuse()
            with patch.object(v, "MAX_MANIFEST_BYTES", len(correct) - 1):
                self.refuse()

    def test_malformed_relative_members_or_case_aliases_are_not_admitted(self):
        additions = ({"path": "helpers/../x", "kind": "directory", "mode": 0o700},
                     {"path": "/elsewhere", "kind": "directory", "mode": 0o700},
                     {"path": "HelperS", "kind": "directory", "mode": 0o700},
                     {"path": "missing/child", "kind": "directory", "mode": 0o700})
        with patch.object(v, "verify_tree", side_effect=AssertionError("invalid tree manifest accepted")):
            for extra in additions:
                self.pin = self.seal({**self.record, "entries": sorted(
                    [*self.record["entries"], extra], key=lambda e: e["path"])})
                self.refuse()

    def test_changed_helper_same_size_and_changed_directory_mode_refused(self):
        raw = self.helper.read_bytes()
        self.helper.write_bytes(b"x" + raw[1:])
        self.refuse()
        self.helper.write_bytes(raw)
        (self.root / "empty").chmod(0o755)
        self.refuse()
        (self.root / "empty").chmod(0o700)
        self.helper.chmod(0o600)
        self.refuse()
        self.helper.chmod(0o640)
        self.root.chmod(0o755)
        self.refuse()

    def test_extra_unmanifested_file_and_missing_empty_directory_refused(self):
        other = self.root / "helpers" / "__importable__.py"
        other.write_bytes(self.payload)
        self.refuse()
        other.unlink()
        (self.root / "empty").rmdir()
        self.refuse()

    def test_member_and_root_symlinks_and_alias_of_enrollment_rejected(self):
        empty = self.root / "empty"
        empty.rmdir()
        empty.symlink_to(self.root / "helpers", target_is_directory=True)
        self.refuse()
        empty.unlink()
        empty.mkdir(mode=0o700)
        outside = self.home / "outside"
        outside.write_bytes(self.payload)
        self.sentinel.unlink()
        self.sentinel.symlink_to(outside)
        self.refuse()
        self.sentinel.unlink()
        self.sentinel.write_bytes(self.payload)
        self.sentinel.chmod(0o600)
        real = self.root
        self.root = self.home / "alias"
        self.root.symlink_to(real, target_is_directory=True)
        self.refuse()
        self.root = real
        alternate_parent = self.home / "alias-parent"
        alternate_parent.symlink_to(self.home, target_is_directory=True)
        self.root = alternate_parent / real.name
        self.refuse()
        self.root = real
        actual = self.manifest
        self.manifest = self.home / "external-alias"
        self.manifest.symlink_to(actual)
        self.refuse()

    def test_hardlink_and_declared_fifo_rejected_without_reading_special_data(self):
        other = self.home / "unsealed-hardlink"
        os.link(self.helper, other)
        self.refuse()
        other.unlink()
        self.helper.unlink()
        os.mkfifo(self.helper, 0o640)
        self.refuse()

    def test_enrollment_cannot_live_in_untrusted_tree_or_use_ancestry_alias(self):
        actual = self.manifest.read_bytes()
        self.manifest = self.root / "incoming.json"
        self.manifest.write_bytes(actual)
        with patch.object(v, "read_sealed_manifest", side_effect=AssertionError("read root before external pin")):
            self.refuse()
        good = self.manifest
        self.manifest = self.home / "external.json"
        self.root = str(self.root.parent) + "/./" + self.root.name
        self.refuse()
        self.assertTrue(good.exists())


if __name__ == "__main__":
    unittest.main()
