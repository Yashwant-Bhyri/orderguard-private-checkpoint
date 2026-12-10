"""Author acceptance: invoke the real CLI in a fresh process for each row."""
from pathlib import Path
import hashlib
import json
import shutil
import sqlite3
import subprocess
import sys
import tempfile
import unittest

RESEARCH = Path(__file__).resolve().parent
AUDITED_CLI = """\
from pathlib import Path
import os, runpy, sys
entry = Path(sys.argv[1]).resolve()
fixtures = entry.parent / "fixtures"
sys.argv = sys.argv[1:]
def audit(event, args):
    if event == "open" and isinstance(args[0], (str, bytes)):
        source = Path(os.fsdecode(args[0]))
        if source.parent == fixtures:
            assert args[2] & 3 == 0, args
            os.write(2, (source.name + "\\n").encode())
sys.addaudithook(audit)
runpy.run_path(str(entry), run_name="__main__")
"""


class TestTwoTurn(unittest.TestCase):
    def setUp(self):
        work = tempfile.TemporaryDirectory()
        self.addCleanup(work.cleanup)
        self.root = Path(work.name)
        self.db = self.root / "state.sqlite"
        self.entry = RESEARCH / "probe.py"

    def invoke(self, *args):
        p = subprocess.run(
            [sys.executable, "-B", "-c", AUDITED_CLI, str(self.entry),
             "--db", str(self.db), *args],
            capture_output=True, check=True,
        )
        out, audit = json.loads(p.stdout), p.stderr.decode().splitlines()
        self.assertFalse(out["requested"])
        return out, audit

    def start(self, variant):
        out, audit = self.invoke("start", "--variant", variant)
        self.assertEqual(audit, ["initial.json"])
        self.assertEqual(out["opened"], ["first-log"])
        self.assertEqual(out["observed"]["scope"], "north-house")
        self.assertEqual(out["disposition"], "unresolved")
        self.assertEqual(out["text"], "East House GH-28 revision 6: pressure test remains unverified.")
        return self.state()

    def state(self):
        db = sqlite3.connect(self.db)
        try:
            return db.execute("SELECT * FROM journey").fetchall()
        finally:
            db.close()

    def resume(self, name=None, tick=12):
        base = ("resume", "--tick", str(tick))
        return self.invoke(*base, *(("--event", name) if name else ()))

    def test_absent_ack_stale_expired_wrong_scope_and_other_denials(self):
        before = self.start("verified")
        file_hash = hashlib.sha256(self.db.read_bytes()).digest()
        for event, tick, reason in (
            (None, 12, "no-opt-in"),
            ("ack", 12, "not-read-consent"),
            ("wrong-scope", 12, "scope-mismatch"),
            ("wrong-case", 12, "scope-mismatch"),
            ("wrong-source", 12, "scope-mismatch"),
            ("stale", 12, "scope-mismatch"),
            ("expired", 12, "not-fresh"),
            ("exact", 14, "not-fresh"),
            ("premature", 12, "not-fresh"),
            ("wrong-budget", 12, "wrong-budget"),
        ):
            with self.subTest(event=event, tick=tick):
                out, audit = self.resume(event, tick)
                self.assertEqual(audit, [])
                self.assertEqual(out["opened"], [])
                self.assertEqual(out["attempted"], [])
                self.assertEqual(out["reason"], reason)
                self.assertEqual(out["disposition"], "unresolved")
                self.assertIsNone(out["observed"])
                self.assertEqual(self.state(), before)
                self.assertEqual(hashlib.sha256(self.db.read_bytes()).digest(), file_hash)
        out, audit = self.resume("exact")
        self.assertEqual((out["disposition"], audit), ("verified", ["verified.json"]))

    def test_positive_consumes_one_grant_and_persists_result(self):
        self.start("verified")
        out, audit = self.resume("exact")
        self.assertEqual(audit, ["verified.json"])
        self.assertEqual(out["disposition"], "verified")
        self.assertEqual(out["opened"], ["valve-register"])
        self.assertEqual(out["observed"]["scope"], "east-house")
        state = self.state()
        out, audit = self.resume("exact")
        self.assertEqual(audit, [])
        self.assertEqual((out["reason"], out["disposition"]), ("already-spent", "verified"))
        self.assertEqual(self.state(), state)

    def test_unknown_after_exact_grant_survives_restart_and_never_falls_back(self):
        self.start("unknown")
        out, audit = self.resume("exact")
        self.assertEqual(audit, ["unknown.json"])
        self.assertEqual(out["opened"], ["valve-register"])
        self.assertEqual(out["observed"]["finding"], "unknown")
        self.assertEqual(out["disposition"], "unresolved")
        spent = self.state()
        out, audit = self.resume("exact")
        self.assertEqual(audit, [])
        self.assertEqual((out["reason"], out["disposition"]), ("already-spent", "unresolved"))
        self.assertEqual(self.state(), spent)

    def test_failed_open_spends_grant_and_is_not_counted_as_successful_open(self):
        clone = self.root / "copy"
        clone.mkdir()
        self.entry = Path(shutil.copy(RESEARCH / "probe.py", clone))
        shutil.copytree(RESEARCH / "fixtures", clone / "fixtures")
        (clone / "fixtures" / "verified.json").unlink()
        self.start("verified")
        out, audit = self.resume("exact")
        self.assertEqual(audit, ["verified.json"])  # audited attempt before OS open result
        self.assertEqual(out["attempted"], ["valve-register"])
        self.assertEqual(out["opened"], [])
        self.assertEqual(out["disposition"], "unresolved")
        out, audit = self.resume("exact")
        self.assertEqual(audit, [])
        self.assertEqual((out["reason"], out["disposition"]), ("already-spent", "unresolved"))

    def test_no_disposition_and_duplicate_start_do_not_open(self):
        out, audit = self.resume("exact")
        self.assertEqual((out["reason"], audit), ("no-disposition", []))
        before = self.start("unknown")
        out, audit = self.invoke("start", "--variant", "verified")
        self.assertEqual((out["reason"], audit), ("already-started", []))
        self.assertEqual(self.state(), before)


if __name__ == "__main__":
    unittest.main()
