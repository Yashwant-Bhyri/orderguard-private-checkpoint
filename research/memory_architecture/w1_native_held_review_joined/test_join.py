"""Actual fenced entry point and disconnected scope/ID discriminator; no stock fixture simulation."""
from copy import deepcopy
import json
from pathlib import Path
import subprocess
import sys
import unittest

import join

HERE = Path(__file__).resolve().parent


class JoinTests(unittest.TestCase):
    def cli(self, *args):
        child = subprocess.run([sys.executable,"-B",str(HERE/"join.py"),*args],cwd=HERE,
                               capture_output=True,timeout=40,check=False)
        self.assertEqual(child.stderr,b"")
        return child.returncode,json.loads(child.stdout)

    def test_actual_kernel_offline_fence_without_receiver(self):
        rc,doc=self.cli("--check-offline-fence")
        self.assertEqual((rc,doc["status"],doc["receiver_run"]),(0,"OFFLINE_KERNEL_FENCE_OK",False))

    def test_missing_real_artifact_blocked(self):
        for args in ((),("--handoff",str(HERE/"absent-fixture.json"),"--sha256","0"*64)):
            rc,doc=self.cli(*args)
            self.assertEqual((rc,doc["status"],doc["reason"]),
                             (3,"BLOCKED_REAL_HARNESS","RETAINED_STOCK_FIXTURE_NOT_ENROLLED"))
            self.assertIs(doc["authorizes_action"],False)
            self.assertNotIn("reads",doc)

    def test_memory_only_is_observed_and_native_remains_blocked(self):
        rc,doc=self.cli("--memory-only")
        self.assertEqual((rc,doc["status"],doc["official_native_gate"]),
                         (0,"MEMORY_ONLY_OBSERVED","BLOCKED_REAL_HARNESS"))
        self.assertIsNone(doc["stock_native_witness"])
        reads=doc["memory"]["reads"]
        self.assertEqual(len({p["pid"] for p in reads.values()}),6)
        prior,lag,corrected=(reads[k] for k in ("prior","lag","corrected"))
        self.assertEqual((prior["proof"]["quote"],prior["frontier"]["sequence"]),("Parameter FICT-A01 = 25",2))
        self.assertEqual((lag["status"],lag["proof"]),("PUBLICATION_LAG",None))
        self.assertEqual(corrected["frontier"],lag["frontier"])
        self.assertEqual((corrected["proof"]["quote"],corrected["frontier"]["sequence"]),("Parameter FICT-A01 = 15",3))
        self.assertNotEqual(prior["proof"]["span_sha256"],corrected["proof"]["span_sha256"])
        self.assertGreater(prior["proof"]["start"],0)
        self.assertEqual(reads["sibling_prior"]["proof"],reads["sibling_lag"]["proof"])
        self.assertEqual(reads["sibling_lag"]["proof"],reads["sibling_after"]["proof"])
        self.assertEqual(doc["memory"]["withheld_identity_controls"],[])  # no fabricated native controls

    def test_pure_discriminator_short_circuits_before_any_read(self):
        reference={"tenant":"T","book":"A","ledger_generation":"g","review_id":"orig","order_id":"same"}
        for changed,code in [({"book":"B"},"WITHHELD_WRONG_SCOPE"),({"review_id":"sibling"},"WITHHELD_WRONG_REVIEW"),
                             ({"book":"A","ledger_generation":"other-run"},"WITHHELD_WRONG_SCOPE")]:
            with self.subTest(change=changed):
                call=lambda:self.fail("identity refusal entered a Memory read")
                got=join.admit(reference,deepcopy(reference)|changed,call)
                self.assertEqual(got,{"status":code,"proof":None})
        seen=[]
        self.assertEqual(join.admit(reference,deepcopy(reference),lambda:seen.append(1)),None)
        self.assertEqual(seen,[1])


if __name__=="__main__":
    unittest.main()
