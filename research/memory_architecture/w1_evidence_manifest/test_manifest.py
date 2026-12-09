import copy
import json
import os
from pathlib import Path
import tempfile
import unittest
from check import h,safe_check
from demo import b,fresh,lines

class ManifestControls(unittest.TestCase):
    def setUp(self):
        parent=os.environ.get("OG_EVIDENCE_TEST_ROOT")
        if not parent: self.fail("Pass an explicit existing OG_EVIDENCE_TEST_ROOT before starting tests.")
        self.tmp=tempfile.TemporaryDirectory(dir=parent);self.addCleanup(self.tmp.cleanup)
        self.root=Path(self.tmp.name)/"bundle";self.pin=fresh(self.root)
    def check(self):
        return safe_check(self.root,"manifest.json","policy.json",self.pin)
    def read(self,n):return json.loads((self.root/n).read_bytes())
    def write(self,n,x):(self.root/n).write_bytes(b(x))
    def mismatch(self,edit,why):
        m=self.read("manifest.json");edit(m);self.write("manifest.json",m);self.assertEqual(self.check().get("error"),why)
    def reseal_test_record(self,role,rows):
        # In this test only the author deliberately freezes a contradictory complete fixture.
        m=self.read("manifest.json");meta=self.read("run.json");pol=self.read("policy.json")
        dest=m["artifacts"][role];raw=lines(rows);(self.root/dest["path"]).write_bytes(raw)
        dest["sha256"]=h(raw);meta["observed_sha256"][role]=h(raw)
        digest=h(b(meta));self.write("run.json",meta);m["artifacts"]["run"]["sha256"]=digest
        self.write("manifest.json",m);pol["pins"]["run"]=digest;self.write("policy.json",pol);self.pin=h(b(pol))
    def rows(self,role):
        return [json.loads(x) for x in (self.root/(role+".jsonl")).read_bytes().splitlines()]
    def test_fictional_baseline(self):
        r=self.check();self.assertTrue(r["integrity_pass"]);self.assertFalse(r["native_integration_certified"])
        self.assertEqual([r["counts"][k] for k in ("offered","decided","committed_economic_effects","test_cases")],[4,3,1,2])
    def test_corrupt_bytes(self):
        f=self.root/"effects.jsonl";f.write_bytes(f.read_bytes()+b" ");self.assertEqual(self.check()["error"],"artifact_digest_mismatch")
    def test_unilateral_promotion_to_integrated(self):
        self.mismatch(lambda m:m.update(boundary="integrated"),"boundary_promotion_or_mismatch")
    def test_forged_cli_and_manifest(self):
        p=self.read("policy.json");p["boundary"]="paper_cli";self.write("policy.json",p)
        self.mismatch(lambda m:m.update(boundary="paper_cli"),"policy_pin_mismatch")
    def test_recomputed_artifact_digest_not_witness(self):
        f=self.root/"effects.jsonl";f.write_bytes(f.read_bytes()+b" ")
        self.mismatch(lambda m:m["artifacts"]["effects"].update(sha256=h(f.read_bytes())),"sealed_observation_mismatch")
    def test_claims_tests_or_allows_as_commits(self):
        self.mismatch(lambda m:m["counts"].update(committed_economic_effects=2),"claims_do_not_match_distinct_counts")
    def test_false_zero_when_missing(self):
        o=self.rows("outcomes");o[1]["phases"]["queue"]["elapsed"]=0;self.reseal_test_record("outcomes",o)
        self.assertEqual(self.check()["error"],"missing_timing_imputed")
    def test_unbacked_zero_measured(self):
        o=self.rows("outcomes");o[1]["phases"]["queue"].update(state="measured",elapsed=0);self.reseal_test_record("outcomes",o)
        self.assertEqual(self.check()["error"],"measured_duration_without_matching_stamps")
    def test_zero_is_possible_when_stamps_exist(self):
        self.assertEqual(self.check()["phase_ticks"]["queue"],{"measured":1,"missing":1,"skipped":1,"min_ticks":0,"max_ticks":0})
    def test_fabricated_summary(self):
        self.mismatch(lambda m:m["timing"]["queue"].update(measured=2,missing=0),"timing_summary_false_precision")
    def test_forbidden_traversal(self):
        self.mismatch(lambda m:m["artifacts"]["runner"].update(path="../outside"),"bad_relative_path")
    def test_forbidden_absolute(self):
        self.mismatch(lambda m:m["artifacts"]["runner"].update(path="/etc/never-opened"),"bad_relative_path")
    def test_symlink_file(self):
        f=self.root/"runner.txt";f.unlink();f.symlink_to("../deliberately-absent")
        self.assertEqual(self.check()["error"],"unavailable_or_disallowed_root_or_file")
    def test_symlink_directory(self):
        (self.root/"bridge").symlink_to("..")
        self.mismatch(lambda m:m["artifacts"]["runner"].update(path="bridge/outside"),"unavailable_or_disallowed_root_or_file")
    def test_forbidden_hardlink(self):
        os.link(self.root/"runner.txt",self.root/"hardlink")
        self.assertEqual(self.check()["error"],"not_single_regular_file")
    def test_duplicate_economic_commit(self):
        r=self.rows("effects");r.append(dict(r[0],op_id="p3"));self.reseal_test_record("effects",r)
        self.assertEqual(self.check()["error"],"unmatched_or_duplicate_economic_commit")
    def test_tests_are_not_planned_work(self):
        r=self.rows("tests");r[0]["test_id"]="p1";self.reseal_test_record("tests",r)
        self.assertEqual(self.check()["error"],"test_identity_reused_as_work")
    def test_missing_explicit_phase(self):
        r=self.rows("outcomes");del r[0]["phases"]["queue"];self.reseal_test_record("outcomes",r)
        self.assertEqual(self.check()["error"],"phase_not_explicit")
    def test_declared_unused_artifact_not_silently_ignored(self):
        self.mismatch(lambda m:m["artifacts"].update(extra={"path":"sibling","sha256":"0"*64}),"artifact_roles_missing_or_unknown")
if __name__=="__main__":unittest.main()
