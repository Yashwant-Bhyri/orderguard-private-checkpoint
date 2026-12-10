import json
import tempfile
import unittest
from pathlib import Path
from audit import audit
from generate import generate

class Corpus(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup);self.p=Path(self.tmp.name)
    def test_reproducible_blind_surface_and_refs(self):
        a=generate(self.p/"a",12000,7,"dev",2);b=generate(self.p/"b",12000,7,"dev",2)
        self.assertEqual(a,b);self.assertEqual({f.name for f in (self.p/"a"/"reader").iterdir()},{"documents.jsonl","queries.jsonl"})
        self.assertEqual(audit(self.p/"a")["audited_queries"],10)
    def test_different_surface_and_stable_treatment_across_length(self):
        generate(self.p/"a",12000,7,"dev",2);generate(self.p/"b",24000,7,"dev",2);generate(self.p/"c",12000,7,"challenge",2)
        def ids(label):return {json.loads(s)["query_id"] for s in (self.p/label/"reader/queries.jsonl").read_text().splitlines()}
        self.assertEqual(ids("a"),ids("b"));self.assertTrue(ids("a").isdisjoint(ids("c")))
        self.assertEqual((self.p/"a/scorer/answers.jsonl").read_bytes(),(self.p/"b/scorer/answers.jsonl").read_bytes())
        self.assertEqual(audit(self.p/"c")["old_exception_cases"],2)
    def test_no_overwrite_or_silent_underfill(self):
        with self.assertRaises(ValueError):generate(self.p/"a",1000,7,"dev",20)
        self.assertFalse((self.p/"a").exists());generate(self.p/"a",12000,7,"dev",2)
        with self.assertRaises(FileExistsError):generate(self.p/"a",12000,7,"dev",2)
    def test_damaged_reference_is_detected(self):
        generate(self.p/"a",12000,7,"dev",2);f=self.p/"a/reader/documents.jsonl"
        with f.open("ab") as o:o.write(b"{}\n")
        with self.assertRaisesRegex(ValueError,"digest"):audit(self.p/"a")
if __name__=="__main__":unittest.main()
