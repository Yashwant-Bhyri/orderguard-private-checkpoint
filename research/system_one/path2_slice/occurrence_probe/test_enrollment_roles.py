"""Fixture-only check of two separately pinned record roles, not an identity system."""
from dataclasses import asdict, dataclass, replace
from unittest.mock import patch
import unittest

from test_occurrence import digest, resolve, wire
from test_source_revision import (
    NEW, NEW_EXPECTED, NEW_REQUEST, OLD, OLD_EXPECTED, OLD_REQUEST, SOURCE, TEXT,
)


@dataclass(frozen=True)
class Record:
    role: str
    subject: str
    decision: str


def record_pin(record):
    return digest(wire(asdict(record)))


def subject_for(request, occurrence, packet_pin):
    """Bind roles to the same typed request, exact descriptor and candidate."""
    return digest(wire({"request": asdict(request), "occurrence": asdict(occurrence),
                        "packet": packet_pin}))


def locally_admitted(record, expected_pin, role, subject, decision):
    return (isinstance(record, Record) and record_pin(record) == expected_pin
            and (record.role, record.subject, record.decision) == (role, subject, decision))


def screen(packet, packet_pin, request, occurrence, originals, *,
           source_record, receiver_record, source_pin, receiver_pin):
    # The fictional host supplies distinct expected pins independently of the offer.
    subject = subject_for(request, occurrence, packet_pin)
    if not locally_admitted(source_record, source_pin, "source", subject, "current"):
        return "unavailable", None
    if not locally_admitted(receiver_record, receiver_pin, "receiver", subject, "enrolled"):
        return "unavailable", None
    return resolve(packet, packet_pin, request, {"root": occurrence}, originals)


class EnrollmentRoles(unittest.TestCase):
    def setUp(self):
        self.request, self.occurrence = NEW_REQUEST, NEW_EXPECTED
        self.packet = {"request": asdict(self.request),
                       "occurrences": {"root": {**asdict(self.occurrence), "quote": TEXT}}}
        self.raw = wire(self.packet)
        self.packet_pin = digest(self.raw)
        self.subject = subject_for(self.request, self.occurrence, self.packet_pin)
        self.source = Record("source", self.subject, "current")
        self.receiver = Record("receiver", self.subject, "enrolled")
        self.source_pin, self.receiver_pin = record_pin(self.source), record_pin(self.receiver)
        self.originals = {(SOURCE, "r1"): OLD, (SOURCE, "r2"): NEW}

    def attempt(self, source, receiver, *, source_pin=None, receiver_pin=None):
        return screen(self.packet, self.packet_pin, self.request, self.occurrence, self.originals,
                      source_record=source, receiver_record=receiver,
                      source_pin=source_pin or self.source_pin,
                      receiver_pin=receiver_pin or self.receiver_pin)

    def test_valid_pair_preserves_wire_and_each_record_is_valid_in_its_own_role(self):
        self.assertNotEqual(self.source_pin, self.receiver_pin)
        for record in (self.source, self.receiver):
            self.assertTrue(locally_admitted(record, record_pin(record), record.role,
                                            self.subject, record.decision))
        self.assertEqual(self.attempt(self.source, self.receiver), ("verified", self.raw))

    def test_neither_valid_record_can_fill_the_other_role(self):
        with patch(__name__ + ".resolve", side_effect=AssertionError("unexpected source read")):
            for source, receiver in ((self.source, None), (None, self.receiver),
                                     (self.source, self.source), (self.receiver, self.receiver)):
                self.assertEqual(self.attempt(source, receiver), ("unavailable", None))
            # Even deliberate valid-hash provisioning in the wrong lane can't cure the role.
            self.assertEqual(self.attempt(self.source, self.source, receiver_pin=self.source_pin),
                             ("unavailable", None))
            self.assertEqual(self.attempt(self.receiver, self.receiver, source_pin=self.receiver_pin),
                             ("unavailable", None))

    def test_approval_of_old_subject_does_not_cover_new_revision(self):
        old = {"request": asdict(OLD_REQUEST),
               "occurrences": {"root": {**asdict(OLD_EXPECTED), "quote": TEXT}}}
        prior = replace(self.receiver, subject=subject_for(OLD_REQUEST, OLD_EXPECTED,
                                                          digest(wire(old))))
        with patch(__name__ + ".resolve", side_effect=AssertionError("unexpected source read")):
            self.assertTrue(locally_admitted(prior, record_pin(prior), "receiver", prior.subject,
                                            "enrolled"))
            self.assertEqual(self.attempt(self.source, prior, receiver_pin=record_pin(prior)),
                             ("unavailable", None))

    def test_pinned_receiver_withdrawal_cannot_be_overridden_by_older_approval(self):
        withdrawn = replace(self.receiver, decision="withdrawn")
        current_host_pin = record_pin(withdrawn)
        with patch(__name__ + ".resolve", side_effect=AssertionError("unexpected source read")):
            self.assertEqual(self.attempt(self.source, withdrawn, receiver_pin=current_host_pin),
                             ("unavailable", None))
            self.assertEqual(self.attempt(self.source, self.receiver, receiver_pin=current_host_pin),
                             ("unavailable", None))

    def test_receiver_approval_cannot_restore_a_source_owner_withdrawal(self):
        withdrawn = replace(self.source, decision="withdrawn")
        with patch(__name__ + ".resolve", side_effect=AssertionError("unexpected source read")):
            self.assertEqual(self.attempt(withdrawn, self.receiver, source_pin=record_pin(withdrawn)),
                             ("unavailable", None))


if __name__ == "__main__":
    unittest.main()
