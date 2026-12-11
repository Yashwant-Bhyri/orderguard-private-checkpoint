import hashlib
from pathlib import Path
import tempfile
import unittest

from research.offline_operator_host.preflight import OPENCODE_PIN, disposition, executable_digest


class HostPreflightTests(unittest.TestCase):
    def test_present_does_not_authorize_execution(self):
        decision = disposition("darwin", (3, 11), True, True, OPENCODE_PIN)
        self.assertEqual(decision["status"], "PREREQUISITES_PRESENT")
        self.assertFalse(decision["execution_authorized"])

    def test_wrong_host_and_old_python(self):
        decision = disposition("linux", (3, 10), False, False, None)
        self.assertEqual(decision["missing"], [
            "MACOS_REQUIRED", "PYTHON_311_REQUIRED", "SANDBOX_EXEC_REQUIRED",
            "MCP_PACKAGE_REQUIRED", "OPENCODE_PIN_REQUIRED",
        ])

    def test_wrong_digest_does_not_echo(self):
        decision = disposition("darwin", (3, 13), True, True, "fictional/private/path")
        self.assertEqual(decision["missing"], ["OPENCODE_PIN_MISMATCH"])
        self.assertNotIn("fictional", repr(decision))

    def test_inert_file_is_read_only_and_not_executed(self):
        payload = b"fictional executable bytes, not a program"
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "inert"
            self.assertIsNone(executable_digest(path))
            path.write_bytes(payload)
            path.chmod(0o600)
            self.assertIsNone(executable_digest(path))
            path.chmod(0o700)
            before = path.stat()
            self.assertEqual(executable_digest(path), hashlib.sha256(payload).hexdigest())
            self.assertEqual(path.stat().st_mtime_ns, before.st_mtime_ns)
            self.assertEqual(path.read_bytes(), payload)
