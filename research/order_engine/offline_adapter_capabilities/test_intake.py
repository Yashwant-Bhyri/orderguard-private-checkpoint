import json,unittest
import intake as i
class SavedProposal(unittest.TestCase):
    def test_existing_bytes_admit_intent_not_fill(self):
        raw=(i.ROOT/i.SOURCE).read_bytes()
        r=i.admit(raw); lo,hi=r["locator"]["byte_range"];span=raw[lo:hi]
        obj=json.loads(span)
        self.assertEqual(i.sha(span),r["locator"]["span_sha256"])
        self.assertEqual(obj["bank_id"],r["proposal_reference"]["bank_id"])
        self.assertEqual(829,r["proposed_intent"]["quantity"])
        self.assertTrue("orderCount 0" in obj["proposal"]["rationale"]) # untrusted narrative, no operator order count supplied
        self.assertEqual("NOT_REPRESENTED",r["order_or_execution_outcome"])
        self.assertEqual("REFUSED_WRONG_EVIDENCE_CLASS",r["execution_reducer_admission"])
        self.assertIn("per_execution_id",r["unsupported"])
        self.assertIn("supersedes_execution_id",r["unsupported"])
        self.assertNotIn("rationale",r["proposed_intent"])
    def test_quote_or_altered_submission_is_not_admitted(self):
        quote=i.ROOT/"receiver/futu-adapter/results/offline-quote-fixture.json"
        actual=(i.ROOT/i.SOURCE).read_bytes()
        for x in (quote.read_bytes(), actual.replace(b'"quantity": 829',b'"quantity": 830',1)):
            with self.assertRaisesRegex(ValueError,"different fixture"):
                i.admit(x)
if __name__=="__main__":unittest.main()
