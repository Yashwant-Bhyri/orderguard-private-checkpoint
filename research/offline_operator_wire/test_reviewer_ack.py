from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
from unittest.mock import patch
import unittest

from .reviewer_ack import ReceiptAcknowledgement


class ReceiptAcknowledgementTests(unittest.TestCase):
    def test_exact_review_ack_and_no_writes_or_public_result(self):
        receipt = ReceiptAcknowledgement("run-1", "reviewer-1", b"synthetic private bytes")
        offer = receipt.offer
        wrong = (replace(offer, run_id="other"), replace(offer, digest="a" * 64),
                 replace(offer, length=offer.length + 1), replace(offer, challenge="é" * 64))
        self.assertFalse(receipt.acknowledge("not-the-reviewer", offer))
        for attempt in wrong:
            self.assertFalse(receipt.acknowledge("reviewer-1", attempt))
        self.assertTrue(receipt.acknowledge("reviewer-1", offer))
        self.assertFalse(receipt.acknowledge("reviewer-1", offer))

    def test_duplicate_equivalent_bytes_do_not_ack_different_offer(self):
        first = ReceiptAcknowledgement("run-1", "reviewer-1", b"same")
        second = ReceiptAcknowledgement("run-1", "reviewer-1", b"same")
        self.assertEqual(first.offer.digest, second.offer.digest)
        self.assertFalse(second.acknowledge("reviewer-1", first.offer))
        with ThreadPoolExecutor(max_workers=2) as pool:
            tasks = [pool.submit(second.acknowledge, "reviewer-1", second.offer) for _ in range(2)]
        self.assertEqual(sum(f.result() for f in tasks), 1)

    def test_cancel_or_time_limit_blocks_late_ack(self):
        with patch("research.offline_operator_wire.reviewer_ack.monotonic", side_effect=[1, 3]):
            receipt = ReceiptAcknowledgement("run-1", "reviewer-1", b"synthetic", ttl=2)
            self.assertFalse(receipt.acknowledge("reviewer-1", receipt.offer))
        receipt = ReceiptAcknowledgement("run-2", "reviewer-1", b"synthetic")
        receipt.abandon()
        self.assertFalse(receipt.acknowledge("reviewer-1", receipt.offer))

    def test_rejects_empty_or_over_limit_offer(self):
        for data in (b"", b"x" * (1024 * 1024 + 1), bytearray(b"x")):
            with self.assertRaises(ValueError):
                ReceiptAcknowledgement("run-1", "reviewer-1", data)
