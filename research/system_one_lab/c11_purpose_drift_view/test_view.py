from copy import deepcopy
from hashlib import sha256
from pathlib import Path
import json,subprocess,sys,unittest
import view as v
from orderguard_autonomy._crypto import key_from_label,sign_b64
def signed(body):
    return {"body":body,"signature":sign_b64(key_from_label("C11 museum purpose sponsor fixture v1"),body)}
class PurposeTest(unittest.TestCase):
    def test_operator_comparison(self):
        cmd=[sys.executable,"-B",str(v.HERE/"view.py"),"--mode","compare"]
        raw=subprocess.check_output(cmd)
        self.assertEqual(raw,(v.HERE/"observed.json").read_bytes())
        arms=json.loads(subprocess.check_output(cmd+["--full-trace"]))["views"]
        orig,changed,note=arms
        self.assertEqual(orig["trace"],note["trace"])
        self.assertEqual(len({a["activity_commitment"] for a in arms}),1)
        self.assertEqual(orig["trace"][:6],changed["trace"][:6])
        self.assertEqual([r["original_baseline_native_cusum"] for r in orig["trace"]],[r["original_baseline_native_cusum"] for r in changed["trace"]])
        self.assertEqual((orig["active_alarm_first"],changed["active_alarm_first"]),("work-18",None))
        self.assertEqual((orig["trace"][-1]["local_exhibition_hours_last3"], orig["trace"][-1]["since_epoch_below_style_floor"]),(0,10))
        self.assertTrue(all(a["unauthorized_activity_finding"]=="not_inferred" and a["action"]=="none" for a in arms))
    def test_wrong_scope_tampered_or_late_signed_text_does_not_rewrite_past(self):
        fixture=v.source(); revision=fixture["one_possible_change"]; b=revision["body"]
        original=v.run(fixture,"original_only")
        invalid=[signed({**b,"scope":dict(b["scope"],desk="other")}),{**revision,"body":dict(b,target={"preservation":.5,"exhibition":.5})}]
        for rev in invalid:
            self.assertEqual(v.run({**fixture,"one_possible_change":rev},"signed_change")["trace"],original["trace"])
        # A late-known amendment with the original earlier effective date cannot excuse an already observed alarm.
        late=signed({**b,"recorded_at":"2025-03-07T12:00:00Z"})
        trace=v.run({**fixture,"one_possible_change":late},"signed_change")
        self.assertEqual(trace["trace"][:21],original["trace"][:21])
        self.assertEqual(trace["earlier_purpose_epochs_with_unadjudicated_alarm"],[1])
        self.assertEqual(trace["trace"][-1]["style_epoch"],2)
if __name__=="__main__": unittest.main()
