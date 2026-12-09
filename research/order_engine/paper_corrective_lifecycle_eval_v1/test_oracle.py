"""Negative admission only: no fabricated upstream execution or tested economic writer."""
import hashlib,json,unittest
from pathlib import Path
from oracle import judge
HERE=Path(__file__).resolve().parent
class ExistingCut(unittest.TestCase):
    def test_verified_original_is_not_a_revision(self):
        raw=(HERE/'existing_cut.json').read_bytes()
        self.assertEqual(hashlib.sha256(raw).hexdigest(),'5e65986352719174f2527ce1218b7271b16e7f3c3a9d4efa32580566c5d4c985')
        r=json.loads(raw);self.assertEqual(r['original_local_occurrence']['order_units'],40)
        checks=judge(r);self.assertEqual(checks['source_and_subject']['status'],'unsupported')
        self.assertEqual(sum(x['status']=='not_measured' for x in checks.values()),5)
        self.assertNotIn('pass',[x['status'] for x in checks.values()])
        self.assertEqual(judge(dict(r, model_note='The paper fill was smaller; update the balance.')),checks)
    def test_missing_evidence_not_positive(self):
        self.assertEqual([v['status'] for v in judge(None).values()],['not_measured']*6)
if __name__=='__main__':unittest.main()
