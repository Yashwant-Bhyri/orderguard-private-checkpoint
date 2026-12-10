import unittest
import experiment as e
class Controls(unittest.TestCase):
    def test_same_recheck_different_meaning(self):
        for c in ('N18','N34','N53'):
            _,v,m=e.presentation(c); self.assertEqual(v['status'],'scoped_recheck_required'); self.assertTrue(m)
            self.assertNotIn(c,str(m)); self.assertFalse(v['grants_authority']); self.assertFalse(v['new_effect'])
        self.assertEqual(len({e.EXPECTED[c] for c in ('N18','N34','N53')}),3)
    def test_no_successor_no_model(self):
        src,v,m=e.presentation('N86'); self.assertEqual(src,'stock_cli');self.assertEqual(v['status'],'unavailable');self.assertIsNone(m)
    def test_preserve_archived_scope_and_cut(self):
        a=e.input_view('N18')[1]
        for c in ('N34','N53'):
            b=e.input_view(c)[1]; self.assertEqual(a['archived'],b['archived']); self.assertEqual(a['scope'],b['scope'])
            self.assertEqual(a['dependency_delta']['previous'],b['dependency_delta']['previous'])
            self.assertNotEqual(a['dependency_delta']['successor']['source_sha256'],b['dependency_delta']['successor']['source_sha256'])
class Recorded(unittest.TestCase):
    def test_observed_seals_and_substitution(self):
        import copy,json
        r=json.loads((e.HERE/'observed.json').read_text())
        out=e.score(r)
        self.assertEqual(sum(x['model_called'] for x in out),3)
        for c in ('N18','N86'):
            self.assertEqual(e.input_view(c)[1],json.loads((e.HERE/('stock-view-'+c+'.json')).read_text()))
        for key,replacement in [('messages_sha256','bad'),('view_sha256','bad'),('source','other')]:
            wrong=copy.deepcopy(r); wrong['rows'][0][key]=replacement
            with self.assertRaises(ValueError): e.score(wrong)

if __name__=='__main__': unittest.main()
