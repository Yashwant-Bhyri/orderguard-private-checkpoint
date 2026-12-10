"""Synthetic receiver-only evidence withdrawal. No native or deployed policy."""
from dataclasses import replace
from unittest.mock import patch
import unittest

from test_occurrence import digest, resolve, wire
from test_source_revision import (
    OLD, NEW, OLD_EXPECTED, NEW_EXPECTED, OLD_REQUEST, NEW_REQUEST, SOURCE, TEXT,
)


def screen(packet, wire_pin, request, eligibility, enrolled, originals):
    """Host selects a current eligibility snapshot out of band. No fallback."""
    if not all(eligibility.get((request, key)) == "active" for key in request.required):
        return "unavailable", None
    return resolve(packet, wire_pin, request, enrolled, originals)


def offer(request, occurrence):
    return {"request": vars(request).copy(),
            "occurrences": {"root": {**vars(occurrence), "quote": TEXT}}}


class ReceiverOnlyWithdrawal(unittest.TestCase):
    def setUp(self):
        self.packet = offer(NEW_REQUEST, NEW_EXPECTED)
        self.raw = wire(self.packet)
        self.pin = digest(self.raw)
        self.enrolled = {"root": NEW_EXPECTED}
        self.sources = {(SOURCE, "r1"): OLD, (SOURCE, "r2"): NEW}
        self.sibling = replace(NEW_REQUEST, review="review-independent")
        self.open = {(req, "root"): "active" for req in (NEW_REQUEST, OLD_REQUEST, self.sibling)}
        self.withdrawn = {**self.open, (NEW_REQUEST, "root"): "withdrawn"}

    def target(self, eligibility, originals=None):
        return screen(self.packet, self.pin, NEW_REQUEST, eligibility, self.enrolled,
                      self.sources if originals is None else originals)

    def test_same_verified_bytes_withheld_after_receiver_only_withdrawal(self):
        self.assertEqual(self.target(self.open), ("verified", self.raw))
        # No packet, pin, source version/bytes, request, or knowledge-cut change.
        self.assertEqual(self.target(self.withdrawn), ("unavailable", None))
        self.assertEqual(resolve(self.packet, self.pin, NEW_REQUEST, self.enrolled, self.sources),
                         ("verified", self.raw))  # Upstream proof is still usable.
        self.assertEqual(wire(self.packet), self.raw)
        self.assertEqual(self.target(self.withdrawn), ("unavailable", None))

    def test_withdrawn_unknown_and_missing_have_the_same_outward_shape(self):
        with patch(__name__ + ".resolve", side_effect=AssertionError("unexpected source resolution")):
            for eligibility in (self.withdrawn, {**self.open, (NEW_REQUEST, "root"): "unknown"}, {}):
                self.assertEqual(self.target(eligibility), ("unavailable", None))

    def test_explicit_archive_and_independent_sibling_remain_exact(self):
        for request, original in ((OLD_REQUEST, OLD_EXPECTED), (self.sibling, NEW_EXPECTED)):
            packet = offer(request, original)
            raw = wire(packet)
            exact = ("verified", raw)
            for route in (self.open, self.withdrawn):
                self.assertEqual(screen(packet, digest(raw), request, route,
                                        {"root": original}, self.sources), exact)
        self.assertEqual(self.target(self.withdrawn), ("unavailable", None))

    def test_withdrawn_required_appendix_prevents_even_the_active_root_read(self):
        request = replace(NEW_REQUEST, required=("appendix", "root"))
        appendix_body = "Appendix: Café: 15".encode("utf-8")
        start = len("Appendix: ".encode("utf-8"))
        appendix = replace(NEW_EXPECTED, source="fixture/appendix", source_digest=digest(appendix_body),
                           start=start, end=len(appendix_body))
        packet = offer(request, NEW_EXPECTED)
        packet["occurrences"]["appendix"] = {**vars(appendix), "quote": TEXT}
        raw = wire(packet)
        pin = digest(raw)
        active = {(request, key): "active" for key in request.required}
        withdrawn = {**active, (request, "appendix"): "withdrawn"}
        enrolled = {"root": NEW_EXPECTED, "appendix": appendix}
        reads = []

        class Originals(dict):
            def get(self, key):
                reads.append(key)
                return super().get(key)

        sources = Originals({**self.sources, (appendix.source, appendix.revision): appendix_body})
        self.assertEqual(screen(packet, pin, request, active, enrolled, sources), ("verified", raw))
        self.assertCountEqual(reads, [(appendix.source, appendix.revision), (SOURCE, "r2")])
        reads.clear()
        self.assertEqual(screen(packet, pin, request, withdrawn, enrolled, sources), ("unavailable", None))
        self.assertEqual(reads, [])

    def test_active_eligibility_does_not_cure_missing_source_or_bad_pin(self):
        self.assertEqual(self.target(self.open, {(SOURCE, "r1"): OLD}), ("unavailable", None))
        self.assertEqual(screen(self.packet, "0" * 64, NEW_REQUEST, self.open,
                                self.enrolled, self.sources), ("rejected", None))


if __name__ == "__main__":
    unittest.main()
