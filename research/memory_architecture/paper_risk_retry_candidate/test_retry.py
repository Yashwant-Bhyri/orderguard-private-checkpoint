import sqlite3
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from candidate import Paper

HERE=Path(__file__).resolve().parent

class Retry(unittest.TestCase):
    def test_deny_free_reopen_replay_then_deliberate_new_id(self):
        with tempfile.TemporaryDirectory() as d:
            f=Path(d)/"case.db"
            p=Paper(f);p.book("A")
            self.assertEqual([p.attempt('A',i,90) for i in ('O1','O2','O3','O4')], ['ALLOW']*3+['DENY'])
            self.assertEqual(p.snapshot('A'),(700,270,9_700_000))
            self.assertEqual(p.observe('A','O2','timeout','DELIVERY_UNKNOWN'),'NO_RELEASE')
            self.assertEqual(p.attempt('A','O4',90),'REPLAY_DENY')
            self.assertEqual(p.observe('A','O2','terminal','CANCELED',0,fixture_authority=True),'CANCELED')
            self.assertEqual(p.snapshot('A'),(700,180,8_800_000))
            p.db.close()
            # No live handles inherited: a new interpreter reopens the file, makes each attempt, exits.
            code="""from candidate import Paper
import sys
p=Paper(sys.argv[1])
for d in (p.attempt('A','O4',90),p.attempt('A','O5',90,parent='O4'),p.attempt('A','O5',90,parent='O4')): print(d)
print(p.snapshot('A'));p.db.close()"""
            got=subprocess.check_output([sys.executable,"-B","-c",code,str(f)],cwd=HERE,text=True)
            self.assertEqual(got.splitlines(),['REPLAY_DENY','ALLOW','REPLAY_ALLOW','(700, 270, 9700000)'])
            with sqlite3.connect(f) as audit:
                self.assertEqual(audit.execute("SELECT id,parent,result FROM decisions WHERE id IN ('O4','O5') ORDER BY id").fetchall(),
                                 [('O4',None,'DENY'),('O5','O4','ALLOW')])
                self.assertEqual(audit.execute("SELECT count(*) FROM reservations WHERE id='O4'").fetchone(),(0,))
    def test_conflict_doesnt_gain_capacity_or_freeze_second_book(self):
        p=Paper(':memory:');self.addCleanup(p.db.close)
        p.book('A');p.book('B')
        self.assertEqual(p.attempt('A','Q',301),'DENY')
        self.assertEqual(p.attempt('A','Q',300),'CONFLICT')
        self.assertEqual(p.snapshot('A'),(700,0,7_000_000))
        self.assertEqual(p.attempt('A','new',1),'HOLD')
        self.assertEqual(p.attempt('B','Q',300),'ALLOW')
        self.assertEqual(p.snapshot('B'),(700,300,10_000_000))

if __name__=='__main__':
    unittest.main()
