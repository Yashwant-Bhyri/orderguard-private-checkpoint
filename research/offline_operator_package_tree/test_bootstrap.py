import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


def sha(data):
    return hashlib.sha256(data).hexdigest()


class BootstrapTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        base = Path(temp.name).resolve()
        self.trusted = base / "trusted"
        self.trusted.mkdir()
        self.tree = base / "candidate"
        self.tree.mkdir(mode=0o700)
        self.source = Path(__file__).resolve().parent
        for name in ("bootstrap.py", "verify.py"):
            (self.trusted / name).write_bytes((self.source / name).read_bytes())
            (self.trusted / name).chmod(0o644)
        payload = b'raise RuntimeError("candidate source must not run")\n'
        candidate = self.tree / "module.py"
        candidate.write_bytes(payload)
        candidate.chmod(0o600)
        rows = [{"path": ".", "kind": "directory", "mode": 0o700},
                {"path": "module.py", "kind": "file", "mode": 0o600,
                 "size": len(payload), "sha256": sha(payload)}]
        self.manifest = base / "outside.json"
        self.manifest.write_bytes(json.dumps({"schema": "og.offline-operator.package-tree/v1", "entries": rows},
                                             separators=(",", ":"), sort_keys=True).encode())
        self.pin = sha(self.manifest.read_bytes())

    def run_check(self, script=None, flags=("-I", "-S", "-B")):
        return subprocess.run(
            [sys.executable, *flags, str(script or self.trusted / "bootstrap.py"), "--root", str(self.tree),
             "--manifest", str(self.manifest), "--manifest-sha256", self.pin],
            cwd=self.tree, env={**os.environ, "PYTHONPATH": str(self.tree)},
            capture_output=True, check=False, timeout=10,
        )

    def assert_refused(self, result):
        self.assertEqual((result.returncode, result.stdout, result.stderr),
                         (2, b'{"status":"PACKAGE_TREE_UNVERIFIED"}\n', b""))

    def test_entry_checks_exact_verifier_without_importing_candidate(self):
        result = self.run_check()
        self.assertEqual((result.returncode, result.stderr), (0, b""))
        self.assertEqual(json.loads(result.stdout)["status"], "PACKAGE_TREE_VERIFIED")
        self.assertEqual([item.name for item in self.tree.iterdir()], ["module.py"])

    def test_refuses_nonsealed_or_aliased_verifier_before_exec(self):
        verifier = self.trusted / "verify.py"
        verifier.write_bytes(b'raise RuntimeError("unsealed verifier must not run")')
        self.assert_refused(self.run_check())
        verifier.unlink()
        verifier.symlink_to(self.source / "verify.py")
        self.assert_refused(self.run_check())

    def test_requires_isolation_and_nonaliased_external_bootstrap(self):
        self.assert_refused(self.run_check(flags=("-S", "-B")))
        alias = self.trusted / "alias.py"
        alias.symlink_to(self.trusted / "bootstrap.py")
        self.assert_refused(self.run_check(script=alias))
        dir_alias = self.trusted.parent / "trusted_alias"
        dir_alias.symlink_to(self.trusted, target_is_directory=True)
        self.assert_refused(self.run_check(script=dir_alias / "bootstrap.py"))


if __name__ == "__main__":
    unittest.main()
