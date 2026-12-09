import hashlib,json,subprocess,sys,unittest
import card as c
class AuthorityFactsTest(unittest.TestCase):
    def test_actual_operator_contrast_unchanged_inputs(self):
        def pins(): return [hashlib.sha256(p.read_bytes()).hexdigest() for p in c.PINS]
        initial=pins()
        actual=subprocess.check_output([sys.executable,"-B",str(c.HERE/"card.py"),"--operation","contrast"])
        self.assertEqual(actual,(c.HERE/"observed.json").read_bytes())
        a,b=json.loads(actual)["cards"]; self.assertEqual(a["evidence"],b["evidence"])
        self.assertEqual((a["operation_check"]["native_preflight_reason"], b["operation_check"]["native_preflight_reason"]),("ok","unsigned-cap-or-opening"))
        self.assertTrue(a["operation_check"]["read_only_comparison"]["within_inclusive_signed_cap"])
        self.assertEqual(a["trade_or_execution_authority"],"not_established")
        self.assertTrue(all(r["action"]=="none" for r in [a,b])); self.assertEqual(initial,pins())
    def test_unsupported_role_scope_and_time_are_not_grants(self):
        canonical=c.inspect("compare")
        r=c.inspect("compare",actor="owner",at="2036-12-31T00:00:00Z")
        self.assertEqual(r["question_coverage"],canonical["question_coverage"])
        other=c.inspect("compare",book="BLUE")
        self.assertEqual(other["operation_check"]["native_preflight_reason"],"scope-mismatch")
        self.assertIsNone(other["operation_check"]["read_only_comparison"])
if __name__=="__main__": unittest.main()
