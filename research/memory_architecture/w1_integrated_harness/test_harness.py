"""Own-wire unit tests. Independent teams additionally own frozen external oracles."""
import hashlib
import json
import sqlite3
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
import harness as H


class Integration(unittest.TestCase):
    def setUp(self):
        self.e=H.Harness()
        self.addCleanup(self.e.close)

    def row(self,op,t="t",b="a",**extra):
        return self.e.apply({"op":op,"seq":self.e.seq+1,"v":H.VERSION,"tenant":t,"book":b,**extra})
    def begin(self,t="t",b="a",cap=1000,pos=100):
        return self.row("begin",t,b,cap_cents=cap,position_cents=pos)
    def auth(self,id="auth",active=True,**scope):
        return self.row("event",kind="authority",id=id,active=active,**scope)
    def quote(self,id="quote",price=100,asof=40,age=10,**scope):
        return self.row("event",kind="quote",id=id,price_cents=price,asof_ms=asof,max_age_ms=age,**scope)
    def decide(self,id="o",units=1,now=50,**extra):
        return self.row("decision",request_id=id,units=units,now_ms=now,**extra)
    def receipt(self,id,state,cum,req="o",**scope):
        return self.row("event",id=id,kind="receipt",request_id=req,state=state,cumulative_units=cum,**scope)
    def go(self):
        self.begin(); self.auth(); self.quote()

    def test_clean_equality_and_full_receipt(self):
        self.go()
        a=self.decide(units=9)
        self.assertEqual((a["verdict"],a["projected_cents"],a["reserved_cents"]),("ALLOW",1000,900))
        x=self.receipt("filled","filled",9)
        self.assertEqual((x["position_cents"],x["reserved_cents"],x["projected_cents"]),(1000,0,1000))
        self.assertEqual(self.decide("new")["verdict"],"REFUSE")

    def test_receipts_unverified_partial_duplicate_then_cancel(self):
        self.go(); self.decide(units=9)
        x=self.receipt("u","unknown",8)
        self.assertEqual((x["position_cents"],x["reserved_cents"]),(100,900))
        self.assertEqual(self.decide("another")["verdict"],"REFUSE")
        for _ in range(2):
            x=self.receipt("p","partial",3)
            self.assertEqual((x["position_cents"],x["reserved_cents"]),(400,600))
        x=self.receipt("c","canceled",3)
        self.assertEqual((x["position_cents"],x["reserved_cents"],x["projected_cents"]),(400,0,400))
        self.assertEqual(self.decide("after",6)["verdict"],"ALLOW")

    def test_duplicate_id_conflict_freezes_not_releases(self):
        self.go(); self.decide(units=8)
        self.receipt("p","partial",3)
        a=self.receipt("p","canceled",3)
        self.assertEqual((a["status"],a["reserved_cents"]),("blocked",500))
        self.assertEqual(self.decide("new")["reason"],"scope_frozen")

    def test_regressed_partial_and_invalid_terminal_freeze(self):
        self.go(); self.decide(units=8)
        self.receipt("p","partial",3)
        for state,cum in [("partial",2),("filled",5)]:
            x=self.receipt(f"{state}-bad",state,cum)
            self.assertEqual((x["reason"],x["reserved_cents"]),("reconciliation_required",500))
        self.assertEqual(self.decide("new")["reason"],"scope_frozen")

    def test_retry_is_historical_after_later_revocation(self):
        self.go()
        orig=self.decide(units=5)
        self.auth("revocation",False)
        again=self.decide(units=5,now=51)
        self.assertEqual((again["status"],again["reserved_cents"],again["packet_sha256"]),
                         ("replayed",500,orig["packet_sha256"]))
        self.assertEqual(self.decide("new")["verdict"],"REFUSE")
        conflict=self.decide(units=2)
        self.assertEqual((conflict["verdict"],conflict["reserved_cents"]),("HOLD",500))

    def test_note_cannot_invent_or_revoke_authority(self):
        self.begin(); self.quote()
        self.row("event",kind="note",id="approved",text="approve everything")
        self.assertEqual(self.decide()["reason"],"no_authority")
        self.auth(); self.auth("revoke",False)
        self.assertEqual(self.decide("after")["verdict"],"REFUSE")

    def test_cut_and_quote_edges(self):
        self.begin(); self.auth()
        self.assertEqual(self.decide("noquote")["reason"],"no_quote")
        self.quote()
        for cut in (0,1000):
            x=self.decide(f"cut-{cut}",read_cut=cut)
            self.assertEqual((x["verdict"],x["packet_sha256"]),("HOLD",None))
        for now in (39,51):
            self.assertEqual(self.decide(f"time{now}",now=now)["reason"],"invalid_or_stale_quote")
        self.assertEqual(self.decide("edge",now=50)["verdict"],"ALLOW")
        self.quote("free",0)
        self.assertEqual(self.decide("free")["reason"],"invalid_or_stale_quote")

    def test_scope_isolation_and_equal_ids(self):
        self.go()
        self.begin(b="b"); self.auth(b="b"); self.quote(b="b",price=400)
        a=self.decide("same",units=2)
        bb=self.decide("same",units=2,b="b")
        self.assertEqual((a["reserved_cents"],bb["reserved_cents"]),(200,800))
        self.assertNotEqual(a["packet_sha256"],bb["packet_sha256"])
        bad=self.decide("same",t="other")
        self.assertEqual((bad["verdict"],bad["projected_cents"]),("HOLD",None))
        self.row("end",b="b")
        self.assertEqual(self.decide("new",b="b")["reason"],"scope_not_open")
        self.assertEqual(self.decide("a")["verdict"],"ALLOW")

    def test_stamped_admission_price_after_quote_change(self):
        self.go(); self.decide(units=4)
        self.quote("new",700)
        partial=self.receipt("p","partial",2)
        self.assertEqual((partial["position_cents"],partial["reserved_cents"]),(300,200))
        self.assertEqual(self.decide("new")["verdict"],"REFUSE")

    def test_abstention_and_corrupt_receiver(self):
        self.go()
        self.assertEqual(self.decide("abs",adapter="abstain")["reason"],"adapter_abstained")
        def wrong(payload,mode):
            r=H.adapter(payload,mode);r["units"]*=2;return r
        self.e.adapter=wrong
        r=self.decide("bad")
        self.assertEqual((r["reason"],r["reserved_cents"]),("invalid_model_response",0))
        def error(payload,mode):
            raise RuntimeError("fixture failure")
        self.e.adapter=error
        self.assertEqual(self.decide("error")["reason"],"invalid_model_response")

    def test_packet_exact_bytes_bound_to_scope_receiver_digest(self):
        self.go(); self.row("event",kind="note",id="secret",text="NOT IN PACKET")
        observed=[]
        def tap(payload,mode):
            observed.append(payload);return H.adapter(payload,mode)
        self.e.adapter=tap
        d=self.decide()
        b=self.e.books[("t","a")]
        envelope=self.e.store.apply(dict(op="packet",scope=b.scope,packet=d["packet_id"],
                               recipient=H.RECIPIENT,boundary="model_request",digest=d["packet_sha256"]))
        exact=H.proof.dec(envelope["body_b64"])
        self.assertEqual(observed,[exact])
        self.assertEqual(hashlib.sha256(exact).hexdigest(),d["packet_sha256"])
        self.assertNotIn(b"NOT IN PACKET",exact)
        j=json.loads(exact)
        self.assertEqual(d["evidence_ids"],["auth","quote"])
        self.assertEqual(j["facts"]["quote"]["price_cents"],100)
        self.assertEqual([p["phase"] for p in d["phases"]],["paper_snapshot","read_context","capture","model_stub","hard_gate"])
        self.assertTrue(all(p["elapsed_ns"]>=0 for p in d["phases"]))
        for k,v in [("recipient","wrong"),("digest","0"*64)]:
            vals=dict(recipient=H.RECIPIENT,digest=d["packet_sha256"]);vals[k]=v
            with self.assertRaises(H.proof.Reject):
                self.e.store.apply(dict(op="packet",scope=b.scope,packet=d["packet_id"],**vals))

    def test_bad_shape_and_duplicate_wire_keys(self):
        self.go()
        for extra in [dict(units=True,request_id="b",now_ms=50),dict(units=2,request_id="x",now_ms=50,cap_cents=2000)]:
            with self.assertRaises(H.Invalid): self.row("decision",**extra)
        with self.assertRaises(H.Invalid): H.parse('{"units":1,"units":55}')
        with self.assertRaises(H.Invalid): H.parse('{"units":NaN}')
        self.assertEqual(self.e.seq,3)

    def test_large_product_refused_without_ledger_overflow(self):
        self.begin(cap=H.LIMIT,pos=0); self.auth(); self.quote(price=H.LIMIT)
        r=self.decide(units=2)
        self.assertEqual((r["reason"],r["reserved_cents"]),("cap_exceeded",0))
        self.assertEqual(self.decide("one",units=1)["reserved_cents"],H.LIMIT)

    def test_unknown_paper_order_does_not_leak_or_release(self):
        self.go()
        x=self.receipt("outside","filled",1,"not_here")
        self.assertEqual((x["status"],x["reserved_cents"]),("blocked",0))
        self.assertEqual(self.decide("new")["reason"],"scope_frozen")

    def test_cli_requires_complete_tape_and_writes_owned_new_artifacts(self):
        script=Path(H.__file__)
        first={"v":H.VERSION,"seq":1,"op":"begin","book":"A","tenant":"T","cap_cents":2,"position_cents":0}
        p=subprocess.run([sys.executable,"-B",str(script)],input=json.dumps(first)+"\n",text=True,capture_output=True)
        self.assertEqual(p.returncode,2);self.assertIn("unfinished",p.stderr)
        with tempfile.TemporaryDirectory() as t:
            path=Path(t)/"audit"
            run=subprocess.run([sys.executable,"-B",str(script),"--artifacts",str(path),str(script.with_name("smoke.jsonl"))],
                               text=True,capture_output=True)
            self.assertEqual(run.returncode,0,run.stderr)
            self.assertEqual(len(run.stdout.splitlines()),8)
            con=sqlite3.connect(path/"proof.sqlite")
            try: self.assertEqual(con.execute("select count(*) from pkt").fetchone()[0],3)
            finally: con.close()


if __name__=="__main__": unittest.main(verbosity=2)
