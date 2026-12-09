import unittest
from collections import Counter
from unittest.mock import patch
import preflight as p

class LoadPreflightTests(unittest.TestCase):
    def test_exact_offered_shape(self):
        plan=p.schedule(2)
        self.assertEqual(Counter(x[1] for x in plan),{"background":100,"proposal":20,"read":10})
        self.assertEqual(len(set((r[1],r[2]) for r in plan)),130)
        self.assertEqual(plan[0][:3],(0,"background",0))
        self.assertEqual(plan[-1][0],1_980_000_000)
        self.assertEqual([x[0] for x in plan if x[1]=="read"],list(range(0,2_000_000_000,200_000_000)))
        self.assertEqual(Counter(p.MIX),{"market":14,"document":3,"receipt":2,"control":1})

    def test_foreign_scope_not_counted(self):
        # Explicit small fixture: T00 and T01 each loaded once. Same public background
        # sequence appended in a distractor must not move T00's numerator.
        plan=[(0,"background",0,"T01"),(1,"read",0,"T00"),(2,"read",1,"T01")]
        self.assertEqual(p.oracle(2,plan),{"background/0":("committed","2"),"read/0":("read","1"),"read/1":("read","2")})

    def test_legacy_baseline_checks(self):
        report=p.run(32,1)
        self.assertTrue(report["invariants_pass"],report["checks"])
        self.assertEqual((report["events_in_store_after_reopen"],report["persisted_results_after_reopen"]),(82,65))
        self.assertEqual(report["acknowledged_dispositions"],{"accepted":3,"committed":50,"held":4,"read":5,"refused":3})
        self.assertEqual(report["oracle_sha256"],report["reopened_results_sha256"])

    def test_ack_without_durable_result_is_detected(self):
        r=p.run(32,1,corrupt=True)
        self.assertFalse(r["checks"]["every_ack_matches_reopened_store"])
        self.assertEqual(r["missing_or_changed_ack_after_reopen"],["read/0"])
        self.assertEqual(r["unacknowledged_ids"],[])
        self.assertEqual(r["persisted_results_after_reopen"],64)

    def test_scope_mixup_detected_even_when_every_ack_persisted(self):
        real=p.write_one
        def wrong_book(conn,op,i,tenant):
            return real(conn,op,i,"T30" if op=="read" and i==0 else tenant)
        with patch.object(p,"write_one",wrong_book):
            r=p.run(32,1)
        self.assertFalse(r["checks"]["oracle_matches_emitted_results"])
        self.assertTrue(r["checks"]["every_ack_matches_reopened_store"])
        self.assertTrue(r["checks"]["all_initial_and_background_records_exact_after_reopen"])

    def test_out_of_range_rejected_without_work(self):
        for args in ((90000,1),(0,1),(1,0),(1,31),(1,1,4000)):
            with self.subTest(args=args):
                with self.assertRaises(ValueError): p.run(*args)

if __name__=="__main__":
    unittest.main()
