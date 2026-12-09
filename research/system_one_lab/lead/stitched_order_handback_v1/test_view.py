"""Test only downstream normalization/provenance; do not call the producer/venue or grade core's receipts."""
import json
from pathlib import Path
import subprocess
import sys
import unittest
from unittest.mock import patch
from importlib.util import module_from_spec, spec_from_file_location

D = Path(__file__).resolve().parent
_spec = spec_from_file_location("orderguard_stitched_handback_test_target", D / "project.py")
_subject = module_from_spec(_spec)
_spec.loader.exec_module(_subject)
PINS, SEND_SHA, SOURCE = _subject.PINS, _subject.SEND_SHA, _subject.SOURCE
project, read_case = _subject.project, _subject.read_case

class Checks(unittest.TestCase):
    def test_same_identity_differs_only_on_receiver_read_and_relevant_draft(self):
        out=[]
        for arm in ("unknown","held"):
            b=subprocess.check_output([sys.executable,"-I","-B",str(D/"project.py"),arm,
                                        "--expected-book","LAB-A","--expected-original","paper-original"])
            self.assertEqual(b,(D/(arm+"_view.json")).read_bytes());out.append(json.loads(b))
        unknown,held=out
        self.assertEqual(unknown["caller_intent"],held["caller_intent"])
        self.assertEqual(unknown["sdk_handback"],held["sdk_handback"])
        self.assertEqual(held["sdk_handback"]["local_fixture_handoffs"],1)
        self.assertIsNone(unknown["local_receiver"])
        self.assertEqual(held["local_receiver"]["reservation_in_usd_cents"],40000)
        self.assertEqual(held["local_receiver"]["status_at_cut"],"held")
        self.assertEqual([x["unsent_draft_check"]["supported_local_order_sentences"] for x in out],[0,1])
        for arm,r in zip(("unknown","held"),out):
            for k in ("original_ack","remaining_working_units","owner_delivery","venue_outcome"):self.assertIsNone(r[k])
            for k in ("may_resend","permission","performed_lookup"):self.assertIs(r[k],False)
            self.assertEqual(r["checked_vs_advisory"]["checked"]["evidence_receipts"],[PINS[arm],SEND_SHA])
            self.assertEqual(r["checked_vs_advisory"]["advisory"]["status"],"not_run")

    def test_public_operator_stitched_dispatch_exact_and_legacy_unchanged(self):
        public=D.parent/"uncertain_submission_handback/operator_read.py"
        for arm in ("held","unknown"):
            raw=subprocess.check_output([sys.executable,"-I","-B",str(public),"stitched",arm])
            self.assertEqual(raw,(D/(arm+"_view.json")).read_bytes())
        wrong=json.loads(subprocess.check_output([sys.executable,"-I","-B",str(public),"stitched","held","--expected-original","wrong"]))
        self.assertEqual(wrong["status"],"unavailable")
        self.assertIsNone(wrong["caller_intent"])
        for flag, expected in [
            (["mapper"],public.parent/"observed.json"),
            (["recovery","anchored"],D.parent/"durable_attempt_handback/anchored_view.json"),
            (["recovery","unknown"],D.parent/"durable_attempt_handback/unknown_view.json"),
            (["recovery","anchored-local-unavailable"],D.parent/"durable_attempt_handback/anchored_local_unavailable_view.json")]:
            raw=subprocess.check_output([sys.executable,"-I","-B",str(public),*flag])
            self.assertEqual(json.loads(raw),json.loads(expected.read_bytes()))

    def test_foreign_or_detached_do_not_join(self):
        sent=(SOURCE/"send.json").read_bytes();held=(SOURCE/"held.json").read_bytes();unknown=(SOURCE/"unknown.json").read_bytes()
        # A whole-receipt pin must fail even if the material fields still look plausible.
        for v in (project("held",sent.replace(b"OutcomeUnconfirmed",b"OutcomeConfirmed"),held),
                  project("held",sent,unknown),project("unknown",b"{}",unknown),
                  project("held",sent,held,expected_book="not-in-scope"),project("held",sent,held,expected_original="another-original")):
            self.assertEqual(v["status"],"unavailable");self.assertIsNone(v["caller_intent"])
            self.assertIsNone(v["local_receiver"]);self.assertFalse(v["may_resend"])

    def test_display_cannot_trigger_sender_or_model(self):
        def no(*a,**k):raise AssertionError("unexpected IO")
        with patch("socket.socket.connect",side_effect=no),patch("subprocess.Popen",side_effect=no),patch("sqlite3.connect",side_effect=no):
            self.assertEqual(read_case("held")["status"],"same_paper_receiver_held")
            self.assertEqual(read_case("unknown")["status"],"original_known_paper_disposition_unavailable")
        for m in ("orderguard_guard.broker","orderguard_mcp.core","orderguard_trade.gateway"):self.assertNotIn(m,sys.modules)

if __name__=="__main__":unittest.main()
