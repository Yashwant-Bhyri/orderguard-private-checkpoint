import hashlib
import unittest

from research.offline_operator_wire.boundary import BoundaryFailure, WirePins, deliver_one


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


class BoundaryTests(unittest.TestCase):
    def setUp(self):
        self.pickup = b'{"example":"pickup"}\n'
        self.view = b'{"example":"view"}'
        self.display = b'{"example":"display"}'
        self.pins = WirePins(sha(self.pickup), sha(self.view), sha(self.display))

    def unexpected(self, *args):
        self.fail("downstream stage should not run")

    def test_passes_actual_outputs_unchanged_once(self):
        seen = []
        def accept(raw, marker, result):
            seen.append((marker, raw))
            return result
        out = deliver_one(self.pins, lambda: self.pickup,
                          lambda raw: accept(raw, "view", self.view),
                          lambda raw: accept(raw, "display", self.display))
        self.assertIs(seen[0][1], self.pickup)
        self.assertIs(seen[1][1], self.view)
        self.assertEqual([name for name, _ in seen], ["view", "display"])
        self.assertIs(out, self.display)

    def test_missing_lf_refuses_even_with_matching_digest(self):
        raw = self.pickup.rstrip(b"\n")
        pins = WirePins(sha(raw), self.pins.system_one, self.pins.display)
        with self.assertRaisesRegex(BoundaryFailure, "^PICKUP_WIRE_UNVERIFIED$"):
            deliver_one(pins, lambda: raw, self.unexpected, self.unexpected)

    def test_reframed_or_altered_view_stops_before_receiver(self):
        for raw in (self.view + b"\n", self.view + b" ", b"x" * 131073):
            with self.subTest(size=len(raw)), self.assertRaisesRegex(
                BoundaryFailure, "^SYSTEM_ONE_WIRE_UNVERIFIED$"
            ):
                deliver_one(self.pins, lambda: self.pickup, lambda _: raw, self.unexpected)

    def test_altered_display_returns_no_view(self):
        with self.assertRaisesRegex(BoundaryFailure, "^DISPLAY_WIRE_UNVERIFIED$"):
            deliver_one(self.pins, lambda: self.pickup, lambda _: self.view, lambda _: b"wrong")

    def test_bad_pin_stops_before_pickup(self):
        with self.assertRaisesRegex(BoundaryFailure, "^UNVERIFIED_ENROLLMENT$"):
            deliver_one(WirePins("untrusted", self.pins.system_one, self.pins.display),
                        self.unexpected, self.unexpected, self.unexpected)
