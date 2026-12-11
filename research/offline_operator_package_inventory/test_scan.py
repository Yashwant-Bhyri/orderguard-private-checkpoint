import unittest
from unittest.mock import patch

import scan

PIN = "a" * 40


class ScanTests(unittest.TestCase):
    def test_tracks_relative_import_and_literal_child_without_execution(self):
        modules = {
            "research/demo/__init__.py": b"",
            "research/demo/start.py": b"from .defs import name\nimport os\nraise RuntimeError('must not run')\n",
            "research/demo/defs.py": b"import runpy\nimport external_tool\nrunpy.run_module('research.demo.child')\n",
            "research/demo/child.py": b"print('must not run')\n",
        }
        def read(command, *args):
            if command == "ls-tree":
                return ("\0".join(modules) + "\0").encode()
            return modules[args[0].split(":", 1)[1]]

        with patch.object(scan, "ROOTS", ("research/demo/start.py",)):
            graph = scan.graph(PIN, read)
        self.assertEqual({row["path"] for row in graph["python_modules"]}, set(modules))
        self.assertEqual([row["import"] for row in graph["third_party_or_unresolved"]], ["external_tool"])
        self.assertEqual([row["call"] for row in graph["review_edges"]], ["runpy.run_module"])
        self.assertEqual(graph["status"], "STATIC_ONLY_NOT_CLOSURE")

    def test_requires_exact_pin_before_git(self):
        def forbidden(*_):
            self.fail("Git must not be invoked for moving ref")
        with self.assertRaises(ValueError):
            scan.graph("HEAD", forbidden)


if __name__ == "__main__":
    unittest.main()
