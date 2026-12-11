import json
import unittest
from dataclasses import replace

from .fixture_manifest import Comparison, ComparisonContext, ModeledRead, Status, compare, manifest_bytes
from .logical_fixture_oracle import SCOPES, TICK, digest, fixture_pins, wire


class TestFixtureManifest(unittest.TestCase):
    def setUp(self):
        self.manifest = manifest_bytes()
        self.pointer = digest(b"declared retained pointer")
        self.contexts = {}
        self.reads = {}
        for lane in ("complete", "lag"):
            lag = lane == "lag"
            c3, c4 = fixture_pins(lane)[2:]
            writer = c4 if lag else c3
            self.contexts[lane] = ComparisonContext(
                lane, SCOPES[lane], "attempt-1", "author", "observer", digest(self.manifest),
                self.pointer if lag else None,
            )
            self.reads[lane] = ModeledRead(
                lane, SCOPES[lane], "attempt-1", "observer", TICK,
                Status.PUBLICATION_LAG if lag else Status.RESOLVED,
                writer.committed_seq, writer.head_sha256, c3.committed_seq, c3.head_sha256,
                None if lag else c3.packet, c3.packet if lag else None, self.pointer if lag else None,
            )

    def check(self, lane, expected=Comparison.UNVERIFIED, supplied=None, context=None, manifest=None):
        self.assertIs(compare(self.contexts[lane] if context is None else context,
                              self.manifest if manifest is None else manifest,
                              self.reads[lane] if supplied is None else supplied), expected)

    def test_expected_metadata_is_canonical_and_not_packets(self):
        decoded = json.loads(self.manifest)
        self.assertEqual(wire(decoded), self.manifest)
        self.assertEqual(decoded["classification"], "expected_only_not_observed")
        self.assertEqual(decoded["protected_reopen"], "not_demonstrated")
        for row in decoded["lanes"]:
            for cut, pin in zip(row["cuts"], fixture_pins(row["lane"])):
                self.assertEqual(cut["full_packet_sha256"], digest(pin.packet))
                self.assertEqual(cut["receipt_sha256"], pin.receipt_sha256)
                self.assertNotIn("packet", cut)
        self.assertEqual(
            [[cut["purpose"] for cut in row["cuts"][1:]] for row in decoded["lanes"]],
            [["historical_completion", "expected_read_content", "hypothetical_negative_only"],
             ["historical_completion", "retained_publication_archive_frontier", "expected_writer_prefix_only"]],
        )

    def test_both_modeled_matches_and_no_read(self):
        self.check("complete", Comparison.MATCHED_MODELED_HEALTHY)
        self.check("lag", Comparison.MATCHED_MODELED_LAG)
        for lane in self.reads:
            self.assertIs(compare(self.contexts[lane], self.manifest, None), Comparison.UNVERIFIED)

    def test_authentic_logical_c4_and_historical_packets_never_current(self):
        for lane, read in self.reads.items():
            for pin in (fixture_pins(lane)[1], fixture_pins(lane)[3]):
                self.check(lane, supplied=replace(read, status=Status.RESOLVED, packet=pin.packet,
                                                  writer_seq=pin.committed_seq, writer_head=pin.head_sha256))
                self.check(lane, supplied=replace(read, packet=pin.packet))
        self.check("lag", supplied=replace(self.reads["lag"], status=Status.RESOLVED))

    def test_lag_needs_same_retained_pointer_archive_and_frontier(self):
        read = self.reads["lag"]
        for fields in ({"retained_pointer_sha256": None}, {"retained_pointer_sha256": digest(b"other")},
                       {"retained_archive": fixture_pins("complete")[2].packet},
                       {"retained_archive": fixture_pins("lag")[3].packet},
                       {"publication_head": fixture_pins("lag")[3].head_sha256}, {"writer_seq": 6}):
            self.check("lag", supplied=replace(read, **fields))

    def test_producer_case_attempt_and_pin_substitution_refused(self):
        for lane, read in self.reads.items():
            self.check(lane, context=replace(self.contexts[lane], producer="observer"))
            self.check(lane, context=replace(self.contexts[lane], manifest_sha256="0" * 64))
            for fields in ({"attempt": "elsewhere"}, {"effective_tick": 508}, {"witness": "author"},
                           {"scope": SCOPES["lag" if lane == "complete" else "complete"]}):
                self.check(lane, supplied=replace(read, **fields))
        mutated = json.loads(self.manifest)
        mutated["lanes"][0]["cuts"][3]["purpose"] = "expected_read_content"
        altered = wire(mutated)
        self.check("complete", manifest=altered,
                   context=replace(self.contexts["complete"], manifest_sha256=digest(altered)))


if __name__ == "__main__":
    unittest.main()
