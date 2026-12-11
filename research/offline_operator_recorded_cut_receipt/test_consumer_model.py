from dataclasses import replace
from pathlib import Path
import unittest

from . import consumer_model as m

GOLDEN = (Path(__file__).resolve().parents[1] / "offline_operator_recorded_cut_rehearsal"
          / "expected_fixture_receipt.json").read_bytes()


def h(n):
    return format(n, "064x")


def sample():
    inv = m.Invocation(m.PROFILE, *(h(n) for n in range(1, 10)), 100, 120)
    context = (inv.reviewer, inv.invocation)
    archive = m.Archive(*context, m.REVISION, inv.archive_object, m.ARCHIVE_DIGEST, m.ARCHIVE_SIZE, 100)
    before = m.Extraction(*context, inv.archive_object, inv.extraction, h(10), m.MEMBER_PINS, True, 101)
    start = m.Start(*context, inv.archive_object, inv.extraction, h(10), inv.process, inv.node, inv.startup,
                    m.ENTRY_DIGEST, m.CLOSURE_DIGEST, 102)
    stdout = m.Stream(*context, inv.process, inv.stdout_stream, GOLDEN, True, True, 103)
    stderr = m.Stream(*context, inv.process, inv.stderr_stream, b"", True, True, 105)
    wait = m.Wait(*context, inv.process, True, 0, 104)
    return inv, m.Replay(archive, before, start, stdout, stderr, wait, replace(before, tick=106))


class RecordedCutConsumerTest(unittest.TestCase):
    def setUp(self):
        self.inv, self.obs = sample()

    def verdict(self, obs=None, *, inv=None, when=107, saved=None):
        return m.classify(self.inv if inv is None else inv, self.obs if obs is None else obs,
                          checked_at=when, saved=saved)

    def test_exact_run_and_historical_correspondence_are_distinct(self):
        self.assertIs(self.verdict(), m.Verdict.SYNTHETIC_REPLAY)
        self.assertIs(m.classify(saved=GOLDEN), m.Verdict.FIXTURE_MATCH)
        self.assertIs(m.classify(self.inv, saved=GOLDEN), m.Verdict.UNVERIFIED)
        self.assertIs(m.classify(saved=GOLDEN, checked_at=107), m.Verdict.UNVERIFIED)

    def test_partial_capture_cannot_fall_back_to_saved(self):
        for component in ("archive", "before", "start", "stdout", "stderr", "wait", "after"):
            with self.subTest(component=component):
                self.assertIs(self.verdict(replace(self.obs, **{component: None}), saved=GOLDEN),
                              m.Verdict.UNVERIFIED)

    def test_archive_and_profile_are_exact(self):
        wrongs = dict(revision="9d8b00f82b23a4a5bc495f68ebb7d46199dfebee", size=71680,
                      digest="f1c4439b222333b5d1a93549ea82b8991c3f1172cd2fa7ff4fafc56e19c6947c",
                      object_id=h(99), reviewer=h(99), invocation=h(99))
        for field, bad in wrongs.items():
            with self.subTest(field=field):
                a = replace(self.obs.archive, **{field: bad})
                self.assertIs(self.verdict(replace(self.obs, archive=a)), m.Verdict.UNVERIFIED)
        self.assertIs(self.verdict(inv=replace(self.inv, profile="mixed-receipt"), saved=GOLDEN),
                      m.Verdict.UNVERIFIED)

    def test_before_and_after_require_the_complete_same_readonly_inventory(self):
        pins = self.obs.before.members
        path, kind, size, digest = pins[0]
        variants = (pins[:-1], pins + (pins[0],), tuple(reversed(pins)),
                    ((path, "link", size, digest),) + pins[1:],
                    ((path, kind, size + 1, digest),) + pins[1:],
                    ((path, kind, size, h(88)),) + pins[1:])
        for side in ("before", "after"):
            for members in variants:
                seen = replace(getattr(self.obs, side), members=members)
                self.assertIs(self.verdict(replace(self.obs, **{side: seen})), m.Verdict.UNVERIFIED)
        for changes in (dict(immutable_image=h(99)), dict(no_competing_writer=False),
                        dict(no_competing_writer=1)):
            self.assertIs(self.verdict(replace(self.obs, after=replace(self.obs.after, **changes))),
                          m.Verdict.UNVERIFIED)

    def test_start_must_bind_exact_entry_closure_node_and_startup(self):
        for key in ("archive_object", "extraction", "immutable_image", "process", "node", "startup",
                    "entry_digest", "closure_digest"):
            start = replace(self.obs.start, **{key: h(99)})
            self.assertIs(self.verdict(replace(self.obs, start=start)), m.Verdict.UNVERIFIED)

    def test_terminal_observations_cannot_be_borrowed(self):
        changes = (("stdout", dict(process=h(99))), ("stdout", dict(stream=self.inv.stderr_stream)),
                   ("stdout", dict(natural_eof=False)), ("stdout", dict(complete=False)),
                   ("stdout", dict(raw=GOLDEN.rstrip(b"\n"))), ("stderr", dict(raw=b"diagnostic")),
                   ("stderr", dict(reviewer=h(99))), ("wait", dict(invocation=h(99))),
                   ("wait", dict(normal_exit=False)), ("wait", dict(code=False)))
        for side, fields in changes:
            part = replace(getattr(self.obs, side), **fields)
            self.assertIs(self.verdict(replace(self.obs, **{side: part}), saved=GOLDEN),
                          m.Verdict.UNVERIFIED)

    def test_window_and_submission_order(self):
        self.assertIs(self.verdict(when=106), m.Verdict.SYNTHETIC_REPLAY)
        for tick in (105, 120, True, 107.0):
            self.assertIs(self.verdict(when=tick), m.Verdict.UNVERIFIED)
        for side, tick in (("archive", 99), ("before", 100), ("start", 101),
                           ("stdout", 102), ("wait", 106), ("stderr", 107)):
            part = replace(getattr(self.obs, side), tick=tick)
            self.assertIs(self.verdict(replace(self.obs, **{side: part})), m.Verdict.UNVERIFIED)

    def test_refusal_is_separate_and_cannot_expose_success_data(self):
        refused = replace(self.obs, stdout=replace(self.obs.stdout, raw=b""),
                          wait=replace(self.obs.wait, code=2))
        self.assertIs(self.verdict(refused), m.Verdict.REFUSAL)
        self.assertIs(self.verdict(replace(refused, stdout=self.obs.stdout)), m.Verdict.UNVERIFIED)
        self.assertIs(self.verdict(replace(refused, wait=self.obs.wait)), m.Verdict.UNVERIFIED)


if __name__ == "__main__":
    unittest.main()
