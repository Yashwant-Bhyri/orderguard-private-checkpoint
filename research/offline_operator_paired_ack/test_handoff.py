"""Synthetic composition checks only; no execution or authorization surface."""

from dataclasses import replace
from hashlib import sha256
from io import BytesIO
import json
import unittest
from unittest.mock import patch

from ..offline_operator_wire.synthetic_custody import DisposableSlot, Member, Seal
from .handoff import PairedReviewerHandoff, pair_manifest


def _json(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":")).encode("ascii")


def _member(raw):
    return Member(len(raw), sha256(raw).hexdigest())


def _data(*, case="healthy", run="fiction-ct3", observed_case=None, ambiguous=False):
    teardown = _json({"schema": "og.synthetic-teardown-observation/v1", "case": case, "run": run,
                      "raw": "private-scratch-record"})
    obs = _json({"schema": "og.private-observations/v2", "state": "observations_only",
                 "case": observed_case or case, "run": run,
                 "teardown_receipt_sha256": _member(teardown).sha256, "raw": "private-work"})
    if ambiguous:
        obs = b'{"nested":[{"k":1,"k":2}],' + obs[1:]
    return Seal(run, case, "fixture-sender", "independent-reviewer", _member(obs), _member(teardown)), (obs, teardown)


class TestPairedHandoff(unittest.TestCase):
    def test_exact_fresh_pair_from_independent_reader_once(self):
        s, raw = _data()
        with DisposableSlot(s) as slot:
            self.assertIsNone(slot.offer(s.sender, *(BytesIO(x) for x in raw)))
            reader = slot.reader()
            called = []

            def reopen(peer, expected):
                called.append((peer, expected))
                return reader.reopen(peer, expected)

            hand = PairedReviewerHandoff(s, reopen)
            self.assertEqual(hand.offer.digest, _member(pair_manifest(s)).sha256)
            self.assertEqual(hand.offer.length, len(pair_manifest(s)))
            self.assertNotIn(b"private-work", pair_manifest(s))
            self.assertNotIn(b"private-scratch-record", pair_manifest(s))
            self.assertTrue(hand.confirm(s.reviewer, hand.offer))
            self.assertFalse(hand.confirm(s.reviewer, hand.offer))
            self.assertEqual(called, [(s.reviewer, s)])

    def test_wrong_peer_or_exact_type_and_fields_never_read(self):
        s, raw = _data()
        called = []
        hand = PairedReviewerHandoff(s, lambda *x: (called.append(x), raw)[1])
        self.assertFalse(hand.confirm(s.sender, hand.offer))
        for ack in (None, {}, replace(hand.offer, run_id="other"), replace(hand.offer, digest="x"*64),
                    replace(hand.offer, challenge="x"*64), replace(hand.offer, length=True),
                    replace(hand.offer, challenge="😀"*64)):
            with self.subTest(ack=type(ack)):
                self.assertFalse(hand.confirm(s.reviewer, ack))
        self.assertFalse(called)
        self.assertTrue(hand.confirm(s.reviewer, hand.offer))

    def test_early_echo_or_missing_readback_spends_no_retry(self):
        s, raw = _data()
        with DisposableSlot(s) as slot:
            hand = PairedReviewerHandoff(s, slot.reader().reopen)
            self.assertFalse(hand.confirm(s.reviewer, hand.offer))
            slot.offer(s.sender, *(BytesIO(x) for x in raw))
            self.assertFalse(hand.confirm(s.reviewer, hand.offer))

    def test_both_exact_members_and_scope(self):
        s, raw = _data()
        for other in (None, (raw[0],), (raw[0], b""), (raw[0], raw[1] + b"\n"),
                      (bytearray(raw[0]), raw[1]), (raw[1], raw[0]), list(raw), _data(case="lag")[1]):
            with self.subTest(other_type=type(other)):
                hand = PairedReviewerHandoff(s, lambda *_, other=other: other)
                self.assertFalse(hand.confirm(s.reviewer, hand.offer))

    def test_ambiguous_or_wrong_scope_even_when_hashes_enrolled(self):
        for s, raw in (_data(ambiguous=True), _data(observed_case="foreign")):
            with self.subTest(s=s):
                hand = PairedReviewerHandoff(s, lambda *_: raw)
                self.assertFalse(hand.confirm(s.reviewer, hand.offer))

    def test_cancel_before_or_during_read_and_no_retry(self):
        s, raw = _data()
        called = []
        hand = PairedReviewerHandoff(s, lambda *x: (called.append(x), raw)[1])
        hand.cancel()
        self.assertFalse(hand.confirm(s.reviewer, hand.offer))
        self.assertFalse(called)

        def reopen(*args):
            called.append(args)
            during.cancel()
            return raw

        during = PairedReviewerHandoff(s, reopen)
        self.assertFalse(during.confirm(s.reviewer, during.offer))
        self.assertFalse(during.confirm(s.reviewer, during.offer))
        self.assertEqual(len(called), 1)

    def test_expiry_before_and_during_read(self):
        s, raw = _data()
        called = []
        with patch("research.offline_operator_paired_ack.handoff.monotonic", side_effect=[0, 2]):
            expired = PairedReviewerHandoff(s, lambda *x: called.append(x), ttl=1)
            self.assertFalse(expired.confirm(s.reviewer, expired.offer))
        self.assertFalse(called)
        with patch("research.offline_operator_paired_ack.handoff.monotonic", side_effect=[0, 0, 2]):
            expired = PairedReviewerHandoff(s, lambda *x: (called.append(x), raw)[1], ttl=1)
            self.assertFalse(expired.confirm(s.reviewer, expired.offer))
            self.assertFalse(expired.confirm(s.reviewer, expired.offer))
        self.assertEqual(len(called), 1)


if __name__ == "__main__":
    unittest.main()
