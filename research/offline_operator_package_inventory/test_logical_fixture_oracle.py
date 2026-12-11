from dataclasses import replace
import hashlib
import json
import unittest

from .logical_fixture_oracle import SCOPES, Ref, _logical, fixture_pins, input_events, verify_pins


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


class LogicalFixtureTests(unittest.TestCase):
    def test_known_two_book_heads(self):
        for label, c1, c4 in (
            ("complete", "a9613b5e280a8f7b64cc45003d6b6b3fb8dd4698b27fa6cbae69e1a29bb518f7",
             "15c9d92158377cd7e14bad7c8ed007d17af6b32c8a7daa22bc34e5250bcc1ee5"),
            ("lag", "8a32154e3f26ee45ad093b69c0dfa098248c8d7ba1024bba682c90ed2a1822ed",
             "b491b8bd641f02f8ead94d8a06251a2d48f383d2884b8f2a0b6212522c0f2107"),
        ):
            with self.subTest(label=label):
                pins = fixture_pins(label)
                self.assertEqual(tuple(p.committed_seq for p in pins), (2, 4, 6, 8))
                self.assertEqual((pins[0].head_sha256, pins[-1].head_sha256), (c1, c4))

    def test_recorded_cut_order_and_exact_utf8(self):
        for label in SCOPES:
            for phase, pin in enumerate(fixture_pins(label)):
                packet = json.loads(pin.packet)
                flow, decision = packet["required"]
                self.assertEqual([flow["seq"], decision["seq"]], [phase * 2 + 1, phase * 2 + 2])
                self.assertEqual((flow["start"], flow["end"]), (11, 15))
                self.assertEqual((decision["start"], decision["end"]), (9, 28))
                self.assertEqual(packet["cut"]["effective_tick"], 507)
                self.assertFalse(packet["authorizes_action"])
                self.assertEqual(packet.pop("receipt_sha256"), pin.receipt_sha256)
                self.assertEqual(sha(json.dumps(packet, sort_keys=True, separators=(",", ":"),
                                                ensure_ascii=False).encode("utf-8")), pin.receipt_sha256)
                self.assertEqual(sha(pin.packet), pin.full_packet_sha256)
                self.assertNotEqual(pin.receipt_sha256, pin.full_packet_sha256)

    def test_same_words_different_full_source(self):
        events = input_events("lag")
        altered = (replace(events[0], body=events[0].body + b" corrected suffix"), *events[1:])
        pins = _logical(SCOPES["lag"], altered)
        self.assertEqual(json.loads(pins[0].packet)["required"][0]["quote"], "30 L")
        self.assertNotEqual(pins[0].head_sha256, fixture_pins("lag")[0].head_sha256)
        self.assertNotEqual(pins[-1].full_packet_sha256, fixture_pins("lag")[-1].full_packet_sha256)
        self.assertFalse(verify_pins("lag", pins))

    def test_same_phase_scoped_refs_and_latest_predecessor(self):
        events = input_events("lag")
        for index, altered in (
            (3, replace(events[3], requires=(Ref(SCOPES["lag"], 1),))),
            (3, replace(events[3], requires=(Ref(SCOPES["complete"], 3),))),
            (4, replace(events[4], supersedes=Ref(SCOPES["lag"], 1))),
            (3, replace(events[3], scope=SCOPES["complete"])),
            (0, replace(events[0], start=10)),
            (0, replace(events[0], body=events[0].body + b"\xff")),
        ):
            with self.subTest(index=index):
                with self.assertRaises(ValueError):
                    _logical(SCOPES["lag"], (*events[:index], altered, *events[index + 1:]))

    def test_exact_acceptance_refuses_swaps_relabels_or_adjacent_digest(self):
        lag = fixture_pins("lag")
        self.assertTrue(verify_pins("lag", lag))
        self.assertFalse(verify_pins("lag", fixture_pins("complete")))
        self.assertFalse(verify_pins("lag", (*lag[:3], replace(lag[2], committed_seq=8))))
        self.assertFalse(verify_pins("lag", (*lag[:3], replace(lag[-1], full_packet_sha256=lag[-1].receipt_sha256))))
        self.assertFalse(verify_pins("lag", (*lag[:3], replace(lag[-1], packet=lag[-1].packet + b"\n"))))
