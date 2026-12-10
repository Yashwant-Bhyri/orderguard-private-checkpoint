"""Method-level independent smoke: real Memory stdio works behind sandbox-exec.

Run from repo root with the repository's existing MCP test dependencies:
PYTHONPATH=python:python/tests/memory:research/joined_paper_memory \
  python -B -m unittest -v test_network_boundary_mcp
"""

from pathlib import Path
import sys
import unittest
from unittest.mock import patch

from mcp import StdioServerParameters
import test_mcp_current_evidence as baseline

from network_boundary import verify_and_wrap


@unittest.skipUnless(sys.platform == "darwin", "requires macOS network sandbox")
class RealMemoryTransportTest(unittest.TestCase):
    def test_real_current_history_and_lag_through_confined_stdio(self):
        receipts = []

        def transport(env):
            python = str(Path(sys.executable).absolute())
            command, witness = verify_and_wrap([python, "-B", "-m", "orderguard_mcp"], python_executable=python)
            receipts.append(witness)
            return StdioServerParameters(command=command[0], args=command[1:], cwd=str(baseline.ROOT), env=env)

        # Reuse the synthetic writer/export controls but replace exactly the subprocess launch.
        scenario = baseline.CurrentMemoryEvidenceTest(
            "test_current_reads_real_writer_without_an_ack_and_historical_is_separate",
        )
        with patch.object(baseline, "tool_transport", transport):
            scenario.test_current_reads_real_writer_without_an_ack_and_historical_is_separate()
        self.assertEqual(len(receipts), 1)
        self.assertEqual(receipts[0]["confined_loopback_control"], "permission_denied_no_connection_observed")
