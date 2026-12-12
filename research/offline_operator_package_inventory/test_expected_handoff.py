import io
import json
from hashlib import sha256
from pathlib import Path
import subprocess
import sys
import unittest

from .expected_handoff import artifact_bytes, main, verify_artifact
from .fixture_manifest import manifest_bytes


def hexdigest(raw):
    return sha256(raw).hexdigest()


class ExpectedHandoffTests(unittest.TestCase):
    def setUp(self):
        self.raw = artifact_bytes()
        self.value = json.loads(self.raw)
        self.pin = hexdigest(self.raw)

    def test_canonical_expected_side_and_manifest_preserved(self):
        self.assertEqual(self.raw, artifact_bytes())
        self.assertEqual("expected_only_not_observed", self.value["classification"])
        self.assertEqual(json.loads(manifest_bytes()), self.value["purpose_manifest"])
        self.assertEqual(hexdigest(manifest_bytes()), self.value["purpose_manifest_sha256"])
        self.assertNotIn(b'"packet":', self.raw)
        self.assertNotIn(b'"argv":', self.raw)

    def test_complete_is_c3_and_lag_retains_c3_with_c4_writer_only(self):
        complete, lag = self.value["expected_comparisons"]
        healthy_cut, lag_cut = [lane["cuts"][2] for lane in self.value["purpose_manifest"]["lanes"]]
        self.assertEqual(complete["writer_cut"], complete["published_cut"])
        self.assertEqual(healthy_cut["head_sha256"], complete["published_cut"]["head_sha256"])
        self.assertEqual(healthy_cut["receipt_sha256"], complete["current_receipt_pins"]["receipt_sha256"])
        self.assertEqual("PUBLICATION_LAG", lag["reply_tag"])
        self.assertEqual(8, lag["writer_cut"]["seq"])
        self.assertEqual(6, lag["published_cut"]["seq"])
        self.assertIsNone(lag["current_receipt_pins"])
        self.assertEqual(lag_cut["full_packet_sha256"], lag["retained_archive_receipt_pins"]["full_packet_sha256"])

    def test_wrong_self_furnished_digest_and_noncanonical_bytes_do_not_validate(self):
        variants = [self.raw + b"\n", self.raw[:-1], self.raw.replace(b"not_observed", b"observed")]
        for variant in variants:
            self.assertFalse(verify_artifact(variant, hexdigest(variant)))
        self.assertFalse(verify_artifact(self.raw, self.pin.upper()))
        self.assertFalse(verify_artifact(self.raw, "0" * 64))
        self.assertFalse(verify_artifact(bytearray(self.raw), self.pin))
        self.assertTrue(verify_artifact(self.raw, self.pin))

    def test_cli_uses_bounded_read_and_stays_silent_on_failure(self):
        out = io.BytesIO()
        src = io.BytesIO(self.raw + b" " * 100_000)
        self.assertEqual(2, main(["verify", self.pin], src, out))
        self.assertEqual(len(self.raw) + 1, src.tell())
        self.assertEqual(b"", out.getvalue())
        self.assertEqual(2, main(["verify"], io.BytesIO(), out))

    def test_exact_module_entry_emit_and_detached_consumer(self):
        cwd = Path(__file__).resolve().parents[2]
        command = (sys.executable, "-B", "-m",
                   "research.offline_operator_package_inventory.expected_handoff")
        emitted = subprocess.run((*command, "emit"), cwd=cwd, capture_output=True)
        self.assertEqual((0, self.raw, b""), (emitted.returncode, emitted.stdout, emitted.stderr))
        for pin, expected in ((self.pin, 0), ("0" * 64, 2)):
            checked = subprocess.run((*command, "verify", pin), cwd=cwd, input=emitted.stdout,
                                     capture_output=True)
            self.assertEqual((expected, b"", b""), (checked.returncode, checked.stdout, checked.stderr))
