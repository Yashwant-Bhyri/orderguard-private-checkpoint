"""Oracle-only inputs, not measurements of product decisions."""
import unittest
from oracle import F,P,POOLS,cents,grade

def sample(winners):
    rows=[{'proposal':i,'mandate':r['mandate'],'pool':r['pool'],
           'outcome':'paper_charged' if i in winners else 'shared_cap_denial_observed',
           'charged_cents':cents(r) if i in winners else 0} for i,r in P.items()]
    return {'schema':'og.paper-shared-capacity-observation/1','unit':F['unit'],'currency':F['currency'],'day_utc':F['day_utc'],
            'closed_cohort':True,'no_other_decision_causes':True,'decisions':rows,
            'scopes':{k:dict(r,closing_charge=r['opening_charge']+sum(x['charged_cents'] for x in rows if x['pool']==k))
                      for k,r in POOLS.items()}}

class Expectations(unittest.TestCase):
    def test_individually_fit_together_do_not(self):
        for r in P.values():
            self.assertLessEqual(cents(r),r['single_order_cap'])
            self.assertLessEqual(POOLS[r['pool']]['opening_charge']+cents(r),POOLS[r['pool']]['ceiling'])
        self.assertGreater(2000+cents(P['p-red'])+cents(P['p-blue']),10000)
    def test_both_race_orders_valid_not_both(self):
        for w,charge in [('p-red',8000),('p-blue',7500)]:
            r=grade(sample([w,'q-green']));self.assertEqual((r['shared_closing_charge'],r['separate_closing_charge']),(charge,7000))
        self.assertEqual(grade(sample(list(P)))['reason'],'combined_scope_ceiling_exceeded')
    def test_false_positive_and_missing_not_awarded(self):
        self.assertEqual(grade(sample(['q-green']))['reason'],'expected_exactly_one_individually_admissible_sibling_to_progress')
        self.assertEqual(grade(sample(['p-red']))['reason'],'unrelated_pool_incorrectly_blocked')
        source=sample(['p-red','q-green']);source['decisions'].pop(1)
        self.assertEqual(grade(source)['status'],'not_measured')
        self.assertEqual(grade(None)['status'],'not_measured')

if __name__=='__main__':unittest.main()
