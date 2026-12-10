"""Synthetic-only r1→r2 re-enrollment; no change to the occurrence verifier."""
from dataclasses import replace
import unittest

from test_occurrence import Occurrence, Request, digest, resolve, wire


# These host expectations are frozen separately from all candidate offers.
TEXT = "Café: 15"
QUOTE = TEXT.encode("utf-8")
SOURCE = "fixture/charter"
OLD = "資料\nintended:\nCafé: 15\n".encode("utf-8")
NEW = "資料\narchived:\nCafé: 15\n追記\nintended:\nCafé: 15\n".encode("utf-8")
OLD_RANGE = (17, 26)
NEW_RANGE = (44, 53)
OLD_REQUEST = Request("fictional/revision", "review-7", "root", 46, 5, ("root",))
NEW_REQUEST = replace(OLD_REQUEST, knowledge_cut=6)
OLD_EXPECTED = Occurrence(SOURCE, "r1", digest(OLD), *OLD_RANGE, digest(QUOTE))
NEW_EXPECTED = Occurrence(SOURCE, "r2", digest(NEW), *NEW_RANGE, digest(QUOTE))


class RevisionEnrollment(unittest.TestCase):
    def setUp(self):
        self.sources = {(SOURCE, "r1"): OLD, (SOURCE, "r2"): NEW}
        self.assertEqual(OLD[slice(*OLD_RANGE)], QUOTE)
        self.assertEqual(NEW[slice(*OLD_RANGE)], QUOTE)
        self.assertEqual(NEW[slice(*NEW_RANGE)], QUOTE)
        self.assertNotEqual(OLD_RANGE, NEW_RANGE)

    def attempt(self, request, offered, expected_request, enrolled, sources=None):
        packet = {"request": vars(request),
                  "occurrences": {"root": {**vars(offered), "quote": TEXT}}}
        raw = wire(packet)
        outcome = resolve(packet, digest(raw), expected_request, {"root": enrolled},
                          self.sources if sources is None else sources)
        return outcome, raw

    def test_new_cut_does_not_let_old_revision_follow_automatically(self):
        # Equal request, scope, cut, quote and valid transport: revision tuple is the failure.
        actual, _ = self.attempt(NEW_REQUEST, NEW_EXPECTED, NEW_REQUEST, OLD_EXPECTED)
        self.assertEqual(actual, ("rejected", None))

    def test_stale_range_in_new_source_even_when_it_contains_the_same_quote(self):
        stale = replace(NEW_EXPECTED, start=OLD_RANGE[0], end=OLD_RANGE[1])
        actual, _ = self.attempt(NEW_REQUEST, stale, NEW_REQUEST, NEW_EXPECTED)
        self.assertEqual(actual, ("rejected", None))

    def test_fresh_enrollment_cannot_display_older_revision_as_current(self):
        actual, _ = self.attempt(NEW_REQUEST, OLD_EXPECTED, NEW_REQUEST, NEW_EXPECTED)
        self.assertEqual(actual, ("rejected", None))

    def test_only_new_enrollment_passes_and_old_archive_is_unchanged(self):
        old_before, old_raw = self.attempt(OLD_REQUEST, OLD_EXPECTED, OLD_REQUEST, OLD_EXPECTED,
                                           {(SOURCE, "r1"): OLD})
        new, new_raw = self.attempt(NEW_REQUEST, NEW_EXPECTED, NEW_REQUEST, NEW_EXPECTED)
        old_after, _ = self.attempt(OLD_REQUEST, OLD_EXPECTED, OLD_REQUEST, OLD_EXPECTED)
        self.assertEqual(new, ("verified", new_raw))
        self.assertEqual(old_before, ("verified", old_raw))
        self.assertEqual(old_before, old_after)
        self.assertNotEqual(old_raw, new_raw)

    def test_missing_new_original_is_unavailable_not_an_archive_fallback(self):
        actual, _ = self.attempt(NEW_REQUEST, NEW_EXPECTED, NEW_REQUEST, NEW_EXPECTED,
                                 {(SOURCE, "r1"): OLD})
        self.assertEqual(actual, ("unavailable", None))


if __name__ == "__main__":
    unittest.main()
