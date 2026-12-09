import copy
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from trace_gate import audit, parse_file

def rows():
    # Handwritten control, independent of any harness implementation.
    def row(op,i,**x): return dict(v="og-sim-v0",op=op,seq=i,tenant="PRIVATE_TENANT",book="PRIVATE_BOOK",**x)
    inp=[row("begin",1,cap_cents=100,position_cents=0),row("event",2,id="A",kind="authority",active=True),
         row("event",3,id="Q",kind="quote",price_cents=5,asof_ms=1,max_age_ms=9),
         row("decision",4,request_id="PRIVATE_REQUEST",units=1,now_ms=2),row("event",5,id="U",kind="receipt",
              request_id="PRIVATE_REQUEST",state="unknown",cumulative_units=1),row("end",6)]
    rs=["scope_opened","authority_recorded","quote_recorded","within_cap_reserved","unverified_no_release","scope_closed"]
    out=[row(x['op'],n,status="decided" if n==4 else "ok",reason=rs[n-1],position_cents=0,
             reserved_cents=5 if n>=4 else 0,projected_cents=5 if n>=4 else 0) for n,x in enumerate(inp,1)]
    out[3].update(request_id="PRIVATE_REQUEST",verdict="ALLOW",evidence_ids=["A","Q"],packet_sha256="a"*64,
                  phases=[{"phase":"capture","result":"ok","sha256":"a"*64,"elapsed_ns":11}])
    return inp,out

class TraceTests(unittest.TestCase):
    def setUp(self): self.i,self.o=rows()
    def a(self): return audit(self.i,self.o)
    def err(self,k):
        r=self.a(); self.assertFalse(r["pass"]); self.assertIn(k,r["errors"]); self.assertIsNone(r["scoped_replay_sha256"])
    def test_clean(self):
        r=self.a(); self.assertTrue(r["pass"]); self.assertEqual(r["matched_decision_records"],1)
        self.assertEqual(r["unknown_receipts"]["unchanged_ledger"],1)
    def test_missing(self):
        self.o.pop(3);self.err("out_of_order_or_identity_mismatch")
    def test_duplicate(self):
        self.o.insert(3,copy.deepcopy(self.o[3]));self.err("extra_output")
    def test_tape_truncated_after_last_decision(self):
        self.i.pop();self.o.pop();self.err("unclosed_scope")
    def test_foreign_scope(self):
        self.i[2]["book"]=self.o[2]["book"]="OTHER_BOOK";self.err("unresolved_evidence_at_cut")
    def test_late_pointer(self):
        self.o[3]["evidence_ids"]=["U"];self.err("unresolved_evidence_at_cut")
    def test_cut_bound(self):
        self.i[3]["read_cut"]=2;self.err("unresolved_evidence_at_cut")
    def test_lost_evidence(self):
        self.o[3]["evidence_ids"]=[];self.err("implicit_evidence_gap")
    def test_missing_with_explicit_marker(self):
        self.o[3].update(verdict="HOLD",reason="noncurrent_read_cut",evidence_ids=[],packet_sha256=None,phases=[])
        self.assertTrue(self.a()["pass"])
    def test_duplicate_pointer(self):
        self.o[3]["evidence_ids"]=["A","A"];self.err("duplicate_evidence_id")
    def test_unknown_never_terminal(self):
        self.o[4]["status"]="filled";self.err("unknown_reported_as_terminal_or_ambiguous")
    def test_unknown_moves_funds(self):
        self.o[4].update(reserved_cents=0,projected_cents=0);self.err("unknown_moved_ledger")
    def test_unmeasured_unknown_not_noop(self):
        del self.o[4]["position_cents"];self.err("unknown_ledger_unmeasured")
    def test_digest_order_matters(self):
        before=self.a()["scoped_replay_sha256"];self.o[3]["evidence_ids"].reverse()
        self.assertTrue(self.a()["pass"]);self.assertNotEqual(before,self.a()["scoped_replay_sha256"])
    def test_timing_not_semantics(self):
        before=self.a()["scoped_replay_sha256"];self.o[3]["phases"][0]["elapsed_ns"]=999999;self.o[3]["queue_age_ns"]=0
        self.assertEqual(before,self.a()["scoped_replay_sha256"])
    def test_result_not_stripped_along_with_timing(self):
        before=self.a()["scoped_replay_sha256"];self.o[3]["phases"][0]["result"]="changed"
        self.assertNotEqual(before,self.a()["scoped_replay_sha256"])
    def test_not_zero_filled_or_reported_as_percentile(self):
        r=self.a()["timing"];self.assertEqual(r["queue_age"],{"available":0,"missing_or_not_applicable":1,"min_ns":None,"max_ns":None})
        self.assertEqual(r["capture"]["min_ns"],11);self.assertNotIn("p99",r["capture"])
    def test_no_sensitive_metric_labels(self):
        self.o[3]["reason"]="PRIVATE_REASON";r=self.a();self.assertTrue(r["pass"])
        self.assertEqual(r["decision_reasons"],{"OTHER":1});self.assertNotIn("PRIVATE_",json.dumps(r))
    def test_bool_isnt_duration(self):
        self.o[3]["queue_age_ns"]=True;self.err("invalid_timing")
    def test_double_json_key_rejected(self):
        with TemporaryDirectory() as tmp:
            p=Path(tmp)/"row";p.write_text('{"verdict":"ALLOW","verdict":"HOLD"}\n')
            with self.assertRaises(ValueError):list(parse_file(p))
    def test_false_capture(self):
        self.o[3]["phases"][0]["sha256"]="f"*64;self.err("capture_digest_mismatch")
    def test_no_test_no_green(self):
        self.assertFalse(audit([],[])["pass"])
    def test_replay_not_fresh_admission(self):
        r=copy.deepcopy(self.i[3]);r["seq"]=5
        v=copy.deepcopy(self.o[3]);v.update(seq=5,status="replayed",reason="historical_label_not_new_admission",replay_of_seq=4)
        for a,b in [(self.i,r),(self.o,v)]:
            for x in a[4:]:x["seq"]+=1
            a.insert(4,b)
        self.assertTrue(self.a()["pass"])
        self.o[4]["replay_of_seq"]=99;self.err("invalid_historical_pointer")
if __name__=="__main__": unittest.main()
