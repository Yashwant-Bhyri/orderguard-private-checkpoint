import json
import subprocess
import sys
import unittest
from pathlib import Path
from unittest.mock import patch
from project import D, FILES, SRC, read, view

OP = D.parent/"uncertain_submission_handback/operator_read.py"

def run(*args):
    return subprocess.check_output([sys.executable,"-I","-B",str(OP),*args],text=True)

class Test(unittest.TestCase):
    def test_fresh_operator_becomes_read_only_presenter(self):
        a=json.loads(run("recovery","anchored","--expected-book","A","--expected-original","paper-40"))
        b=json.loads(run("recovery","unknown"))
        self.assertEqual(a["caller_intent"]["proposed"]["quantity"],40)
        self.assertEqual(a["local_paper_record"]["status_at_cut"],"held")
        self.assertEqual(a["local_paper_record"]["caused_by_this_capture"],"not_established")
        self.assertEqual(a["reader_lookups_reported"],1)
        self.assertEqual(b["reader_lookups_reported"],0)
        self.assertIsNone(b["caller_intent"]);self.assertIsNone(b["local_paper_record"])
        for x in (a,b):
            self.assertIsNone(x["original_ack"]);self.assertIsNone(x["venue_outcome"])
            self.assertIsNone(x["remaining_working_units"]);self.assertIsNone(x["cash_available"])
            self.assertIs(x["permission"],False);self.assertIs(x["may_resend"],False)
            self.assertEqual(x["operator_reads_made_against_store_or_venue"],0)
            self.assertEqual(x["checked_vs_advisory"]["advisory"]["status"],"not_run")

    def test_foreign_query_and_unregistered_or_altered_output_disclose_no_id(self):
        a=json.loads(run("recovery","anchored","--expected-book","B"))
        b=json.loads(run("recovery","unknown","--expected-original","paper-40"))
        raw=(SRC/FILES["anchored"][0]).read_bytes()
        with patch("socket.socket.connect",side_effect=AssertionError("no network")),patch("subprocess.run",side_effect=AssertionError("no lookup")):
            for v in (a,b,view("anchored",raw.replace(b'"held"',b'"sent"')),view("unknown",raw),view("anchored",b'{}')):
                self.assertEqual(v["status"],"unavailable");self.assertIsNone(v["caller_intent"])
                self.assertNotIn("paper-40",json.dumps(v));self.assertFalse(v["may_resend"])
            self.assertEqual(read("anchored")["status"],"bound_original_with_separate_paper_observation")

    def test_same_anchor_survives_unavailable_independent_receiver(self):
        initial=(SRC/FILES["anchored"][0]).read_bytes()
        degraded=(SRC/FILES["anchored-local-unavailable"][0]).read_bytes()
        self.assertEqual(json.loads(initial)["caller"],json.loads(degraded)["caller"])
        warm=json.loads(run("recovery","anchored","--expected-book","A","--expected-original","paper-40"))
        cold=json.loads(run("recovery","anchored-local-unavailable","--expected-book","A","--expected-original","paper-40"))
        self.assertEqual(warm["caller_intent"],cold["caller_intent"])
        self.assertEqual(cold["status"],"bound_original_receiver_evidence_unavailable")
        self.assertIsNone(cold["local_paper_record"])
        self.assertIsNone(cold["reader_lookups_reported"])
        self.assertEqual(cold["checked_vs_advisory"]["checked"]["values"],dict(eligible_original_from_this_read=True,reader_lookups_reported=None,native_paper_status=None))
        self.assertIsNone(cold["original_ack"]);self.assertIsNone(cold["remaining_working_units"])
        self.assertIsNone(cold["venue_outcome"]);self.assertIs(cold["may_resend"],False)
        self.assertEqual(json.loads(run("recovery","anchored-local-unavailable","--expected-book","B"))["status"],"unavailable")

    def test_mapper_remains_unchanged_and_not_joined(self):
        self.assertEqual(json.loads(run("mapper")),json.loads((OP.parent/"observed.json").read_bytes()))

if __name__=="__main__":unittest.main()
