import json,subprocess,sys,unittest
from pathlib import Path
import packet as p
class DevDataCheck(unittest.TestCase):
    def test_operator_native_loader_mask_and_filter(self):
        b=subprocess.check_output([sys.executable,"-B",str(p.HERE/"preflight.py")])
        self.assertEqual(b,(p.HERE/"observed.json").read_bytes())
        r=json.loads(b); self.assertEqual(r["rows"],2); self.assertEqual(r["roots"],1)
        self.assertEqual(r["max_len_8_rows_survive_native_filter"],0)
        self.assertTrue(all(m["input_tokens"]==m["assistant_plus_eos_tokens"]+m["prompt_tokens_masked"] and m["decoded_target_exactly_assistant_and_eos"] for m in r["masks"]))
        self.assertFalse(r["training_performed"])
    def test_independent_label_from_present_primary_bytes_and_split(self):
        b,manifest=p.create();self.assertEqual((p.HERE/p.FILE).read_bytes(),b)
        actual=[]
        for raw,row in zip(b.splitlines(),manifest["rows"]):
            messages=json.loads(raw)["messages"];facts=json.loads(messages[1]["content"].split("\n",1)[1]);answer=json.loads(messages[2]["content"])
            self.assertEqual([z["role"] for z in messages],["system","user","assistant"])
            self.assertTrue(all(r["received_at"]<=facts["as_known_at"] for r in facts["evidence"]))
            recs={r["id"]:r for r in facts["evidence"]}
            # Independent read of the two actual, declared provenance edges only.
            observed=[]
            for name in ("brief","display"):
                parent=recs[name]["parents"][0]
                if parent not in recs:continue
                prim=recs[parent]
                self.assertEqual(json.loads(prim["text"].splitlines()[-1]),facts["claim"])
                self.assertIn(prim["source"],facts["primary_registry"]); observed.append(parent)
            expected="corroborated_in_registry" if len(observed)==2 else "not_established"
            self.assertEqual(answer,{"status":expected,"matching_primary_ids":sorted(observed)})
            self.assertEqual(row["split"],"dev_only");actual.append(answer)
        self.assertNotEqual(actual[0]["status"],actual[1]["status"])
        self.assertEqual(p.holdout_screen({"root_id":"unknown","case_id":"renamed","evidence_content_sha256":manifest["rows"][1]["packet"]["evidence_content_sha256"]},manifest["rows"]),"REJECT_KNOWN_DEVELOPMENT")
if __name__=="__main__":unittest.main()
