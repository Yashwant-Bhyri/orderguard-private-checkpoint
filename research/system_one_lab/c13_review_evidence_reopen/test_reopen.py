from pathlib import Path
import subprocess,json,sys,unittest
from unittest.mock import patch
import reopen as r
class ReasonHistory(unittest.TestCase):
    def test_cli_reproduces_historical_view_and_selective_reopen(self):
        prior=subprocess.check_output([sys.executable,"-B",str(r.C13/"history.py"),"--stage","3"])
        self.assertEqual(prior,r.SRC.read_bytes())
        output=subprocess.check_output([sys.executable,"-B",str(r.HERE/"reopen.py"),"--case","contrast"])
        self.assertEqual(output,(r.HERE/"observed.json").read_bytes())
        w,m=json.loads(output)["views"]; h=json.loads(prior)
        for v in [m,w]:
            self.assertEqual(v["reason_history"][:-1],h["history"])
            self.assertEqual(v["historical_resolution"]["reason"],h["review_questions"]["requested_quantity"])
            self.assertEqual(v["independent_authority_question"],h["review_questions"]["actor_authority"])
            b=v["unrelated_case"]; self.assertEqual(b["before_record_sha256"],b["after_record_sha256"]);self.assertFalse(b["reassessed"])
            self.assertIsNone(v["active_quantity_question"]["active_finding"]);self.assertEqual(v["cash_or_order_permission"],"not_conferred")
        self.assertEqual(w["active_quantity_question"]["state"],"reopened")
        self.assertNotEqual(w["quantity_evidence_status"],m["quantity_evidence_status"])
    def test_exact_typed_target_only_and_no_missing_source_fallback(self):
        h=r.pinned(r.SRC);ev=r.pinned(r.W);receipt=r.PINS[r.OLD]
        check=lambda x:r.admit(x,h,"requested_quantity",receipt)
        self.assertTrue(check(ev))
        for d in ({"scope":dict(ev["scope"],book="B")},{"scope":dict(ev["scope"],case_revision="paper-review/0")},
                  {"reason_id":"actor_authority"},{"target_receipt_sha256":"0"*64},{"sequence":3},{"effect":"missing"}):
            self.assertFalse(check({**ev,**d}))
        opened=[]; original=Path.read_bytes
        def spy(p):opened.append(p);return original(p)
        with patch.object(Path,"read_bytes",spy):r.view("missing")
        self.assertNotIn(r.OLD,opened);self.assertNotIn(r.W,opened);self.assertIn(r.EMPTY,opened)
if __name__=="__main__":unittest.main()
