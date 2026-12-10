"""Fail-closed macOS network boundary for a fresh Memory subprocess.

The returned argv denies networking via the OS. Invoke directly with fresh
stdio pipes and closed fds; do not pass inherited sockets or broker data over
stdio. This profile is intentionally not a filesystem or ledger write boundary.
"""

import json
import os
import platform
import socket
import subprocess
import sys
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory

_SANDBOX = Path("/usr/bin/sandbox-exec")
_PROFILE = "(version 1) (allow default) (deny network*)"
_TIMEOUT = 6
_CONTROL = """
import errno
import socket
import sys

try:
    with socket.create_connection(('127.0.0.1', int(sys.argv[1])), timeout=2) as conn:
        conn.sendall(b'orderguard-boundary-control-v1')
except OSError as exc:
    if exc.errno not in (errno.EPERM, errno.EACCES):
        raise
    print('permission_denied')
else:
    print('connected')
"""
_SIGNAL = b"orderguard-boundary-control-v1"


class NetworkBoundaryError(RuntimeError):
    """Missing or unverified confinement: do not launch the consumer."""


def _sandbox_prefix():
    if sys.platform != "darwin" or not _SANDBOX.is_file() or not os.access(_SANDBOX, os.X_OK):
        raise NetworkBoundaryError("required macOS network sandbox unavailable")
    return [str(_SANDBOX), "-p", _PROFILE]


def _probe(command, *, cwd):
    # No ambient provider/proxy/user Python settings reach the control.
    try:
        result = subprocess.run(
            command, stdin=subprocess.DEVNULL, capture_output=True, cwd=cwd,
            env={"PATH": os.defpath, "LC_ALL": "C", "HOME": cwd},
            timeout=_TIMEOUT, close_fds=True, encoding="utf-8", check=False,
        )
    except (OSError, subprocess.SubprocessError) as exc:
        raise NetworkBoundaryError("could not execute network-boundary control") from exc
    if result.returncode or result.stderr:
        raise NetworkBoundaryError("network-boundary control did not complete cleanly")
    return result.stdout.strip()


def verify_and_wrap(memory_argv, *, python_executable=None):
    """Return (argv, scrubbed witness) only after positive and denied controls.

    The witness covers a fresh IPv4 TCP connection to a real listening fixture,
    not attempted operations of the future wrapped command, nor a count of the
    receiver's actual sends. Launch argv without a shell, with closed inherited
    descriptors and only fresh stdio pipes or /dev/null; the payload must not
    acquire sockets from another process over IPC.
    """
    if isinstance(memory_argv, (str, bytes)):
        raise NetworkBoundaryError("Memory command must be an argv sequence")
    command = [os.fspath(part) for part in memory_argv]
    if not command or not Path(command[0]).is_absolute():
        raise NetworkBoundaryError("Memory executable must be an absolute path")
    python = os.fspath(python_executable or sys.executable)
    if not Path(python).is_absolute():
        raise NetworkBoundaryError("control interpreter must be absolute")
    prefix = _sandbox_prefix()
    try:
        with TemporaryDirectory(prefix="og-offline-control-") as home, socket.socket() as listener:
            listener.bind(("127.0.0.1", 0))
            listener.listen(2)
            listener.settimeout(_TIMEOUT)
            control = [python, "-I", "-S", "-B", "-c", _CONTROL, str(listener.getsockname()[1])]
            if _probe(control, cwd=home) != "connected":
                raise NetworkBoundaryError("unconfined loopback control failed")
            with listener.accept()[0] as conn:
                conn.settimeout(_TIMEOUT)
                with conn.makefile("rb") as data:
                    if data.read(len(_SIGNAL) + 1) != _SIGNAL:
                        raise NetworkBoundaryError("unconfined listener did not observe control")
            if _probe(prefix + control, cwd=home) != "permission_denied":
                raise NetworkBoundaryError("confined control did not receive a permission denial")
            listener.settimeout(0.1)
            try:
                unexpected, _ = listener.accept()
            except socket.timeout:
                pass
            else:
                unexpected.close()
                raise NetworkBoundaryError("confined control reached the listener")
    except OSError as exc:
        raise NetworkBoundaryError("could not verify the controlled loopback listener") from exc
    witness = {
        "boundary": "macos-sandbox-exec-deny-network",
        "profile_sha256": sha256(_PROFILE.encode()).hexdigest(),
        "os_release": platform.release(),
        "loopback_control": "connected_and_observed",
        "confined_loopback_control": "permission_denied_no_connection_observed",
        "proof_limit": "new IPv4 TCP connection control; no payload traffic or ledger write attestation",
    }
    return prefix + command, witness


if __name__ == "__main__":
    _, receipt = verify_and_wrap([sys.executable])
    print(json.dumps(receipt, sort_keys=True))
