"""Independent fresh connections, real SIGKILL, same exact durable ACK bytes."""
from contextlib import closing
import os
from pathlib import Path
from selectors import DefaultSelector, EVENT_READ
import signal
import sqlite3
from subprocess import PIPE, Popen
import sys
from tempfile import TemporaryDirectory
from time import monotonic
import unittest

from ..offline_operator_independent_cli.test_fixture import RESULT, digest, offer, plan, raw
from ..offline_operator_same_job_fixture.journey import NEUTRAL
from . import state

COMMIT = b"SPEND_COMMITTED\n"
OPEN = b"PRIVATE_READ_ENTERED\n"
READ = b"PRIVATE_READ_RETURNED\n"
RENDER = b"PRESENTATION_COMPUTED\n"
REPLAY = b"REPLAY_MATCHED_SPENT\n"
WITHHELD = b"WITHHELD_UNKNOWN\n"
COMMAND = [sys.executable, "-B", "-m", "research.offline_operator_fresh_process_spend", "--synthetic-test"]


class Restart(unittest.TestCase):
    def setUp(self):
        self.folder = Path(self.enterContext(TemporaryDirectory())).resolve()
        self.expect, self.offer = self.folder / "expected", self.folder / "offer"
        self.expect.write_bytes(raw(plan()))
        self.offer.write_bytes(raw(offer()))
        self.state_path = self.folder / "spent.sqlite"
        self.config = self.folder / "state"
        exp, ofer = (digest(p.read_bytes()) for p in (self.expect, self.offer))
        bound = state.provision(str(self.state_path), exp, ofer)
        self.config.write_bytes(raw(bound))
        self.argv = [*COMMAND, "--state-config", str(self.config), "--state-config-sha256", digest(raw(bound)),
                     "--expected", str(self.expect), "--expected-sha256", exp, "--offer", str(self.offer), "--offer-sha256", ofer]

    def read_ack(self):
        with closing(sqlite3.connect(self.state_path.as_uri()+"?mode=ro", uri=True)) as db:
            rows = db.execute("SELECT ack FROM lifetime WHERE singleton=1").fetchall()
        self.assertEqual(len(rows), 1)
        return rows[0][0]

    def start(self, *args):
        read, writer = os.pipe()
        try:
            p = Popen([*self.argv, "--observer-fd", str(writer), *args], pass_fds=(writer,),
                      stdin=0, stdout=PIPE, stderr=PIPE, env={**os.environ, "TMPDIR": str(self.folder)})
        finally:
            os.close(writer)
        self.addCleanup(os.close, read)
        self.addCleanup(self.terminate, p)
        return p, read

    @staticmethod
    def terminate(child):
        if child.poll() is None:
            child.kill()
        child.communicate(timeout=5)

    def await_markers(self, fd, expected):
        collected = b""
        deadline = monotonic()+6
        with DefaultSelector() as ready:
            ready.register(fd, EVENT_READ)
            while expected not in collected:
                self.assertGreater(deadline-monotonic(), 0)
                self.assertTrue(ready.select(deadline-monotonic()), collected)
                piece = os.read(fd, 1024)
                self.assertTrue(piece, collected)
                collected += piece
        return collected

    def collect(self, child, fd):
        out, err = child.communicate(timeout=6)
        tail = os.read(fd, 1024)
        self.assertEqual(err, b"")
        return child.returncode, out, tail

    def replay(self, ack, *, same):
        f = self.folder / ("original.ack" if same else "wrong.ack")
        f.write_bytes(ack)
        child, fd = self.start("--replay-ack", str(f), "--replay-ack-sha256", digest(ack))
        self.assertEqual(self.collect(child, fd), (2, NEUTRAL, REPLAY if same else WITHHELD))

    def interrupt(self, pause, markers):
        self.assertIsNone(self.read_ack())
        child, fd = self.start("--pause", pause)
        observed = self.await_markers(fd, markers.splitlines(keepends=True)[-1])
        self.assertEqual(observed, markers)
        self.assertIsNone(child.poll())  # held in the deterministic fixture barrier
        exact_ack = self.read_ack()     # independent real read-only connection, before kill
        self.assertIsInstance(exact_ack, bytes)
        self.assertEqual(state.inspect_ack(exact_ack)["run_id"], plan()["target"]["enrollment"]["run_id"])
        os.kill(child.pid, signal.SIGKILL)
        self.assertEqual(self.collect(child, fd), (-signal.SIGKILL, b"", b""))
        after = self.state_path.read_bytes()
        self.replay(exact_ack, same=True)
        self.assertEqual(self.state_path.read_bytes(), after)
        self.assertEqual(self.read_ack(), exact_ack)

    def test_real_kill_after_commit_before_private_reader(self):
        self.interrupt("after-spend", COMMIT)

    def test_real_kill_after_private_handoff_and_computed_presentation_before_reply(self):
        self.interrupt("before-reply", COMMIT+OPEN+READ+RENDER)

    def test_positive_exact_once_then_changed_ack_and_unpresented_restart_both_withhold(self):
        c, fd = self.start()
        self.assertEqual(self.collect(c, fd), (0, RESULT, COMMIT+OPEN+READ+RENDER))
        exact = self.read_ack()
        self.replay(exact, same=True)
        changed = {**state.inspect_ack(exact), "challenge":"0"*64}
        self.replay(raw(changed), same=False)
        second, second_fd = self.start()
        self.assertEqual(self.collect(second, second_fd), (2, NEUTRAL, WITHHELD))
        self.assertEqual(self.read_ack(), exact)

    def test_enrolled_storage_must_exist_and_is_not_recreated(self):
        self.state_path.unlink()
        child, fd = self.start()
        self.assertEqual(self.collect(child, fd), (2, NEUTRAL, WITHHELD))
        self.assertFalse(self.state_path.exists())


if __name__ == "__main__":
    unittest.main()
