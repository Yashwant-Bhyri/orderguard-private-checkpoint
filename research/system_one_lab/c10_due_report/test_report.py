import json
import unittest
import report as r

class StagedReportTest(unittest.TestCase):
    def test_paper_sequence_is_not_an_external_send(self):
        earliest=r.inspect("2026-12-15T14:59:59Z",True)
        self.assertEqual(earliest["documents"],[])
        ack=r.inspect("2026-12-15T15:01:00Z",True)
        self.assertEqual((ack["desk_inbox_ack"],ack["documents"][0]["paper_owner_channel"],ack["review_completion"]),
                         ("evidenced","no_matching_receipt","unknown"))
        channel=r.inspect("2026-12-15T15:01:30Z",True)
        self.assertEqual((channel["documents"][0]["paper_owner_channel"],channel["review_completion"]),
                         ("destination_accepted_exact_bytes","unknown"))
        with_update=r.inspect("2026-12-15T15:02:00Z",True)
        initial,new=with_update["documents"]
        self.assertEqual((initial["body_utf8"],initial["body_sha256"],initial["written_at"]),
                         tuple(ack["documents"][0][k] for k in ("body_utf8","body_sha256","written_at")))
        self.assertEqual(new["appends_to_body_sha256"],initial["body_sha256"])
        self.assertEqual(new["paper_owner_channel"],"no_matching_receipt")
        self.assertEqual((with_update["review_completion"],with_update["underlying_crate_arrival"],with_update["actual_external_delivery"]),
                         ("registrar_evidenced","unknown","not_attempted"))
        for doc in [initial,new]: self.assertEqual(doc["human_read_status"],"unknown")

    def test_same_bytes_wrong_recipient_and_same_recipient_different_bytes(self):
        now="2026-12-15T15:02:00Z"
        original=r.inspect(now)["documents"][0]
        receipt=json.loads(r.pinned(r.HERE/"paper_owner_receipt.json"))
        self.assertTrue(r.accepts(original,receipt,r.instant(now)))
        self.assertFalse(r.accepts(original,dict(receipt,destination="paper-owner:south-gallery"),r.instant(now)))
        self.assertFalse(r.accepts(original,dict(receipt,body_sha256="a"*64),r.instant(now)))

if __name__=="__main__": unittest.main()
