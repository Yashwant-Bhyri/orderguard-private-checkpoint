from pathlib import Path
from unittest.mock import patch
import json,subprocess,sys,unittest
import compile_read as c
class CompiledPacket(unittest.TestCase):
    def test_operator_replay_and_actual_graph_shapes(self):
        b=subprocess.check_output([sys.executable,"-B",str(c.HERE/"compile_read.py"),"--cut","compare"])
        self.assertEqual(b,(c.HERE/"observed.json").read_bytes())
        a,z=json.loads(b)["cards"]
        self.assertEqual(len(a["as_reported_outlet_input"]["sources"]),3)
        self.assertEqual(len(a["root_qualified_input"]["sources"]),1)
        self.assertEqual(len(a["root_qualified_input"]["by_source"]),2)
        self.assertEqual(a["unresolved_inputs"][0]["missing_root"],"camera")
        self.assertEqual(len(z["root_qualified_input"]["sources"]),2); self.assertEqual(z["unresolved_inputs"],[])
        for r in (a,z):
            self.assertIsNone(r["typed_observation_evidence"])
            self.assertEqual(r["semantic_support_from_graph"],"not_assessed")
            self.assertEqual(r["operational_conclusion"],"unknown"); self.assertFalse(r["rule_evaluated"])
    def test_real_read_inputs_only_and_optional_spans(self):
        g=c.TriggerGraph; native=g.read_inputs; passes=[]
        def capture(instance,events,rule):
            passes.append((len(events),dict(instance.groups)));return native(instance,events,rule)
        with patch.object(g,"read_inputs",capture),patch.object(g,"evaluate",side_effect=AssertionError("no firing path")):
            r=c.compile_read("early",True); z=c.compile_read("later",True)
        self.assertEqual([n for n,_ in passes],[3,2,2,2]); self.assertEqual([len(set(x.values())) for _,x in passes],[0,1,0,2])
        self.assertEqual([sp["id"] for sp in r["typed_observation_evidence"]["primary_spans"]],["manual"])
        typed=z["typed_observation_evidence"]
        for sp in typed["primary_spans"]:
            b=(c.ROOT/sp["source_file"]).read_bytes(); i,j=sp["supporting_bytes"]
            self.assertEqual(json.loads(b[i:j]),typed["query"])
if __name__=="__main__": unittest.main()
