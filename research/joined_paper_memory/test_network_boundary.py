"""A real connection control and fail-closed integration tests (loopback only)."""

import os
import socket
import subprocess
import sys
import unittest
from unittest.mock import patch

import network_boundary as gate


@unittest.skipUnless(sys.platform == "darwin", "requires macOS")
class NetworkTest(unittest.TestCase):
    def test_wrapped_payload_can_use_stdio_but_cannot_connect(self):
        self.assertTrue(gate._SANDBOX.is_file(), "macOS sandbox is required for this witness")
        with socket.socket() as server:
            server.bind(("127.0.0.1", 0))
            server.listen(1)
            port = str(server.getsockname()[1])
            # The actual launched payload is distinct from the preflight's control.
            payload = """
import errno, socket, sys
assert input() == 'fresh synthetic request'
try:
    with socket.create_connection(('127.0.0.1', int(sys.argv[1])), timeout=2):
        raise AssertionError('payload connected')
except OSError as exc:
    assert exc.errno in (errno.EACCES, errno.EPERM), exc
print('stdio request handled; fresh TCP blocked')
"""
            argv, witness = gate.verify_and_wrap([sys.executable, "-I", "-S", "-B", "-c", payload, port])
            result = subprocess.run(
                argv, input="fresh synthetic request\n", capture_output=True, text=True,
                env={"PATH": os.defpath}, close_fds=True, timeout=6, check=True,
            )
            self.assertEqual(result.stdout.strip(), "stdio request handled; fresh TCP blocked")
            self.assertEqual(result.stderr, "")
            self.assertEqual(witness["loopback_control"], "connected_and_observed")
            self.assertEqual(witness["confined_loopback_control"], "permission_denied_no_connection_observed")
            server.settimeout(0.1)
            with self.assertRaises(socket.timeout):
                server.accept()

    def test_ineffective_profile_cannot_earn_witness(self):
        # Real sandbox-exec with a broken profile gives a real unwanted connect.
        with patch.object(gate, "_PROFILE", "(version 1) (allow default)"):
            with self.assertRaisesRegex(gate.NetworkBoundaryError, "permission denial"):
                gate.verify_and_wrap([sys.executable])


class InvalidInvocationTest(unittest.TestCase):
    def test_missing_os_implementation_fails_closed(self):
        with patch.object(gate.sys, "platform", "not-darwin"):
            with self.assertRaisesRegex(gate.NetworkBoundaryError, "unavailable"):
                gate.verify_and_wrap([sys.executable])

    def test_relative_or_shell_command_is_not_accepted(self):
        for command in ("python3 -m orderguard_mcp", ["python3"], []):
            with self.subTest(command=command), self.assertRaises(gate.NetworkBoundaryError):
                gate.verify_and_wrap(command)


if __name__ == "__main__":
    unittest.main()
