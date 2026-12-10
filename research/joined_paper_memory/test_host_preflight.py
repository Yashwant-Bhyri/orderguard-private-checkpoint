"""Run with the project interpreter: python -B research/joined_paper_memory/test_host_preflight.py"""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
import venv

import host_preflight as p


class HostPreflightTests(unittest.TestCase):
    def test_other_platform_stops_before_any_network_or_dependency_probes(self):
        with patch.object(p.sys, "platform", "linux"), patch.object(p, "source_receipt") as untouched:
            with self.assertRaisesRegex(p.Blocked, "^UNSUPPORTED_PLATFORM$"):
                p.main()
            untouched.assert_not_called()

    def test_sandbox_absence_is_a_distinct_blocker(self):
        with tempfile.TemporaryDirectory() as t:
            with self.assertRaisesRegex(p.Blocked, "^SANDBOX_EXEC_MISSING$"):
                p.platform_check("darwin", Path(t)/"absent")

    @unittest.skipUnless(sys.platform=="darwin","actual macOS denial required")
    def test_missing_node_stack_does_not_fetch(self):
        # No npm/node_modules, no package resolver credentials, network denied.
        node=shutil.which("node")
        self.assertIsNotNone(node)
        with tempfile.TemporaryDirectory() as t:
            env={"HOME":t,"TMPDIR":t,"PATH":os.defpath}
            with self.assertRaisesRegex(p.Blocked, "^NODE_DEPENDENCIES_UNAVAILABLE$"):
                p.dependency_run([str(p.SANDBOX),"-p","(version 1)(allow default)(deny network*)"],
                                 [node,"--input-type=module","-e",p.NODE],t,env,"NODE_DEPENDENCIES_UNAVAILABLE")

    @unittest.skipUnless(sys.platform=="darwin","actual macOS denial required")
    def test_empty_python_environment_fails_cli_without_product_run(self):
        # A truly empty isolated interpreter, not fake sys.path or simulated stderr.
        with tempfile.TemporaryDirectory() as t:
            venv.EnvBuilder(with_pip=False, symlinks=True).create(t)
            r=subprocess.run([str(Path(t)/"bin/python"),"-B",str(p.HERE/"host_preflight.py")],
                             capture_output=True,timeout=40)
            self.assertEqual(r.returncode,2)
            receipt=json.loads(r.stdout)
            self.assertEqual((receipt["status"],receipt["reason"]),("BLOCKED","PYTHON_MCP_UNAVAILABLE"))
            self.assertFalse(receipt["paper_workflow_run"])
            self.assertFalse(receipt["approval_granted"])


if __name__=="__main__":
    unittest.main()
