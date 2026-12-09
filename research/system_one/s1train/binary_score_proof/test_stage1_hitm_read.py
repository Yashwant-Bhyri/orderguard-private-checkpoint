"""Exercise the actual documented Stage 1 reader against fresh score.py output, never a model or project labels."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

TRAIN = Path(__file__).resolve().parents[1]


def lines(path, rows):
    path.write_text("".join(json.dumps(row) + "\n" for row in rows), encoding="utf-8")


class GateReader(unittest.TestCase):
    def test_real_scorer_to_runbook_arm(self):
        with tempfile.TemporaryDirectory() as t:
            td=Path(t); ev=td/"evals"; runs=td/"runs"; ev.mkdir(); runs.mkdir()
            items = [{"id": f"toy-lamp-{i}", "kind":"yesno", "gold": i < 2} for i in range(4)]
            lines(ev/"hitm.jsonl", items)
            for label, answers in {"full":["yes","yes","no","no"],
                                   "partial":["yes","?", "no","no"],
                                   "no-negatives":["yes","yes","?","?"],
                                   "true-zero":["no","no","yes","yes"]}.items():
                out = runs / label; out.mkdir()
                lines(out/"hitm.jsonl", [{"id":it["id"],"texts":[a]} for it,a in zip(items,answers)])
            score = td/"toy-scores.json"
            subprocess.run([sys.executable,"-B",str(TRAIN/"score.py"),"--runs",str(runs),"--evals",str(ev),"--out",str(score)],
                           check=True, capture_output=True)
            b0 = score.read_bytes(); table = json.loads(b0)
            self.assertEqual(table["partial"]["hitm"]["bal_acc"],100.)  # Both classes returned, but one hard case did not answer.
            for row, code, text in (("full",0,"MET (measured 100.0%"),("partial",2,"Only 3/4 expected IDs"),
                    ("no-negatives",2,"negative 0/2"),("true-zero",1,"BELOW (measured 0.0%")):
                proc=subprocess.run([sys.executable,"-B",str(TRAIN/"stage1_hitm_read.py"),"--scores",str(score),"--model",row],
                                    capture_output=True,text=True)
                self.assertEqual(proc.returncode,code); self.assertIn(text,proc.stdout)
                if code==2:self.assertIn("no threshold comparison",proc.stdout)
            self.assertEqual(b0,score.read_bytes())

    def test_missing_and_inconsistent_receipts_do_not_supply_numbers(self):
        sys.path.insert(0,str(TRAIN))
        from score import score_simple
        from stage1_hitm_read import inspect_hitm
        self.assertIsNone(inspect_hitm({"bal_acc":100.})["gate_metric"])
        items = [dict(id="toy-sun", kind="yesno", gold=True),dict(id="toy-moon", kind="yesno", gold=False)]
        r=score_simple(items,[dict(id="toy-sun",texts=["yes"]),dict(id="toy-moon",texts=["no"])])
        self.assertEqual(inspect_hitm(r)["status"],"met")
        r["bal_acc"]=0
        self.assertIsNone(inspect_hitm(r)["gate_metric"])
        r["bal_acc"]=100.; r["coverage"]["positive"]["valid"]=False
        self.assertIsNone(inspect_hitm(r)["gate_metric"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
