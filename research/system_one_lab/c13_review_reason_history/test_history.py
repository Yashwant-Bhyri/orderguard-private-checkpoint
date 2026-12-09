import json, subprocess, sys, unittest
from hashlib import sha256
import history as h

class PaperReview(unittest.TestCase):
    def test_operator_reads_asof_history_without_changes(self):
        fixture=h.ROOT/"research/memory_architecture/w1_paper_order_lifecycle/fixture/held.sqlite"
        watched=[fixture,h.RECEIPT,h.SCOPE,h.WIT]
        snapshot=lambda:[sha256(p.read_bytes()).hexdigest() for p in watched]
        before=snapshot()
        cmd=[sys.executable,"-B",str(h.HERE/"history.py"),"--stage"]
        earlier=json.loads(subprocess.check_output(cmd+["2"]))
        raw=subprocess.check_output(cmd+["3"])
        self.assertEqual(raw,(h.HERE/"observed.json").read_bytes()); self.assertEqual(before,snapshot())
        late=json.loads(raw); stages=late["history"]
        self.assertEqual(stages[:2],earlier["history"])
        self.assertLess(stages[1]["priority"]["queue_priority_key"],stages[0]["priority"]["queue_priority_key"])
        self.assertEqual(stages[0]["open_questions"],stages[1]["open_questions"])
        self.assertEqual(stages[2]["open_questions"],["actor_authority"])
        self.assertEqual(earlier["review_questions"]["requested_quantity"]["state"],"open")
        self.assertEqual(late["native_order_state"],"held")
        self.assertEqual(late["cash_or_order_permission"],"not_conferred")
        self.assertTrue(late["review_questions"]["actor_authority"]["next_step"])

    def test_other_version_other_reason_or_opinion_does_not_close(self):
        scope,row,payload,ev=h.intake()
        receipt=json.loads(h.pinned(h.RECEIPT))
        check=lambda r:h.receipt_status(r,scope,row,payload,ev)
        self.assertEqual(check(receipt),"local_quantity_reproduced")
        for k in ("receiver_order_id","proposal_revision","case_revision","book"):
            with self.subTest(k=k): self.assertEqual(check({**receipt,"scope":dict(scope,**{k:"different"})}),"different_proposal_or_revision")
        self.assertEqual(check(dict(receipt,reason_id="actor_authority")),"different_reason")
        self.assertEqual(check(dict(receipt,quantity=400)),"quantity_receipt_not_reproduced")
        self.assertEqual(check(h.priority(payload,.05)),"unsupported_input_not_evidence")
if __name__=="__main__": unittest.main()
