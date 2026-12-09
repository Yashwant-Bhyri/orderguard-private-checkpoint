"""Exercise real pre-model CLI only on self-authored rows and existing local tokenizer assets."""
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

HERE = Path(__file__).resolve().parent
TRAIN = HERE.parent / "train_lora.py"
sys.path.insert(0, str(HERE.parent / "complete_target_proof"))
from verify import BASE, environment

TRAIN_PIN = "92d14907f10a5344c4be583268cbc60017a439d1fb3ccdbce309e23787bea265"
EVAL_PIN = "3f70c73ed46bc4e8f6793b60efa9c8a0641fcff58b052e2aefa27694cdf6aaeb"
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()


class SourcePreflight(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.b = self.root / 'smoke'
        shutil.copytree(HERE/'smoke', self.b)
        self.m = self.b/'manifest.json'
        self.assertEqual(sha(self.m), TRAIN_PIN)
        self.assertEqual(sha(self.b/'eval_only.manifest.json'), EVAL_PIN)
        guard = self.root/'imports'; guard.mkdir()
        for module in ('torch', 'peft', 'transformers'):
            (guard / (module+'.py')).write_text('raise AssertionError("unexpected model import")\n')
        self.env = environment(guard)

    def cli(self, rc, *, source=True, manifest='manifest.json', pin=TRAIN_PIN, preflight=True, limit=512):
        args = [sys.executable, '-B', str(TRAIN), '--base', str(BASE), '--data', str(self.b/'chat.jsonl'),
                '--max-len', str(limit)]
        args += ['--preflight-only'] if preflight else ['--out',str(self.root/'must-not-exist')]
        if source:
            args += ['--source-enrollment', str(self.b/manifest)]
            if pin is not None:
                args += ['--expected-source-enrollment-sha256', pin]
        run = subprocess.run(args, env=self.env, capture_output=True, text=True)
        self.assertEqual(run.returncode, rc, run.stdout + run.stderr)
        self.assertFalse((self.root/'must-not-exist').exists())
        return json.loads(run.stdout)

    def reject_source(self, reason, **kwargs):
        out = self.cli(2, **kwargs)
        self.assertFalse(out['batch_admitted'])
        self.assertEqual(out['source_admission']['reason'], reason)
        self.assertEqual(out['source_admission']['rows_admitted'], 0)
        self.assertEqual(out['target_admission'], {'status':'not_checked'})

    def test_success_and_independent_denominators(self):
        good = self.cli(0)
        self.assertTrue(good['batch_admitted'])
        self.assertEqual(good['source_admission']['rows_admitted'], 1)
        self.assertEqual(good['target_admission']['by_reason'], {'complete_exact_answer_and_eos':1})
        too_small = self.cli(2, limit=1)
        self.assertEqual(too_small['source_admission']['rows_admitted'], 1)
        self.assertFalse(too_small['batch_admitted'])
        self.assertEqual(too_small['target_admission']['kept'], 0)
        bare = self.cli(0, source=False)
        self.assertEqual(bare['schema'], 's1train.complete-json-admission/v1')
        self.assertNotIn('source_admission', bare)

    def test_eval_split_missing_pin_and_missing_source(self):
        self.reject_source('nontraining_or_unknown_split', manifest='eval_only.manifest.json',pin=EVAL_PIN,preflight=False)
        self.reject_source('independent_source_manifest_pin_required', pin=None)
        self.reject_source('source_manifest_digest_mismatch', pin="0"*64)
        (self.b/'cases.jsonl').unlink()
        self.reject_source('missing_or_unreadable_cases.jsonl', preflight=False)

    def test_altered_export_and_raw_parent(self):
        path = self.b/'chat.jsonl'; before = path.read_bytes()
        path.write_bytes(before.replace(b'true', b'false'))
        self.reject_source('export_digest_mismatch', preflight=False)
        path.write_bytes(before)
        p = self.b/'labels.jsonl'; p.write_bytes(p.read_bytes().replace(b'invented-scaffolding',b'different-scaffolding'))
        self.reject_source('labels_file_digest_mismatch')

    def test_valid_issuer_pin_never_overrides_registry_or_incomplete_joins(self):
        m=json.loads(self.m.read_bytes()); orig=m['source_id']
        m['source_id']='trail'; self.m.write_text(json.dumps(m))
        self.reject_source('registry_not_train_eligible', pin=sha(self.m))
        m['source_id']=orig; m['rows'][0]['case_id']='finqa:unknown'; self.m.write_text(json.dumps(m))
        self.reject_source('missing_or_duplicate_parent_join', pin=sha(self.m))

if __name__ == '__main__':
    unittest.main()
