"""In-memory provenance and unsupported-interpreter checks; never import targets."""
import contextlib
from hashlib import sha256
import io
from pathlib import Path
import runpy
from types import SimpleNamespace
import unittest
from unittest.mock import patch

from_scan = runpy.run_path(str(Path(__file__).with_name("scan.py")))
scan_graph = from_scan["graph"]
namespace = scan_graph.__globals__
pin = "a" * 40
root = "research/never_run.py"
supported = (3, 12, 12, "final", 0)


def runtime(version=supported, implementation="cpython", **kwargs):
    return SimpleNamespace(version_info=version, implementation=SimpleNamespace(name=implementation), **kwargs)


def read(command, *args):
    if command == "ls-tree":
        return (root + "\0").encode()
    if command == "show" and args == (pin + ":" + root,):
        return b"import os\nimport alpha\nraise RuntimeError('never import me')\n"
    raise AssertionError("unexpected synthetic read")


class Provenance(unittest.TestCase):
    def test_exact_machine_readable_interpreter_and_input_actually_classifies(self):
        for names, expected_import, canonical in ((frozenset(("os", "abc")), "alpha", b'["abc","os"]'),
                                                   (frozenset(("alpha", "abc")), "os", b'["abc","alpha"]')):
            with self.subTest(names=names), patch.dict(
                    namespace, ROOTS=(root,), sys=runtime(stdlib_module_names=names)):
                result = scan_graph(pin, read)
            self.assertEqual(result["schema"], "og.static-python-source-inventory/v2")
            self.assertEqual(result["interpreter"], {"implementation": "cpython", "version": "3.12.12"})
            self.assertEqual(result["stdlib_classification"], {
                "source": "sys.stdlib_module_names", "module_names": sorted(names),
                "module_names_sha256": sha256(canonical).hexdigest()})
            self.assertEqual(result["third_party_or_unresolved"][0]["import"], expected_import)
            self.assertEqual(result["status"], "STATIC_ONLY_NOT_CLOSURE")

    def test_unqualified_version_and_implementation_refuse_before_any_read(self):
        def forbidden(*_):
            self.fail("unsupported interpreter touched source")
        for candidate in (runtime((3, 9, 6, "final", 0)), runtime((3, 12, 11, "final", 0)),
                          runtime((3, 12, 12, "candidate", 1)), runtime(implementation="pypy")):
            with self.subTest(candidate=candidate), patch.dict(namespace, sys=candidate), \
                    self.assertRaisesRegex(from_scan["UnsupportedInterpreter"], "final CPython 3.12.12"):
                scan_graph(pin, forbidden)

    def test_missing_or_malformed_classification_set_refuses_before_read(self):
        def forbidden(*_):
            self.fail("missing or malformed input touched source")
        for candidate in (runtime(), *(runtime(stdlib_module_names=x) for x in
                                        ((), frozenset(), frozenset({"../m"}), frozenset({1})))):
            with self.subTest(candidate=candidate), patch.dict(namespace, sys=candidate), \
                    self.assertRaisesRegex(from_scan["UnsupportedInterpreter"], "sys.stdlib_module_names"):
                scan_graph(pin, forbidden)

    def test_cli_returns_usage_diagnostic_and_no_traceback_or_report(self):
        output, errors = io.StringIO(), io.StringIO()
        with patch.dict(namespace, sys=runtime((3, 9, 6, "final", 0))), \
                patch("subprocess.check_output", side_effect=AssertionError("unexpected Git")), \
                contextlib.redirect_stdout(output), contextlib.redirect_stderr(errors), \
                self.assertRaises(SystemExit) as stopped:
            from_scan["main"](["--base", pin])
        self.assertEqual(stopped.exception.code, 2)
        self.assertEqual(output.getvalue(), "")
        self.assertIn("static inventory requires final CPython 3.12.12", errors.getvalue())
        self.assertNotIn("Traceback", errors.getvalue())


if __name__ == "__main__":
    unittest.main()
