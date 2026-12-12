from pathlib import Path
from subprocess import run
import sys
from tempfile import TemporaryDirectory
import unittest

from .entry import NEUTRAL, exercise
from .test_fixture import RESULT, digest, offer, plan, raw


class IndependentCLI(unittest.TestCase):
    def setup_offer(self, **donor):
        directory = Path(self.enterContext(TemporaryDirectory()))
        pf, of = directory / "expected.json", directory / "offer.json"
        p, o = raw(plan()), raw(offer(**donor))
        pf.write_bytes(p)
        of.write_bytes(o)
        return pf, digest(p), of, digest(o)

    def cli(self, pins, mode="readback"):
        p, ph, o, oh = pins
        return run([sys.executable, "-B", "-m", "research.offline_operator_independent_cli", "--synthetic-test",
                    "--expected", str(p), "--expected-sha256", ph,
                    "--offer", str(o), "--offer-sha256", oh, "--ack-mode", mode],
                   capture_output=True, timeout=8)

    def check_cli(self, pins, mode="readback", *, positive):
        r = self.cli(pins, mode)
        self.assertEqual((r.returncode, r.stdout, r.stderr), (0, RESULT, b"") if positive else (2, NEUTRAL, b""))
        for secret in (b"fixture-tower-xviii", b"review-balance-lever", b"work-item-balance",
                       b"never publish", b"historical", b"fixture-reader", b"arrival", b"teardown"):
            self.assertNotIn(secret, r.stdout)

    def test_fresh_detached_positive_pins(self):
        pins = self.setup_offer()
        out = exercise(*pins)
        self.assertEqual((out.recipient_calls, out.recipient_observed, out.ack_calls, out.pair_read_attempts,
                          out.paired_reads, out.intake_calls), (1, True, 1, 1, 1, 1))
        self.check_cli(pins, positive=True)

    def test_independently_accepted_wrong_run_review_or_tick_has_no_readback_or_publication(self):
        for donor in ({"run":"foreign-fixture-run"}, {"review":"foreign-fixture-review"}, {"tick":209}):
            with self.subTest(donor=donor):
                pins = self.setup_offer(**donor)
                out = exercise(*pins)
                self.assertEqual((out.recipient_calls, out.recipient_observed, out.ack_calls, out.pair_read_attempts,
                                  out.paired_reads, out.intake_calls), (1, True, 0, 0, 0, 0))
                self.check_cli(pins, positive=False)

    def test_exact_ack_only_no_committed_pair_and_exact_ack_replay_same_object(self):
        pins = self.setup_offer()
        a = exercise(*pins, "ack-only")
        self.assertEqual((a.recipient_observed, a.ack_calls, a.pair_read_attempts, a.paired_reads, a.intake_calls),
                         (True, 1, 1, 0, 0))
        self.check_cli(pins, "ack-only", positive=False)
        b = exercise(*pins, "replay-same-ack")
        self.assertEqual((b.recipient_observed, b.ack_calls, b.pair_read_attempts, b.paired_reads, b.intake_calls,
                          b.replay_refused), (True, 2, 1, 1, 1, True))
        self.check_cli(pins, "replay-same-ack", positive=True)

    def test_mismatched_detached_pin_never_reaches_recipient(self):
        p, ph, o, oh = self.setup_offer()
        for bad in ((p, oh, o, oh), (p, ph, o, ph)):
            with self.subTest(bad=bad):
                self.assertEqual(exercise(*bad).recipient_calls, 0)
                self.check_cli(bad, positive=False)
        o.write_bytes(o.read_bytes() + b"\n")
        self.assertEqual(exercise(p, ph, o, oh).recipient_calls, 0)
        self.check_cli((p, ph, o, oh), positive=False)


if __name__ == "__main__":
    unittest.main()
