import sqlite3
import tempfile
import threading
import time
import unittest
from concurrent.futures import ThreadPoolExecutor
from itertools import permutations
from pathlib import Path
from candidate import Paper

class Recon(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.path=Path(self.tmp.name)/'rx.sqlite'
        self.p=Paper(self.path);self.addCleanup(self.p.db.close)
        self.p.book('A');self.p.book('B')

    def step(self,call,label,cut,book='A'):
        self.assertEqual(call,label)
        self.assertEqual(self.p.snapshot(book),cut)

    def receive(self,order,rid,k,q,b='A'):
        return self.p.observe(b,order,rid,k,q,fixture_authority=True)

    def test_independent_frozen_tape(self):
        # All expected values transcribed from the independent, already-frozen 01_TEST_GATE.
        p=self.p
        for i,y in enumerate([(700,90,7_900_000),(700,180,8_800_000),(700,270,9_700_000),(700,270,9_700_000)],1):
            self.step(p.attempt('A',f'O{i}',90), 'ALLOW' if i<4 else 'DENY',y)
        part=(740,230,9_700_000);room=(740,140,8_800_000)
        self.step(self.receive('O1','F1','PARTIAL',40),'PARTIAL',part)
        self.step(self.receive('O1','F1','PARTIAL',40),'DUPLICATE',part)
        self.step(p.observe('A','O2','C0','CANCEL_REQUEST'),'NO_RELEASE',part)
        self.step(p.observe('A','O2','T1','DELIVERY_UNKNOWN'),'NO_RELEASE',part)
        self.step(p.attempt('A','O5',90),'DENY',part)
        self.step(self.receive('O2','C2','CANCELED',0),'CANCELED',room)
        self.step(self.receive('O2','C2','CANCELED',0),'DUPLICATE',room)
        self.step(p.attempt('A','O5',90),'REPLAY_DENY',room)
        self.step(p.attempt('A','O6',90,parent='O5'),'ALLOW',part)
        self.step(self.receive('O1','C1','CANCELED',52),'CANCELED',(752,180,9_320_000))
        self.step(p.attempt('A','O7',68),'ALLOW',(752,248,10_000_000))
        self.step(p.attempt('A','O8',1),'DENY',(752,248,10_000_000))

    def test_authority_terminal_negative_positive_pair_across_reopen(self):
        self.step(self.p.attempt('A','o',90),'ALLOW',(700,90,7_900_000))
        self.step(self.receive('o','f','PARTIAL',40),'PARTIAL',(740,50,7_900_000))
        self.step(self.p.observe('A','o','c','CANCELED',52),'UNVERIFIED',(740,50,7_900_000))
        self.step(self.p.observe('A','o','lost','INCOMPLETE_SNAPSHOT'),'NO_RELEASE',(740,50,7_900_000))
        self.step(self.receive('o','c','CANCELED',52),'CANCELED',(752,0,7_520_000))
        self.p.db.close();self.p=Paper(self.path);self.addCleanup(self.p.db.close)
        self.step(self.receive('o','c','CANCELED',52),'DUPLICATE',(752,0,7_520_000))
        self.step(self.receive('o','new','PARTIAL',53),'RECONCILE',(752,0,7_520_000))
        self.step(self.p.attempt('A','later',1),'HOLD',(752,0,7_520_000))

    def test_review_hold_is_not_a_reservation_nor_an_approval(self):
        p=self.p
        self.step(p.attempt('A','review',300,'review_wait'),'AWAITING_REVIEW_UNRESERVED',(700,0,7_000_000))
        self.step(p.attempt('A','locked',250,'reserve_wait'),'RESERVED_AWAITING_RELEASE',(700,250,9_500_000))
        self.step(p.attempt('A','review',300,'review_wait'),'REPLAY_AWAITING_REVIEW_UNRESERVED',(700,250,9_500_000))
        self.step(p.attempt('A','approval1',300,parent='review'),'DENY',(700,250,9_500_000))
        self.step(p.observe('A','locked','cancel','CANCEL_REQUEST'),'NO_RELEASE',(700,250,9_500_000))
        self.step(self.receive('locked','resolved','CANCELED',0),'CANCELED',(700,0,7_000_000))
        self.step(p.attempt('A','approval1',300,parent='review'),'REPLAY_DENY',(700,0,7_000_000))
        self.step(p.attempt('A','approval2',300,parent='review'),'ALLOW',(700,300,10_000_000))

    def test_other_frozen_identity_and_receipt_branches(self):
        # Each variation starts from its own independent scope. The below compares exact
        # position/reservation split and tests quarantine where required, not just net exposure.
        cases=[
          ('replay',lambda b:self.p.attempt(b,'o',90),'REPLAY_ALLOW',False),
          ('request_change',lambda b:self.p.attempt(b,'o',99),'CONFLICT',True),
          ('receipt_change',lambda b:self.receive('o','f','PARTIAL',41,b),'CONFLICT',True),
          ('regression',lambda b:self.receive('o','other','PARTIAL',39,b),'RECONCILE',True),
          ('overfill',lambda b:self.receive('o','other','FILLED',91,b),'RECONCILE',True),
          ('unknown',lambda b:self.receive('unbound','other','CANCELED',0,b),'UNKNOWN_ORDER',True)]
        for b,action,expected,stops in cases:
            with self.subTest(b=b):
                self.p.book(b)
                self.assertEqual(self.p.attempt(b,'o',90),'ALLOW')
                self.assertEqual(self.receive('o','f','PARTIAL',40,b),'PARTIAL')
                self.step(action(b),expected,(740,50,7_900_000),b)
                self.assertEqual(self.p.attempt(b,'new',1),'HOLD' if stops else 'ALLOW')
        self.step(self.p.attempt('B','o',300),'ALLOW',(700,300,10_000_000),'B')
        self.step(self.receive('o','other','FILLED',300,'B'),'FILLED',(1000,0,10_000_000),'B')

    def test_overlapping_four_independent_connections_one_legal_serialization(self):
        lock=threading.Barrier(4); records=[]
        def run(i):
            p=Paper(self.path)
            try:
                start=time.monotonic_ns();lock.wait(timeout=5)
                verdict=p.attempt('A',str(i),90);end=time.monotonic_ns()
                return (i,start,end,verdict)
            finally:p.db.close()
        with ThreadPoolExecutor(max_workers=4) as pool:
            records=list(pool.map(run,range(4)))
        self.assertLessEqual(max(r[1] for r in records),min(r[2] for r in records))
        # Enumerate all 24 serializations against independent frozen prefix verdicts; additionally
        # witness authoritative per-identity writes and exact final state (not intermediate commit cuts).
        matches=[order for order in permutations(records)
                 if [r[3] for r in order]==['ALLOW','ALLOW','ALLOW','DENY']
                 and not any(a[2]<b[1] for j,b in enumerate(order) for a in order[j+1:])]
        self.assertTrue(matches)
        with sqlite3.connect(self.path) as auditor:
            held=dict(auditor.execute("SELECT id,qty FROM reservations WHERE book='A'"))
            written=dict(auditor.execute("SELECT id,result FROM decisions WHERE book='A'"))
        self.assertEqual(held,{str(r[0]):90 for r in records if r[3]=='ALLOW'})
        self.assertEqual(written,{str(r[0]):r[3] for r in records})
        self.assertEqual(self.p.snapshot('A'),(700,270,9_700_000))

if __name__=='__main__':
    unittest.main()
