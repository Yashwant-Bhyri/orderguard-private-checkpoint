"""Tests of the adapter boundary, not the stock producer or signature algorithm."""

from copy import deepcopy
import unittest

from accept import sha, wire
from stock_binding import MAX_REPORT_BYTES, adapt_stock_read


def fixture_identity():
    return {
        "scope": {
            "tenantId": "T01", "bookId": "BOOK01", "ledgerId": "ab" * 16,
            "parentId": "fictional-parent", "mandateId": "paper-mandate",
            "sourceKeySha256": "9a" * 32,
        },
        "reviewId": "01" * 16, "orderId": "order-1", "clientOrderId": "client-1",
        "actionHash": "2b" * 32, "heldEvent": {"seq": 4, "hash": "3c" * 32},
        "exactNativeHead": {"seq": 7, "hash": "4d" * 32},
    }


class StockBinding(unittest.TestCase):
    def setUp(self):
        self.expected = fixture_identity()
        self.report = {
            "status": "verified_historical_hold",
            "identity": deepcopy(self.expected),
            "signature": "A" * 86,  # Format-only test input, not a verified signature.
            "actionAuthority": False,
        }

    def adapt(self, *, raw=None, code=0, pin=None, expected=None):
        captured = raw if raw is not None else wire(self.report) + b"\n"
        return adapt_stock_read(
            stdout=captured, exit_code=code,
            stdout_sha256=pin if pin is not None else sha(captured),
            expected_identity=expected if expected is not None else self.expected,
        )

    def assert_withheld(self, actual, reason):
        self.assertEqual(actual, {
            "status": "STOCK_BINDING_WITHHELD", "reason": reason,
            "binding": None, "authorizes_action": False,
        })

    def test_exact_binding_preserves_full_enrollment_and_head(self):
        got = self.adapt()
        self.assertEqual(got["status"], "STOCK_HISTORICAL_BINDING_MATCH")
        self.assertEqual(got["binding"], {
            "identity": {
                "tenant": "T01", "book": "BOOK01", "ledger_generation": "ab" * 16,
                "review_id": "01" * 16, "order_id": "order-1", "client_order_id": "client-1",
                "action_sha256": "2b" * 32, "held_seq": 4, "held_hash": "3c" * 32,
            },
            "stock_enrollment": {
                "parent_id": "fictional-parent", "mandate_id": "paper-mandate",
                "source_key_sha256": "9a" * 32,
            },
            "exact_native_head": {"seq": 7, "hash": "4d" * 32},
        })
        self.assertFalse(got["proves_current_hold_or_economics"])
        self.assertFalse(got["authorizes_action"])
        self.assertNotIn("proof", got)
        self.assertNotIn("native_acceptance", got)
        self.assertNotIn("signature", got)
        self.assertEqual(got["source_capture_sha256"], sha(wire(self.report) + b"\n"))

    def test_scope_book_ledger_mandate_parent_and_key_all_bind(self):
        for field, replacement in (
            ("tenantId", "T02"), ("bookId", "BOOK02"), ("ledgerId", "bc" * 16),
            ("parentId", "other-parent"), ("mandateId", "other-mandate"),
            ("sourceKeySha256", "8a" * 32),
        ):
            with self.subTest(field=field):
                self.report["identity"] = deepcopy(self.expected)
                self.report["identity"]["scope"][field] = replacement
                self.assert_withheld(self.adapt(), "STOCK_SCOPE_PIN_MISMATCH")

    def test_same_book_order_but_other_review_withholds(self):
        self.report["identity"]["reviewId"] = "02" * 16
        self.assert_withheld(self.adapt(), "STOCK_REVIEW_PIN_MISMATCH")

    def test_valid_false_freshness_and_shifted_bound_action_withhold(self):
        identity = self.report["identity"]
        identity["exactNativeHead"] = {"seq": 6, "hash": "f1" * 32}
        self.assert_withheld(self.adapt(), "STOCK_EXACT_HEAD_PIN_MISMATCH")
        identity["exactNativeHead"] = deepcopy(self.expected["exactNativeHead"])
        identity["exactNativeHead"]["hash"] = "2f" * 32
        self.assert_withheld(self.adapt(), "STOCK_EXACT_HEAD_PIN_MISMATCH")
        identity["exactNativeHead"] = deepcopy(self.expected["exactNativeHead"])
        identity["heldEvent"]["hash"] = "5e" * 32
        self.assert_withheld(self.adapt(), "STOCK_HELD_ACTION_PIN_MISMATCH")

    def test_missing_independent_pins_nonzero_and_either_side_wrong_shape(self):
        self.assert_withheld(self.adapt(expected={}), "INDEPENDENT_STOCK_PINS_REQUIRED")
        self.assert_withheld(self.adapt(pin="0" * 64), "STOCK_CAPTURE_PIN_MISMATCH")
        self.assert_withheld(self.adapt(code=-9), "STOCK_PROCESS_STATUS_UNVERIFIED")
        self.assert_withheld(self.adapt(code=1), "STOCK_REPORT_NOT_VERIFIED_HISTORICAL_HOLD")
        for invalid in (True, 1.0, 2**53, 8):
            with self.subTest(invalid=invalid):
                self.report["identity"]["heldEvent"]["seq"] = invalid
                self.assert_withheld(self.adapt(), "STOCK_REPORT_NOT_VERIFIED_HISTORICAL_HOLD")

    def test_stock_unavailable_keeps_identity_empty_and_fails_closed(self):
        raw = wire({"status": "unavailable", "identity": None, "actionAuthority": False})
        self.assert_withheld(self.adapt(raw=raw, code=1), "STOCK_READ_UNAVAILABLE")
        self.assert_withheld(self.adapt(raw=raw, code=2), "STOCK_READ_UNAVAILABLE")
        self.assert_withheld(self.adapt(raw=raw, code=0), "STOCK_REPORT_NOT_VERIFIED_HISTORICAL_HOLD")
        self.report["actionAuthority"] = 0
        self.assert_withheld(self.adapt(), "STOCK_REPORT_NOT_VERIFIED_HISTORICAL_HOLD")

    def test_size_duplicate_field_and_untrusted_extensions_withhold(self):
        self.assert_withheld(self.adapt(raw=b" " * (MAX_REPORT_BYTES + 1)), "STOCK_CAPTURE_UNAVAILABLE")
        self.assert_withheld(self.adapt(raw=b'{"status":"a","status":"b"}'), "STOCK_REPORT_MALFORMED")
        self.assert_withheld(self.adapt(raw=b"\xff"), "STOCK_REPORT_MALFORMED")
        self.report["identity"]["liveExposure"] = 9000
        self.assert_withheld(self.adapt(), "STOCK_REPORT_NOT_VERIFIED_HISTORICAL_HOLD")


if __name__ == "__main__":
    unittest.main()
