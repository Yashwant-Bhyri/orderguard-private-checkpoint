import hashlib
import importlib.util
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

D=Path(__file__).resolve().parent
s=importlib.util.spec_from_file_location("og_exec_handback_v1",D/"read.py")
m=importlib.util.module_from_spec(s);s.loader.exec_module(m)

def cli(*args):
    return json.loads(subprocess.check_output([sys.executable,"-I","-B",str(D/"read.py"),*args]))

class ExecutionEvidence(unittest.TestCase):
    def test_current_local_order_is_not_a_linked_correction(self):
        v=cli("native-order","--expected-original","paper-original")
        self.assertEqual(v["current_local_order_receipt"]["quantity"],40)
        self.assertEqual(v["current_local_order_receipt"]["local_receiver_event_seq"],1)
        self.assertEqual(v["evidence"]["checked"]["values"]["local_order_status"],"filled")
        self.assertIsNone(v["evidence"]["checked"]["values"]["original_execution_id"])
        self.assertIsNone(v["verified_execution_replacement"])
        self.assertIsNone(v["venue_outcome"])
        self.assertEqual(v["evidence"]["advisory"]["status"],"not_run")
        self.assertNotIn("38",v["draft"])
    def test_lower_number_names_no_execution_and_makes_no_release(self):
        v=cli("aggregate-only","--expected-original","paper-source-gap")
        x=v["evidence"]["checked"]["values"]
        self.assertEqual((x["prior_local_order_cumulative_units"],x["hypothetical_input_cumulative_units"]),(39,38))
        self.assertIsNone(v["current_local_order_receipt"])
        self.assertIsNone(v["corrected_execution_total"])
        self.assertIsNone(v["verified_execution_replacement"])
        self.assertIsNone(v["available_cash"])
        self.assertIsNone(v["current_working_units"])
        self.assertFalse(v["reader_applied_events"])
        self.assertIn("hypothetical",v["draft"])
    def test_no_join_or_exposure_on_original_mismatch(self):
        for branch, wrong in (("native-order","paper-source-gap"),("aggregate-only","paper-original")):
            with mock.patch.object(m,"pinned",side_effect=AssertionError("read before subject check")):
                v=m.read(branch,wrong)
            self.assertIsNone(v["scope"]);self.assertIsNone(v["evidence"])
            self.assertFalse(v["dispatch_allowed"])
    def test_named_predecessor_in_unenrolled_bytes_does_not_qualify(self):
        with tempfile.TemporaryDirectory() as td:
            copy=json.loads((m.GAP/"observation.json").read_bytes())
            copy.update(replaces_execution_id="convincing-reference",current_corrected_units=38)
            (Path(td)/"observation.json").write_text(json.dumps(copy))
            with mock.patch.object(m,"GAP",Path(td)):
                v=m.read("aggregate-only")
        self.assertEqual(v["status"],"not_established")
        self.assertIsNone(v["verified_execution_replacement"])
        self.assertIsNone(v["corrected_execution_total"])
    def test_physical_source_absent_does_not_republish_cached_fill(self):
        with tempfile.TemporaryDirectory() as td:
            d=Path(td); (d/"cases/clean").mkdir(parents=True)
            (d/"pins.txt").write_bytes((m.NATIVE/"pins.txt").read_bytes())
            (d/"cases/clean/review.json").write_bytes((m.NATIVE/"cases/clean/review.json").read_bytes())
            with mock.patch.object(m,"NATIVE",d):
                v=m.read("native-order")
            self.assertEqual(v["status"],"not_established")
            self.assertIsNone(v["current_local_order_receipt"])
    def test_fresh_immutable_wires(self):
        for branch,filename in (("native-order","native_view.json"),("aggregate-only","aggregate_view.json")):
            stdout=subprocess.check_output([sys.executable,"-I","-B",str(D/"read.py"),branch])
            self.assertEqual(stdout,(D/filename).read_bytes())
if __name__=="__main__":unittest.main()
