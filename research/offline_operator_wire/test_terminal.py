import copy
import hashlib
import json
import unittest

from research.offline_operator_wire.boundary import BoundaryFailure
from research.offline_operator_wire.terminal import REFUSAL, terminal_result


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


FRAME = b'{"fixture":"inert"}'
RUN = "fictional-run"
IDS = dict(scope={"book": "off-screen"}, review="private-review",
           job_id="private-job", notice_id="private-notice")


def case(status, code=0):
    display = dict(IDS, schema="og.system-one-recipient.display/v1", job_status="pending",
                   status=status, evidence_only=True, authorizes_action=False)
    enrolled = dict(IDS, run_id=RUN, wire_sha256=sha(FRAME), status=status)
    if status == "VERIFIED_PICKUP":
        payload = dict(current_cut={"committed_seq": 6, "effective_tick": 507},
                       required=[{"start": 4, "end": 8, "quote": "12 L", "internal": "a"},
                                 {"start": 0, "end": 3, "quote": "tap", "internal": "b"}])
        display.update(payload)
        enrolled.update(payload)
    elif status == "CURRENT_EVIDENCE_UNAVAILABLE":
        display["message"] = "current evidence unavailable"
    else:
        display = dict(REFUSAL)
    stage = dict(phase="deliver", callbacks=2, ticket="fresh", new_native_calls=1,
                 retained_results_visible=0, native_call_ids=["fresh"], callback_seen_tool_call_ids=["fresh"],
                 callback_role="tool", callback_tool="fixture_view", callback_body_bytes=len(FRAME),
                 callback_body_sha256=sha(FRAME), native_output_sha256=sha(FRAME),
                 display=display, recipient=dict(ingress=dict(run_id=RUN, bytes_read=len(FRAME),
                 input_sha256=sha(FRAME)), run_id=RUN, exit=code, accepted_ingress_equal=(code == 0), display=display))
    stage["recipient"]["stdout_sha256"] = sha(json.dumps(
        display, sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode())
    return enrolled, dict(run_id=RUN, schema="og.offline-opencode-view-transport/v1", mode="deliver",
                          sessions=1, native_calls=1, kernel_loopback_denied=True, stages=[stage])


class TerminalTests(unittest.TestCase):
    def test_only_allowed_fields(self):
        _, card = terminal_result(FRAME, RUN, *case("VERIFIED_PICKUP"))
        self.assertEqual(card["required"], [{"start": 4, "end": 8, "quote": "12 L"},
                                           {"start": 0, "end": 3, "quote": "tap"}])
        self.assertEqual(set(card), {"headline", "committed_seq", "effective_tick", "required"})

    def test_pending_and_refusal_are_not_launch_failures(self):
        for status, code, headline in [
            ("CURRENT_EVIDENCE_UNAVAILABLE", 0, "Pending · current evidence unavailable."),
            ("WITHHELD_UNVERIFIED", 2, "Evidence withheld."),
        ]:
            _, card = terminal_result(FRAME, RUN, *case(status, code))
            self.assertEqual(card, {"headline": headline})

    def test_no_card_on_mismatched_exit_or_missing_child(self):
        enrollment, transport = case("CURRENT_EVIDENCE_UNAVAILABLE")
        for changed in ({"exit": 2}, {"run_id": "old"}, {"stdout_sha256": "0" * 64}):
            modified = copy.deepcopy(transport)
            modified["stages"][0]["recipient"].update(changed)
            with self.assertRaises(BoundaryFailure):
                terminal_result(FRAME, RUN, enrollment, modified)
        transport["stages"][0]["recipient"] = None
        with self.assertRaises(BoundaryFailure):
            terminal_result(FRAME, RUN, enrollment, transport)

    def test_fresh_callback_must_bind_the_requested_frame(self):
        enrollment, transport = case("VERIFIED_PICKUP")
        transport["stages"][0]["callback_seen_tool_call_ids"] = ["old"]
        with self.assertRaises(BoundaryFailure):
            terminal_result(FRAME, RUN, enrollment, transport)

    def test_confirmed_receipt_with_unsafe_quote_is_not_rewritten(self):
        enrollment, transport = case("VERIFIED_PICKUP")
        stage = transport["stages"][0]
        stage["display"]["required"][0].update(quote="x\u202ey", end=9)
        stage["recipient"]["stdout_sha256"] = sha(json.dumps(
            stage["display"], sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode())
        with self.assertRaises(BoundaryFailure):
            terminal_result(FRAME, RUN, enrollment, transport)
