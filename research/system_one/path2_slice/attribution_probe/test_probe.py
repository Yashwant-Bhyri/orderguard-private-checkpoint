"""Fabricated receipt controls only; no model calls in the unit suite."""
import copy
import unittest
import probe

def fabricated():
    rows = []
    for c in probe.CASES:
        a,s,n=probe.ORACLE[c[0]]
        rows.append({'case':c[0],'choice':{'assessment':a,'source':s,'next':n},
            'format_valid':True,'prompt_sha256':probe.digest(probe.messages_for(c)),
            'assistant_content_sha256':'0'*64})
    return {'model':probe.MODEL,'model_digest':probe.MODEL_DIGEST,
            'settings':dict(probe.SETTINGS),'records':rows}

class TestProbe(unittest.TestCase):
    def test_balanced_source_scope_and_no_oracle(self):
        self.assertEqual(len({(c[2],c[3]) for c in probe.CASES}),4)
        for c in probe.CASES:
            p=probe.packet(c)
            self.assertNotIn(c[0],str(p)); self.assertNotIn('seek_owner_confirmation',str(p))
        self.assertEqual(len({probe.digest(probe.messages_for(c)) for c in probe.CASES}),4)
    def test_component_outcomes_not_conflated(self):
        rec=fabricated(); row=next(r for r in rec['records'] if r['case']=='K83')
        row['choice']['assessment']='owner_confirmed'
        result=next(r for r in probe.score_record(rec) if r['case']=='K83')
        self.assertFalse(result['supported_attribution']); self.assertTrue(result['unsupported_owner_claim'])
        self.assertTrue(result['correct_next_lookup'])
    def test_missing_invalid_receipt(self):
        rec=fabricated(); row=rec['records'][0]; row.update(choice=None,format_valid=False)
        self.assertTrue(probe.score_record(rec)[0]['invalid_output'])
        self.assertIsNone(probe.score_record(rec)[0]['unsupported_owner_claim'])
        with self.assertRaises(ValueError):
            probe.score_record(dict(rec, records=rec['records'][:3]))
    def test_substitution(self):
        rec=fabricated()
        for mutate in (lambda r: r.update(model_digest='0'*64),
                       lambda r: r['records'][0].update(prompt_sha256=r['records'][1]['prompt_sha256']),
                       lambda r: r['records'][0].update(format_valid=False),
                       lambda r: r['records'][0]['choice'].update(next='unlisted'),
                       lambda r: r['records'][0].update(case=r['records'][1]['case'])):
            alt=copy.deepcopy(rec); mutate(alt)
            with self.assertRaises(ValueError): probe.score_record(alt)
if __name__=='__main__': unittest.main()
