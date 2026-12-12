from dataclasses import replace
from hashlib import sha256
import json
import unittest

from . import digest_domain_consumer as d
from .expected_handoff import artifact_bytes


def pin(text):
    return sha256(text.encode()).hexdigest()


def sample(lane):
    raw = artifact_bytes()
    fixture = next(x for x in json.loads(raw)["expected_comparisons"] if x["lane"] == lane)
    ctx = d.Context(lane, pin("attempt"), d.STOCK_REVISION,
                    tuple(fixture["scope"][k] for k in ("tenant", "book", "generation")))
    expected = d.SlotClaim("expected", "expected_artifact", "NO_LF", ctx, sha256(raw).hexdigest())
    enrolled_wires = tuple(d.SlotClaim("enrolled_wire_pin", domain, framing, ctx, pin(domain))
                           for domain, framing in d.WIRE_SLOTS)
    wires = tuple(replace(x, purpose="observed") for x in enrolled_wires)

    def claims(pins, slots):
        if pins is None:
            return None
        return tuple(d.SlotClaim("observed", domain, framing, ctx, pins[key])
                     for (domain, framing), key in zip(slots, ("receipt_sha256", "full_packet_sha256")))

    def cut(name):
        y = fixture[name]
        return y["seq"], y["head_sha256"]

    return (d.Enrollment(ctx, expected, enrolled_wires, 10, pin("custodian")), raw,
            d.Observation(ctx, 11, 12, pin("observer"), fixture["reply_tag"],
                          cut("writer_cut"), cut("published_cut"),
                          claims(fixture["current_receipt_pins"], d.CURRENT_SLOTS),
                          claims(fixture["retained_archive_receipt_pins"], d.ARCHIVE_SLOTS), wires))


class DigestDomainModelTests(unittest.TestCase):
    def test_complete_and_lag(self):
        for lane in ("complete", "lag"):
            with self.subTest(lane=lane):
                self.assertIs(d.compare(*sample(lane)), d.Decision.MATCHED_EXPECTATIONS_ONLY)

    def test_phases_are_not_interchangeable(self):
        e, r, o = sample("lag")
        for changed in (replace(o, current=o.archive), replace(o, archive=None),
                        replace(o, reply_tag="RESOLVED"), replace(o, writer=o.publication),
                        replace(o, publication=o.writer)):
            self.assertIs(d.compare(e, r, changed), d.Decision.WITHHOLD)

    def test_position_domain_purpose_and_framing_each_required(self):
        e, r, o = sample("complete")
        first, *rest = o.wires
        for changed in (replace(first, purpose="expected"), replace(first, framing="NO_LF"),
                        replace(first, domain="public_launcher_frame"), replace(first, sha256=o.current[1].sha256),
                        replace(first, context=replace(o.context, attempt=pin("another")))):
            self.assertIs(d.compare(e, r, replace(o, wires=(changed, *rest))), d.Decision.WITHHOLD)
        self.assertIs(d.compare(e, r, replace(o, wires=tuple(reversed(o.wires)))), d.Decision.WITHHOLD)

    def test_wire_pins_cannot_reuse_neighboring_digest(self):
        e, r, o = sample("complete")
        p, *others = e.wire_pins
        w, *remainder = o.wires
        manifest_pin = json.loads(r)["purpose_manifest_sha256"]
        for substituted in (e.expected_pin.sha256, o.current[1].sha256, others[-1].sha256, manifest_pin):
            self.assertIs(d.compare(replace(e, wire_pins=(replace(p, sha256=substituted), *others)), r,
                                    replace(o, wires=(replace(w, sha256=substituted), *remainder))),
                          d.Decision.WITHHOLD)

    def test_observation_order_roles_and_expected_artifact(self):
        e, r, o = sample("lag")
        for changed in (replace(o, created_tick=e.enrolled_tick), replace(o, observed_tick=o.created_tick),
                        replace(o, observer=e.custodian), replace(o, created_tick=True)):
            self.assertIs(d.compare(e, r, changed), d.Decision.WITHHOLD)
        alternate = r + b"\n"
        self.assertIs(d.compare(replace(e, expected_pin=replace(e.expected_pin, sha256=sha256(alternate).hexdigest())),
                                alternate, o), d.Decision.WITHHOLD)

    def test_enrollment_is_exact_scope_and_revision(self):
        e, r, o = sample("complete")
        for changed in (replace(o.context, revision="0" * 40),
                        replace(o.context, scope=("foreign", *o.context.scope[1:]))):
            self.assertIs(d.compare(replace(e, context=changed), r, replace(o, context=changed)), d.Decision.WITHHOLD)
        self.assertIs(d.compare(e, r, replace(o, current=o.current[:1])), d.Decision.WITHHOLD)
