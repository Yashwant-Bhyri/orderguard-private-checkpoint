from dataclasses import replace
from hashlib import sha256
import unittest

from .prep_argv_model import (
    Approval, Enrolled, Measurement, ObservedInvocation, RecordBinding, Slot,
    Template, approval_digest, measurement_digest, resolve_argv, template_digest,
)


def pin(text):
    return sha256(text.encode()).hexdigest()


def fixture():
    py, entry = "/synthetic/runtime/python", "/synthetic/source/producer.py"
    record, approval = "/synthetic/custody/measured", "/synthetic/custody/approved"
    args = (py, "-I", "-S", "-B", entry, "--admission-record", Slot.RECORD,
            "--admission-sha256", Slot.RECORD_PIN, "--prep-approval", Slot.APPROVAL,
            "--prep-approval-sha256", Slot.APPROVAL_PIN)
    template = Template(args, pin("sealed interpreter"), pin("sealed entry"))
    tp = template_digest(template)
    measurement = Measurement(tp, pin("admission 7"), pin("prep scope"), pin("independent observer"),
                              pin("immutable selected objects"))
    mp = measurement_digest(measurement)
    approval_facts = Approval(tp, mp, measurement.admission, measurement.scope,
                              pin("separate approving owner"), pin("closed effects"))
    ap = approval_digest(approval_facts)
    rr = RecordBinding(record, pin("measured file object"), pin("custodian A"), mp)
    ar = RecordBinding(approval, pin("approved file object"), pin("custodian B"), ap)
    enrollment = Enrolled(tp, mp, ap, measurement.admission, measurement.scope, measurement.issuer,
                          approval_facts.issuer, measurement.frozen_selection, approval_facts.effect_scope, rr, ar)
    exact = (py, "-I", "-S", "-B", entry, "--admission-record", record, "--admission-sha256", mp,
             "--prep-approval", approval, "--prep-approval-sha256", ap)
    return dict(template=template, measurement=measurement, approval=approval_facts,
                enrolled=enrollment, observed=ObservedInvocation(exact, measurement.frozen_selection, rr, ar))


class ArgvModelTests(unittest.TestCase):
    def setUp(self):
        self.objects = fixture()

    def decide(self, **changes):
        return resolve_argv(**(self.objects | changes))

    def test_exact_vector_resolves_in_original_order(self):
        self.assertEqual(self.decide(), self.objects["observed"].argv)

    def test_missing_mislabeled_swapped_duplicate_or_extra_slots_deny(self):
        template = self.objects["template"]
        for index, value in ((6, "record-locator"), (8, Slot.APPROVAL_PIN),
                             (10, Slot.RECORD), (12, None)):
            changed = template.argv[:index] + (value,) + template.argv[index+1:]
            self.assertIsNone(self.decide(template=replace(template, argv=changed)))
        for argv in (template.argv[:-1], template.argv + ("--extra",)):
            self.assertIsNone(self.decide(template=replace(template, argv=argv)))

    def test_approval_pin_does_not_feed_measurement_or_template(self):
        template, measurement = self.objects["template"], self.objects["measurement"]
        initial = template_digest(template), measurement_digest(measurement)
        approval = self.objects["approval"]
        alternative = replace(approval, effect_scope=pin("different effects"))
        self.assertNotEqual(approval_digest(approval), approval_digest(alternative))
        self.assertEqual((template_digest(template), measurement_digest(measurement)), initial)
        self.assertIsNone(self.decide(approval=alternative))

    def test_recomputed_records_do_not_replace_independent_pins(self):
        approval, enrolled = self.objects["approval"], self.objects["enrolled"]
        wrong = replace(approval, measurement_pin=pin("unrelated measurement"))
        ap = approval_digest(wrong)
        relocated = replace(enrolled.approval, content_pin=ap)
        # Even independently supplied updated approval pin cannot accept
        # approval for a different measurement than the selected record.
        self.assertIsNone(self.decide(approval=wrong, enrolled=replace(enrolled, approval_pin=ap, approval=relocated)))
        self.assertIsNone(self.decide(measurement=replace(self.objects["measurement"], scope=pin("other scope"))))

    def test_same_pathname_does_not_substitute_wrong_custody_or_object(self):
        observed = self.objects["observed"]
        for field in ("object_identity", "custody_identity", "content_pin"):
            changed = replace(observed.record, **{field: pin("unrelated " + field)})
            self.assertIsNone(self.decide(observed=replace(observed, record=changed)))
        self.assertIsNone(self.decide(observed=replace(observed, frozen_selection=pin("changed source"))))

    def test_role_and_locator_aliases_are_not_enrollment(self):
        settled = self.objects["enrolled"]
        for field, value in (("locator", settled.record.locator), ("object_identity", settled.record.object_identity)):
            approved = replace(settled.approval, **{field: value})
            vector = self.objects["observed"]
            if field == "locator":
                vector = replace(vector, argv=vector.argv[:10] + (value,) + vector.argv[11:])
            self.assertIsNone(self.decide(enrolled=replace(settled, approval=approved),
                                          observed=replace(vector, approval=approved)))
        self.assertIsNone(self.decide(enrolled=replace(settled, approver=settled.measurer)))
        approved = replace(settled.approval, locator="/synthetic/./custody/approved")
        self.assertIsNone(self.decide(enrolled=replace(settled, approval=approved)))

    def test_no_match_for_partial_bad_order_or_lookalike_final_vector(self):
        observed = self.objects["observed"]
        for argv in (observed.argv[:-1], observed.argv[::-1], observed.argv + ("--extra",),
                     observed.argv[:12] + (pin("other approval"),)):
            self.assertIsNone(self.decide(observed=replace(observed, argv=argv)))

    def test_fixed_entry_identity_cannot_be_replaced_without_new_template(self):
        template = self.objects["template"]
        self.assertIsNone(self.decide(template=replace(template, entry_identity=pin("other entry"))))
        self.assertIsNone(self.decide(template=replace(template, argv=(
            "/synthetic/runtime/../runtime/python", *template.argv[1:]))))
