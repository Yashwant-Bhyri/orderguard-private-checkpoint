"""Fixture tests and red-team-the-checker controls; never import candidate components."""
import itertools,json,unittest
from collections import Counter
from copy import deepcopy
from pathlib import Path
from campaign import stream,wire,codec,SEEDS,at
import audit
D=Path(__file__).resolve().parent
class CampaignTests(unittest.TestCase):
    def test_frozen_wire(self):
        got=list(wire(stream(SEEDS[0],"correction",181,0)))
        self.assertEqual(b"".join(map(codec,got)),(D/"wire-exact.jsonl").read_bytes())
        self.assertEqual(len(got),30)
        self.assertEqual([i["seq"] for i in got],list(range(1,31)))
    def test_pair_changes_only_one_ticket(self):
        for slots in (0,5):
            a=stream(SEEDS[0],"correction",181,slots);b=stream(SEEDS[0],"control",181,slots)
            diff=[]
            for x,y in itertools.zip_longest(a,b):
                if x!=y:diff.append((x["source_id"],y["source_id"],x["fixture_seq"],y["fixture_seq"]))
            self.assertEqual(len(diff),1)
            self.assertEqual(diff[0][:2],("ticket-50","ticket-50"))
            self.assertEqual(diff[0][2],diff[0][3])
    def test_reads_proof_confined_and_faults_loud(self):
        a=list(stream(SEEDS[0],"correction",181,0));b=list(stream(SEEDS[0],"control",181,0))
        self.assertTrue(audit.checks(a,"correction")["passed"]);self.assertTrue(audit.checks(b,"control")["passed"])
        self.assertFalse(audit.checks(a,"control")["passed"])
        receipt=next(r for r in a if r["source_id"]=="duty-receipt")
        receipt["tenant"]="T99";self.assertFalse(audit.checks(a,"correction")["passed"])
    def test_background_variability_monotonicity_and_mix(self):
        a=list(stream(SEEDS[0],"correction",2,500));b=list(stream(SEEDS[1],"correction",2,500))
        self.assertNotEqual(a,b);self.assertEqual(a, list(stream(SEEDS[0],"correction",2,500)))
        bg=[r for r in a if r["source_id"].startswith("bg-")]
        self.assertEqual(len(bg),1000); self.assertEqual(len({r["actor"] for r in bg}),32)
        self.assertEqual(Counter(r["kind"] for r in bg[:20]),dict(market_reference=14,document=3,reconciliation=2,control_notice=1))
        self.assertEqual([r["observed_ms"] for r in bg[:500]],list(range(at(0,"00:00")+1000, at(0,"00:00")+1000+500*172000,172000)))
    def test_synthetic_checker_mutants_not_candidate(self):
        i=list(audit.read(D/"wire-exact.jsonl"));ex=iter(json.loads((D/"expected_wire.json").read_text())["decisions"])
        stub=[]
        for row in i:
            r=dict(op=row["op"],seq=row["seq"],scope=[row["tenant"],row["book"]],status="ok")
            if r["op"]=="decision":
                _,_,_,r["verdict"],r["reserved_cents"],r["projected_cents"]=next(ex)
            stub.append(r)
        self.assertTrue(audit.audit_wire(i,stub)["passed"])
        for field,value in [("verdict","ALLOW"),("reserved_cents",0),("projected_cents",100000),("scope",["T01","A"])]:
            mutant=deepcopy(stub);idx=next(k for k,row in enumerate(i) if row.get("request_id")=="O5")
            mutant[idx][field]=value
            self.assertFalse(audit.audit_wire(i,mutant)["passed"],field)
        self.assertFalse(audit.audit_wire(i,stub[:-1])["passed"])
if __name__=="__main__":unittest.main()
