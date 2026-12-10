"""Focused tests for the actual CLI and its one-open boundary."""
import hashlib
import subprocess
import sys
import unittest

import render

CLI = render.SOURCES.parent / "render.py"


class OneResponseTests(unittest.TestCase):
    def test_live_cli_views_are_exact_byte_pairs(self):
        for case in render.CASES:
            with self.subTest(case=case):
                path = render.SOURCES / f"{case}.txt"
                source = path.read_bytes()
                before = hashlib.sha256(source).digest(), path.stat().st_mtime_ns
                command = [sys.executable, str(CLI), case]
                base = subprocess.run(command, capture_output=True, check=True)
                advice = subprocess.run(command + ["--advice"], capture_output=True, check=True)
                self.assertEqual((base.stderr, advice.stderr), (b"", b""))
                self.assertEqual(base.stdout, render.HEADER + source + render.FOOTER)
                self.assertEqual(
                    advice.stdout, render.HEADER + source + render.ADVICE + render.FOOTER
                )
                self.assertEqual(advice.stdout.replace(render.ADVICE, b"", 1), base.stdout)
                self.assertLessEqual(max(len(base.stdout), len(advice.stdout)), render.VIEW_CAP)
                self.assertEqual(
                    (hashlib.sha256(path.read_bytes()).digest(), path.stat().st_mtime_ns),
                    before,
                )

    def test_each_arm_opens_exactly_one_path_refuses_second_before_open(self):
        for case in render.CASES:
            for advice in (False, True):
                with self.subTest(case=case, advice=advice):
                    opened = []
                    def trace(path):
                        opened.append(path)
                        return path.read_bytes()

                    budget = render.OneRead(trace)
                    render.render(case, advice=advice, budget=budget)
                    with self.assertRaises(render.BudgetSpent):
                        budget.read(render.SOURCES / "alternate.txt")
                    self.assertEqual(opened, [render.SOURCES / f"{case}.txt"])
                    self.assertEqual(budget.remaining, 0)

    def test_failed_read_also_consumes_allowance(self):
        opened = []
        def fail(path):
            opened.append(path)
            raise OSError("synthetic unreadable source")

        budget = render.OneRead(fail)
        with self.assertRaises(OSError):
            render.render("m17", budget=budget)
        with self.assertRaises(render.BudgetSpent):
            render.render("m68", budget=budget)
        self.assertEqual(opened, [render.SOURCES / "m17.txt"])

    def test_over_cap_emits_no_payload(self):
        budget = render.OneRead(lambda _: b"x" * render.VIEW_CAP)
        with self.assertRaisesRegex(ValueError, "exceeds byte cap"):
            render.render("m17", budget=budget)
        self.assertEqual(budget.remaining, 0)

    def test_unlisted_source_never_reaches_opener(self):
        opened = []
        with self.assertRaises(ValueError):
            render.render("../arbitrary", budget=render.OneRead(opened.append))
        self.assertEqual(opened, [])
        proc = subprocess.run(
            [sys.executable, str(CLI), "../arbitrary"], capture_output=True, check=False
        )
        self.assertEqual((proc.returncode, proc.stdout), (2, b""))


if __name__ == "__main__":
    unittest.main()
