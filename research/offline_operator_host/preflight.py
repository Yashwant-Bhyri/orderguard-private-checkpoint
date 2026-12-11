"""Inspect candidate host prerequisites without starting OrderGuard or OpenCode."""
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import stat
import sys

OPENCODE_PIN = "4f5979c2dadb06fbff1335335afaaea274e58f92e79aa43cf2ed98618d555422"
OPENCODE = Path("/opt/homebrew/bin/opencode")
SANDBOX = Path("/usr/bin/sandbox-exec")


def disposition(platform, version, sandbox, mcp, binary_digest):
    missing = []
    if platform != "darwin":
        missing.append("MACOS_REQUIRED")
    if version < (3, 11):
        missing.append("PYTHON_311_REQUIRED")
    if not sandbox:
        missing.append("SANDBOX_EXEC_REQUIRED")
    if not mcp:
        missing.append("MCP_PACKAGE_REQUIRED")
    if binary_digest != OPENCODE_PIN:
        missing.append("OPENCODE_PIN_MISMATCH" if binary_digest else "OPENCODE_PIN_REQUIRED")
    return {
        "schema": "og.offline-operator.host-preflight/v1",
        "status": "PREREQUISITES_PRESENT" if not missing else "PREREQUISITES_MISSING",
        "missing": missing,
        "execution_authorized": False,
    }


def executable_digest(path):
    try:
        if not stat.S_ISREG(path.stat().st_mode) or not os.access(path, os.X_OK):
            return None
        digest = hashlib.sha256()
        total = 0
        with path.open("rb") as stream:
            for block in iter(lambda: stream.read(1024 * 1024), b""):
                total += len(block)
                if total > 512 * 1024 * 1024:
                    return None
                digest.update(block)
        return digest.hexdigest()
    except OSError:
        return None


def main():
    mac = sys.platform == "darwin"
    supported = sys.version_info[:2] >= (3, 11)
    result = disposition(
        sys.platform,
        sys.version_info[:2],
        mac and SANDBOX.is_file() and os.access(SANDBOX, os.X_OK),
        supported and importlib.util.find_spec("mcp") is not None,
        executable_digest(OPENCODE) if mac and supported else None,
    )
    print(json.dumps(result, separators=(",", ":")))
    return 0 if not result["missing"] else 2


if __name__ == "__main__":
    raise SystemExit(main())
