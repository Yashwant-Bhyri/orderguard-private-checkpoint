from dataclasses import replace
import unittest

from ..system_one_recipient_stdio.recipient import digest, wire
from .quote_projection_model import Kind, LagEvidence, classify


SCOPE = {"tenant": "fixture", "book": "greenhouse", "generation": "g2"}
RUN = "synthetic-irrigation"
REVIEW = "valve-review"
LAG = LagEvidence(RUN, tuple(SCOPE[k] for k in ("tenant", "book", "generation")),
                  8, "a" * 64, 6, "b" * 64, True, "PUBLICATION_LAG", False, None)


def fixture(quote="12 L", *, sequence=6):
    status = "CURRENT_EVIDENCE_UNAVAILABLE" if quote is None else "VERIFIED_PICKUP"
    base = {"scope": SCOPE, "review": REVIEW, "job_id": "job-two", "notice_id": "9" * 64, "status": status}
    view = dict(base, schema="og.system-one-pickup-view/v1", job_status="pending",
                evidence_only=True, authorizes_action=False)
    enroll = dict(base, run_id=RUN, current_cut=None, required=[], source_text={})
    if quote is None:
        view["message"] = "current evidence unavailable"
    else:
        cut = {"scope": SCOPE, "committed_seq": sequence, "effective_tick": 21, "head_sha256": "b" * 64}
        rows = []
        for seq, text, q, claim, kind in (
            (5, "🌱§ flow: " + quote, quote, "flow", "source"),
            (6, "status: recheck", "recheck", REVIEW, "decision"),
        ):
            raw, shown = text.encode(), q.encode()
            start = raw.index(shown)
            arrival = "occurrence-" + str(seq)
            enroll["source_text"][arrival] = text
            rows.append(dict(seq=seq, claim_key=claim, source_sha256=digest(raw), start=start,
                             end=start + len(shown), quote=q, span_sha256=digest(shown),
                             arrival_id=arrival, producer="garden", kind=kind))
        packet = {"schema": "orderguard.decision-memory.route/v1", "status": "RESOLVED", "cut": cut,
                  "roots": [REVIEW], "required": rows, "optional": [], "optional_truncated": False,
                  "authorizes_action": False}
        packet["receipt_sha256"] = digest(wire(packet))
        view.update(historical_completion={"status": "historical", "receipt": {}}, current_cut=cut,
                    current_proof=packet, changed_source=rows[0], source_byte_ranges_independently_checked=True)
        enroll.update(current_cut=cut, required=rows)
    blob = wire(view)
    enroll["wire_sha256"] = digest(blob)
    return blob, enroll


class ProjectionTests(unittest.TestCase):
    def test_exact_ascii_passes(self):
        blob, enroll = fixture()
        result = classify(blob, enroll, RUN)
        self.assertIs(result.kind, Kind.VERIFIED_PUBLIC)
        self.assertEqual(result.public["required"][0], {"start": 13, "end": 17, "quote": "12 L"})

    def test_exact_unicode_private_public_withholds_not_lag(self):
        blob, enroll = fixture("12\u202fL")
        result = classify(blob, enroll, RUN, lineage=LAG)
        self.assertIs(result.kind, Kind.QUOTE_PROJECTION_REFUSAL)
        self.assertEqual(result.private["required"][0]["quote"], "12\u202fL")
        self.assertEqual(result.private["required"][0]["end"], 19)
        self.assertEqual(result.diagnostic, "TERMINAL_RESULT_UNVERIFIED")
        self.assertIsNone(result.public)

    def test_second_terminal_failure_remains_generic(self):
        blob, enroll = fixture("12\u202fL", sequence=2**53)
        result = classify(blob, enroll, RUN)
        self.assertIs(result.kind, Kind.TERMINAL_UNVERIFIED)
        self.assertEqual(result.diagnostic, "TERMINAL_RESULT_UNVERIFIED")
        self.assertIsNone(result.public)

    def test_private_byte_broken_and_wrong_scope(self):
        blob, enroll = fixture("12\u202fL")
        wrong = dict(enroll, scope=dict(SCOPE, book="sibling"))
        self.assertIs(classify(blob, wrong, RUN).kind, Kind.PRIVATE_UNVERIFIED)
        wrong = dict(enroll, source_text=dict(enroll["source_text"], **{"occurrence-5": "🌱§ flow: 12 L"}))
        self.assertIs(classify(blob, wrong, RUN).kind, Kind.PRIVATE_UNVERIFIED)

    def test_proof_free_unavailable_requires_separate_lag_evidence(self):
        blob, enroll = fixture(None)
        self.assertIs(classify(blob, enroll, RUN).kind, Kind.UNATTRIBUTED_UNAVAILABLE)
        result = classify(blob, enroll, RUN, lineage=LAG)
        self.assertIs(result.kind, Kind.MODELED_PUBLICATION_LAG)
        self.assertNotIn("required", result.public)
        for wrong in (replace(LAG, writer_seq=6), replace(LAG, scope=("fixture", "wrong", "g2")),
                      replace(LAG, packet_present=True), replace(LAG, receipt_sha256="c" * 64),
                      replace(LAG, published_in_writer_prefix=False), replace(LAG, run_id="earlier")):
            with self.subTest(wrong=wrong):
                self.assertIs(classify(blob, enroll, RUN, lineage=wrong).kind, Kind.UNATTRIBUTED_UNAVAILABLE)
