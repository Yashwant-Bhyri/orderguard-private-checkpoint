"""New, synthetic, exposed paper examples only. No benchmark files, weights or remote calls."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

TRAIN = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(TRAIN))
from binary_scores import binary_answer
from score import score_simple


def toy(id_, positive):
    return {"id": id_, "kind": "yesno", "gold": positive}


def answer(id_, t):
    return {"id": id_, "texts": [t]}


def write_lines(path, rows):
    path.write_text("".join(json.dumps(row) + "\n" for row in rows), encoding="utf-8")


class PaperBinaryScoring(unittest.TestCase):
    def test_explicit_formats_and_expositional_text(self):
        for word, expected in {"Answer: yes": True, "Answer: NO": False, "<answer>PASS</answer>": False,
                "Work done.\n<answer>fail</answer>": True, "PASS": False, "**Answer: YES**": True,
                "**Answer:** **no**.": False, "The manual mentions FAIL.\nAnswer: PASS": False}.items():
            with self.subTest(word=word):
                self.assertEqual(binary_answer(word), (expected,"valid"))
        for bad in ["", "perhaps it will PASS next time", "Answer: no or yes", "<answer>NO", "It did not fail."]:
            self.assertEqual(binary_answer(bad), (None,"malformed_answer"))
        self.assertEqual(binary_answer("Answer: YES\n<answer>PASS</answer>"), (None, "conflicting_answers"))

    def test_prior_well_formed_summary_and_unchanged_other_fronts(self):
        items = [toy("lamp",True),toy("box",False),toy("window",True),toy("fan",False)]
        out = [answer(i["id"], t) for i,t in zip(items, ["Answer: yes","<answer>PASS</answer>","Answer: no","FAIL"])]
        r = score_simple(items,out)
        self.assertEqual({k: r[k] for k in ("n","acc","ci","bal_acc","recall","false_flag","f1")},
                         {"n":4,"acc":50.0,"ci":35.0,"bal_acc":50.0,"recall":50.0,"false_flag":50.0,"f1":50.0})
        for kind, gold, text in (("number", 3, "Answer: 3"),("letter","B","Answer: B")):
            self.assertEqual(score_simple([{"id":"toy","kind":kind,"gold":gold}],[answer("toy",text)])["acc"],100.)

    def test_primary_only_and_duplicate_refusal_is_order_independent(self):
        items = [toy("a",True),toy("b",False),toy("c",True),toy("d",False)]
        outs = [answer("a","FAIL"), answer("a","PASS"), answer("b","no"), answer("b","no"),
                {"id":"c","texts":["I don't know", "yes"]}, {"id":"d","texts":["PASS","FAIL"]}]
        r = score_simple(items,outs)
        self.assertEqual(r, score_simple(items,list(reversed(outs))))
        self.assertEqual(r["unscored_expected"],{"conflicting_records":1,"duplicate_primary":1,"malformed_answer":1})
        self.assertEqual(r["output_records"]["additional_samples_not_scored_on_expected_ids"],2)
        self.assertIsNone(r["recall"]); self.assertIsNone(r["bal_acc"]); self.assertIsNone(r["f1"])
        self.assertEqual(r["false_flag"],0.)  # One actual negative opportunity.
        same = score_simple([toy("a",False)], [answer("a","Answer: no"), answer("a","<answer>PASS</answer>")])
        self.assertEqual(same["unscored_expected"], {"duplicate_agreeing_answers":1})
        with self.assertRaisesRegex(ValueError,"unique"):
            score_simple(items+[toy("a",False)],outs)

    def test_genuine_zero_versus_no_opportunity(self):
        r = score_simple([toy("dial",False)], [answer("dial","The dial is blue.")])
        self.assertEqual(r["confusion"],dict(tp=0,fp=0,tn=0,fn=0))
        for k in ("acc","ci","bal_acc","recall","false_flag","f1"): self.assertIsNone(r[k])
        r = score_simple([toy("dial",True)], [answer("dial","Answer: no")])
        self.assertEqual((r["acc"],r["recall"],r["f1"]),(0.,0.,0.))
        self.assertIsNone(r["false_flag"]); self.assertIsNone(r["bal_acc"])

    def test_real_cli_with_corrupt_missing_and_valid_neighbors(self):
        with tempfile.TemporaryDirectory() as td:
            base = Path(td); ev=base/"prompts"; runs=base/"runs"; mod=runs/"paper"; mod.mkdir(parents=True); ev.mkdir()
            items=[toy("lamp",True),toy("fan",False),toy("socket",False),toy("switch",False),toy("drawer",True)]
            preds=[answer("lamp","Answer: FAIL"),answer("fan","The fan is blue."),answer("switch","PASS"),
                   answer("switch","FAIL"),{"id":"drawer","texts":[]},answer("not_expected","yes"),{}]
            write_lines(ev/"hitm.jsonl",items); write_lines(mod/"hitm.jsonl",preds)
            with (mod/"hitm.jsonl").open("a") as f: f.write('{\n{"id":"lamp","id":"fan","texts":["yes"]}\n')
            old = runs/"scores.json"; old.write_text("leave this first measurement alone")
            output = base/"new.json"
            command = [sys.executable,"-B",str(TRAIN/"score.py"),"--evals",str(ev),"--runs",str(runs),"--out",str(output)]
            run = subprocess.run(command,check=True,text=True,capture_output=True,
                                 env={**os.environ,"PYTHONDONTWRITEBYTECODE":"1"})
            r=json.loads(output.read_text())["paper"]["hitm"]
            self.assertEqual(r["coverage"]["overall"],dict(expected=5,with_record=4,valid=1,correct=1,incorrect=0))
            self.assertEqual(r["output_records"],dict(received=9,unknown_id=1,unattributable=1,invalid_or_ambiguous_json=2,
                                                      additional_samples_not_scored_on_expected_ids=0))
            self.assertEqual(r["unscored_expected"],dict(conflicting_records=1,malformed_answer=1,malformed_record=1,no_record=1))
            self.assertEqual(r["confusion"],dict(tp=1,fp=0,fn=0,tn=0))
            self.assertIn("1/5 expected IDs scored; 4 had a generation record. Correct: 1/1",run.stdout)
            self.assertIn("negative: 0/3 valid; false_flag not measured",run.stdout)
            self.assertIn("unmeasured",run.stdout); self.assertEqual(old.read_text(),"leave this first measurement alone")


if __name__ == "__main__":
    unittest.main(verbosity=2)
