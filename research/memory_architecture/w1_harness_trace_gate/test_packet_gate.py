import copy
import json
from pathlib import Path
import sqlite3
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from packet_gate import packet_audit
from run_gate import HARNESS
from test_trace_gate import rows

class PacketFaults(unittest.TestCase):
    def setUp(self):
        self.tmp=TemporaryDirectory();self.addCleanup(self.tmp.cleanup)
        tmp=Path(self.tmp.name)
        i,_=rows()
        fixture="".join(json.dumps(r)+"\n" for r in i)
        p=subprocess.run([sys.executable,"-B",str(HARNESS),"--artifacts",str(tmp/"archive")],capture_output=True,
                         text=True,input=fixture,timeout=15,check=True)
        self.out=[json.loads(x) for x in p.stdout.splitlines()]
        self.db=tmp/"archive"/"proof.sqlite"
    def a(self):return packet_audit(self.out,self.db)
    def test_archived_control(self):
        r=self.a();self.assertTrue(r["pass"]);self.assertEqual(r["resolved_span_references_including_repeats"],2)
    def test_wrong_logged_order_even_if_local_refs_are_valid(self):
        self.out[3]["evidence_ids"].reverse()
        self.assertIn("logged_order_not_captured_order",self.a()["errors"])
    def test_packet_from_another_book(self):
        self.out[3]["book"]="OTHER";self.assertIn("missing_scoped_packet",self.a()["errors"])
    def test_independent_digest_not_self_report(self):
        with sqlite3.connect(self.db) as db: db.execute("update pkt set b=b||' '")
        # Preserve BLOB storage class to model arbitrary corrupt bytes, not a schema change.
        with sqlite3.connect(self.db) as db: db.execute("update pkt set b=cast(b as blob)")
        self.assertIn("packet_bytes_digest_mismatch",self.a()["errors"])
    def test_damaged_source_detected_even_when_packet_untouched(self):
        with sqlite3.connect(self.db) as db: db.execute("update src set b=cast(b||' ' as blob) where occ='A'")
        self.assertIn("source_digest_mismatch",self.a()["errors"])
if __name__=="__main__":unittest.main()
