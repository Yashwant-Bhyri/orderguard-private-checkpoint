from dataclasses import replace
from unittest import TestCase

from .creation import (
    After, Attribution, Before, EnrolledAttempt, Identity, Insert, InsertKind,
    attribute_archive_creation,
)


class ArchiveCreationTests(TestCase):
    def setUp(self):
        self.key = Identity("book:violet", "case-one", "gen-one", "object-one", "journal-1", "a" * 64)
        self.enrolled = EnrolledAttempt(self.key, "attempt-1", "independent-reader", "archive-writer", "b" * 64)
        self.before = Before(self.key, "attempt-1", "independent-reader", 18, True, True)
        self.insert = Insert(
            self.key, "attempt-1", "archive-writer", 22, "event-22", "b" * 64,
            InsertKind.DURABLE_INDEX_INSERT, True,
        )
        self.after = After(
            self.key, "attempt-1", "independent-reader", 25, True, True, "b" * 64, "event-22"
        )
        self.records = (self.enrolled, self.before, self.insert, self.after)

    def rejects(self, placement, replacements):
        for replacement in replacements:
            with self.subTest(placement=placement, value=replacement):
                records = list(self.records)
                records[placement] = replacement
                self.assertIs(attribute_archive_creation(*records), Attribution.UNVERIFIED)

    def test_exact_ordered_observations_attribute_only_in_model(self):
        self.assertIs(attribute_archive_creation(*self.records), Attribution.ATTRIBUTED_MODEL)

    def test_unknown_incomplete_or_preexisting_cannot_count_as_prior_absence(self):
        self.rejects(1, [
            None, replace(self.before, complete=False), replace(self.before, index_absent=False),
            replace(self.before, index_absent=None), replace(self.before, complete=1),
        ])

    def test_ack_dedup_non_durable_and_non_typed_insert_are_not_insertion(self):
        self.rejects(2, [
            None, replace(self.insert, kind=InsertKind.ACKNOWLEDGEMENT),
            replace(self.insert, kind=InsertKind.IGNORE_OR_DEDUP),
            replace(self.insert, kind="DURABLE_INDEX_INSERT"), replace(self.insert, durable=False),
        ])

    def test_readback_not_reconstruction_and_binds_event_and_packet_domains(self):
        self.rejects(3, [
            None, replace(self.after, complete=False), replace(self.after, indexed=False),
            replace(self.after, packet_digest=self.key.inner_digest),
            replace(self.after, origin_event_id="other-event-with-same-bytes"),
        ])
        self.rejects(2, [replace(self.insert, packet_digest=self.key.inner_digest)])

    def test_every_identity_and_attempt_is_bound_at_each_boundary(self):
        for placement, original in enumerate(self.records[1:], 1):
            self.rejects(placement, [
                replace(original, attempt="different-attempt"),
                *(replace(original, identity=replace(self.key, **change)) for change in (
                    {"scope": "other-book"}, {"case": "other-case"}, {"generation": "other-gen"},
                    {"object_id": "other-object"}, {"lineage": "other-journal"},
                    {"inner_digest": "c" * 64},
                )),
            ])

    def test_lineage_order_excludes_equal_reversed_and_non_integer_sequence(self):
        self.rejects(1, [replace(self.before, seq=22), replace(self.before, seq=23)])
        self.rejects(2, [replace(self.insert, seq=25), replace(self.insert, seq=26)])
        self.rejects(3, [replace(self.after, seq=True), replace(self.after, seq=25.0)])

    def test_observer_is_enrolled_and_distinct_from_writer(self):
        self.rejects(0, [replace(self.enrolled, observer=self.enrolled.writer)])
        self.rejects(1, [replace(self.before, observer="substitute")])
        self.rejects(2, [replace(self.insert, writer=self.enrolled.observer)])
        self.rejects(3, [replace(self.after, observer=self.enrolled.writer)])
