"""Negative controls for the artifact-reader, using disposable private copies only."""
import importlib.util, json, pathlib, shutil, tempfile, unittest
HERE=pathlib.Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location("pacing_artifact_audit",HERE/"audit.py")
audit=importlib.util.module_from_spec(spec);spec.loader.exec_module(audit)
class MutationTests(unittest.TestCase):
    def test_committed_traces(self):self.assertTrue(audit.analyze(HERE/"observed")["artifact_pass"])
    def mutate(self,fn,mode="paced_window"):
        with tempfile.TemporaryDirectory() as tmp:
            d=pathlib.Path(tmp)/"art";shutil.copytree(HERE/"observed",d)
            p=d/f"1-{mode}.json";trace=json.loads(p.read_bytes());fn(trace);p.write_text(json.dumps(trace))
            return audit.analyze(d)["errors"]
    def test_dropped_slot_is_not_an_enqueue_refusal(self):
        def fn(trace):next(z for z in trace if z["outcome"]=="scheduler_miss")["outcome"]="queue_shed"
        # The implementation must reject the record, not coerce a missing timestamp.
        self.assertTrue(any("missing or incorrect release time" in x for x in self.mutate(fn)))
    def test_rejected_offer_cannot_have_a_fabricated_ack(self):
        def fn(trace):next(z for z in trace if z["outcome"]=="queue_shed")["reply"]={"ok":True}
        self.assertTrue(any("phantom reply" in x for x in self.mutate(fn)))
    def test_false_pacing_and_digest_are_detected(self):
        def fn(trace):
            trace[2]["target_ns"]-=100_000
            z=next(z for z in trace if z["outcome"]=="candidate_success" and "source_digest" in z["reply"]["result"])
            z["reply"]["result"]["source_digest"]="0"*64
        errors=self.mutate(fn,mode="paced_drain")
        self.assertTrue(any("spacing control" in x for x in errors))
        self.assertTrue(any("source hash" in x for x in errors))
if __name__=="__main__":unittest.main()
