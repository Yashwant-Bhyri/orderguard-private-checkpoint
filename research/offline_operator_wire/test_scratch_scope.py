"""Inert filesystem/argv checks; never call the launcher or transport runtime."""
import ast
from contextlib import contextmanager
from io import BytesIO
import json
from pathlib import Path
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import Mock, patch

from research.offline_operator_wire import runner, scratch
from research.offline_operator_wire.boundary import BoundaryFailure
from research.system_one_recipient_opencode import run as legacy
from research.system_one_recipient_opencode import scoped_run


class ScratchScopeTests(unittest.TestCase):
    def setUp(self):
        self.box = tempfile.TemporaryDirectory(prefix="og-inert-case-base-", dir=Path("/tmp").resolve())
        self.addCleanup(self.box.cleanup)
        root = Path(self.box.name).resolve()
        self.root = root
        self.approved = root / "scratch"
        self.protected = root / "protected"
        self.role = root / "separate-role"
        for p in (self.approved, self.protected, self.role):
            p.mkdir(mode=0o700)
        self.base_id = scratch.identity(self.approved)

    def bind(self, path=None, ids=None):
        if ids is None:
            ids = self.base_id
        return scratch.bind(path if path is not None else self.approved, *ids, (self.protected, self.role))

    def test_exact_base_for_launcher_and_both_transport_dirs(self):
        binding = self.bind()
        allocations = []

        @contextmanager
        def inert_directory(*, dir, prefix):
            allocations.append((prefix, dir))
            yield dir / prefix

        def inert_transport(*, scratch_base):
            self.assertEqual(scratch_base, self.approved)
            with scoped_run.transport_dirs(scratch_base) as (control, native):
                return control, native

        with patch.object(tempfile, "TemporaryDirectory", side_effect=inert_directory), \
                patch.object(tempfile, "gettempdir", side_effect=AssertionError("ambient fallback")):
            with scratch.launcher_dir(binding) as directory:
                self.assertEqual(directory, self.approved / "og-single-review-")
                self.assertEqual(scratch.scoped_call(binding, inert_transport),
                                 (self.approved / "og-read-only-views-", self.approved / "og-native-view-"))
        self.assertEqual(allocations, [(prefix, self.approved) for prefix in
                         ("og-single-review-", "og-read-only-views-", "og-native-view-")])

    def test_reject_alias_relative_wrong_pins_or_unsafe_nested_roles(self):
        alias = self.root / "alias"
        alias.symlink_to(self.approved, target_is_directory=True)
        sub_alias = self.root / "alias-ancestor"
        sub_alias.symlink_to(self.root, target_is_directory=True)
        protected_child = self.protected / "subdir"
        role_child = self.role / "subdir"
        for p in (protected_child, role_child):
            p.mkdir(mode=0o700)
        pairs = [(alias, self.base_id), (sub_alias / "scratch", self.base_id),
                 (Path("relative"), self.base_id),
                 (self.approved, (self.base_id[0], self.base_id[1] + 1)),
                 (self.approved, (self.base_id[0] + 1, self.base_id[1])),
                 (self.approved, (True, self.base_id[1])),
                 (protected_child, scratch.identity(protected_child)),
                 (role_child, scratch.identity(role_child)),
                 (self.root, scratch.identity(self.root))]
        for path, ids in pairs:
            with self.subTest(path=path.name):
                with self.assertRaises(BoundaryFailure):
                    self.bind(path, ids)

    def test_reject_default_mode_occupied_or_non_directory_and_never_fallback(self):
        with patch.dict(scratch.os.environ, {"TMPDIR": str(self.approved)}):
            with self.assertRaises(BoundaryFailure):
                self.bind()
        self.approved.chmod(0o755)
        with self.assertRaises(BoundaryFailure):
            self.bind()
        self.approved.chmod(0o700)
        entry = self.approved / "not-fresh"
        entry.touch(mode=0o600)
        with self.assertRaises(BoundaryFailure):
            self.bind()
        with self.assertRaises(BoundaryFailure):
            self.bind(entry, scratch.identity(entry))
        with patch.object(tempfile, "TemporaryDirectory") as allocate:
            with self.assertRaises(BoundaryFailure):
                with scoped_run.transport_dirs(None):
                    self.fail("invalid path reached allocation")
            allocate.assert_not_called()

    def test_revalidate_pinned_identity_before_both_call_sites(self):
        bound = self.bind()
        self.approved.rename(self.root / "moved-owned-placeholder")
        self.approved.mkdir(mode=0o700)
        transport = Mock()
        with patch.object(tempfile, "TemporaryDirectory") as allocator:
            with self.assertRaises(BoundaryFailure):
                scratch.launcher_dir(bound)
            with self.assertRaises(BoundaryFailure):
                scratch.scoped_call(bound, transport)
            allocator.assert_not_called()
        transport.assert_not_called()

    def test_entry_stub_requires_and_forwards_out_of_plan_scratch_flags(self):
        raw = BytesIO()
        result = {"kind": "evidence"}
        plan = ["--offline-synthetic", "--plan", "/never-opened", "--plan-sha256", "0" * 64]
        args = ["--scratch-base", str(self.approved), "--scratch-dev", str(self.base_id[0]),
                "--scratch-ino", str(self.base_id[1])]
        with patch.object(runner.sys, "platform", "darwin"), patch.object(
                runner.sys, "version_info", (3, 11)), patch.object(runner.sys, "stdout", SimpleNamespace(buffer=raw)), \
                patch.object(runner, "run", return_value=result) as runtime:
            for remove in (0, 2, 4):
                with self.subTest(missing=args[remove]):
                    rc = runner.main(plan + args[:remove] + args[remove + 2:])
                    self.assertEqual(rc, 2)
                    self.assertEqual(json.loads(raw.getvalue())["kind"], "launch_failure")
                    raw.seek(0)
                    raw.truncate()
            runtime.assert_not_called()
            self.assertEqual(runner.main(plan + args), 0)
            runtime.assert_called_once_with(Path("/never-opened"), "0" * 64, scratch_base=self.approved,
                                            scratch_dev=self.base_id[0], scratch_ino=self.base_id[1])
        self.assertEqual(raw.getvalue(), b'{"kind":"evidence"}\n')

    def test_scoped_transport_body_parity_and_entry_order(self):
        def body(module):
            source = ast.parse(Path(module.__file__).read_text())
            return next(n for n in source.body if isinstance(n, ast.FunctionDef) and n.name == "run").body

        old, new = body(legacy), body(scoped_run)
        self.assertEqual(len(old), len(new))
        for prev, cur in zip(old, new, strict=True):
            if isinstance(prev, ast.With):
                self.assertEqual(ast.dump(ast.Module(body=prev.body, type_ignores=[])),
                                 ast.dump(ast.Module(body=cur.body, type_ignores=[])))
            else:
                self.assertEqual(ast.dump(prev), ast.dump(cur))
        self.assertEqual(runner.sha(Path(legacy.__file__).read_bytes()),
                         "30b9343062971fe89542bad04357de75b3c97f630d009c8f546d8627e7392b97")
        scoped = "research/system_one_recipient_opencode/scoped_run.py"
        self.assertEqual(runner.PACKAGE_FILES[scoped], runner.sha(Path(scoped_run.__file__).read_bytes()))
        source = ast.unparse(ast.Module(body=body(runner), type_ignores=[]))
        self.assertLess(source.index("bind_scratch("), source.index("sealed_inventory("))
        self.assertLess(source.index("bind_scratch("), source.index("helpers.stock("))
        self.assertIn("with launcher_dir(approved_scratch)", source)
        self.assertIn("scoped_call(approved_scratch, transport.run", source)
