"""Discrimination tests for the actual validator CLI; native shapes here are provisional."""
from copy import deepcopy
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

import accept as gate
import synthetic_fixture as authors

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]


class Acceptance(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.scratch=tempfile.TemporaryDirectory(prefix="og-held-preflight-test-")
        cls.addClassCleanup(cls.scratch.cleanup)
        cls.root=Path(cls.scratch.name).resolve()/"fixture"
        cls.manifest=authors.build(cls.root,HERE.parent/"w1_canonical_memory_intake")
        cls.raw=cls.manifest.read_bytes()
        cls.enrollment=gate.decode(cls.raw)

    def cli(self, path=None, digest=None, *, preflight=True, repo=ROOT):
        env={k:os.environ[k] for k in ("PATH","HOME") if k in os.environ}
        argv=[sys.executable,"-B",str(HERE/"accept.py"),"--repo",str(repo)]
        if preflight:
            argv.append("--preflight")
        if path is not None:
            argv.extend(("--enrollment",str(path),"--sha256",digest or gate.sha(path.read_bytes())))
        output=subprocess.run(argv,env=env,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=25,check=False)
        self.assertEqual(output.stderr,b"")
        return output.returncode,json.loads(output.stdout)

    def alternate(self,label,obj):
        path=self.root/(label+".json")
        authors.write(path,obj)
        return path

    def check_failure(self,path,reason):
        code,result=self.cli(path)
        self.assertEqual((code,result["status"],result["reason"]),(1,"FAIL_ACCEPTANCE",reason))
        self.assertNotIn("observed",result)  # failed acceptance returns no proof bytes

    def test_official_gate_cannot_pass_with_provisional_or_missing_inputs(self):
        for path in (None,self.manifest):
            code,result=self.cli(path,preflight=False)
            self.assertEqual((code,result["status"],result["reason"]),
                             (3,"BLOCKED_REAL_HARNESS","STOCK_NATIVE_REVIEW_PRODUCER_NOT_ENROLLED"))
        code,result=self.cli()
        self.assertEqual((code,result["status"],result["reason"]),
                         (3,"BLOCKED_REAL_HARNESS","INDEPENDENT_ENROLLMENT_REQUIRED"))

    def test_actual_fresh_mcp_positive_lag_scope_review_and_sibling(self):
        code,result=self.cli(self.manifest)
        self.assertEqual((code,result["status"]),(0,"PREFLIGHT_MATCH"),result)
        self.assertEqual(result["official_native_gate"],"BLOCKED_REAL_HARNESS")
        self.assertEqual(result["native_blocker"],"STOCK_NATIVE_REVIEW_PRODUCER_NOT_ENROLLED")
        values=result["observed"]
        self.assertEqual(len({case["child_pid"] for case in values.values()}),len(gate.PHASES))
        prior, lag, fresh, foreign=(values[k] for k in ("prior","lag","corrected","foreign_same_id"))
        self.assertEqual(prior["attached_proof"]["quote"],"Parameter FICT-A01 = 25")
        self.assertEqual((lag["reader_status"],lag["attached_proof"]),("PUBLICATION_LAG",None))
        self.assertEqual(fresh["attached_proof"]["quote"],"Parameter FICT-A01 = 15")
        self.assertEqual((foreign["reader_status"],foreign["consumer_status"],foreign["attached_proof"]),
                         ("EVIDENCE_RESOLVED","WITHHELD_WRONG_SCOPE",None))
        other=values["same_scope_other_review"]
        self.assertEqual((other["reader_status"],other["consumer_status"],other["attached_proof"]),
                         ("EVIDENCE_RESOLVED","WITHHELD_WRONG_REVIEW",None))
        self.assertEqual(other["known_frontier"],prior["known_frontier"])
        self.assertEqual(other["wire_response_sha256"],prior["wire_response_sha256"])
        self.assertEqual(values["sibling_prior"]["attached_proof"],values["sibling_during_lag"]["attached_proof"])
        self.assertEqual(values["sibling_during_lag"]["attached_proof"],values["sibling_after"]["attached_proof"])
        self.assertIn("Independent sibling",values["sibling_after"]["attached_proof"]["quote"])
        self.assertEqual(result["native_hold_checks"]["target"]["hold"],{"state":"held","reserved_cents":9000})
        self.assertEqual(result["native_hold_checks"]["target"]["native_head"]["seq"],2)
        self.assertEqual(fresh["known_frontier"]["sequence"],3)

    def test_external_pin_and_missing_local_stock_mcp_do_not_pass(self):
        code,result=self.cli(self.manifest,"0"*64)
        self.assertEqual((code,result["reason"]),(1,"PINNED_BYTES_MISMATCH"))
        with tempfile.TemporaryDirectory() as missing:
            code,result=self.cli(self.manifest,repo=Path(missing))
        self.assertEqual((code,result["reason"]),(3,"LOCAL_MCP_STDIO_UNAVAILABLE"))

    def test_equal_but_absent_or_empty_native_records_do_not_pass(self):
        enrollment=deepcopy(self.enrollment)
        empty=self.alternate("empty-records",{})
        for name in ("before","after"):
            enrollment["native"]["target"][name]=authors.ref(self.root,empty)
        self.check_failure(self.alternate("empty-enrollment",enrollment),"PROVISIONAL_NATIVE_SCHEMA")
        enrollment=deepcopy(self.enrollment)
        enrollment["native"]["target"]["before"]["file"]="missing-producer.json"
        self.check_failure(self.alternate("absent-enrollment",enrollment),"PINNED_FILE_UNAVAILABLE")

    def test_changed_head_hold_or_exposure_is_not_hidden_by_new_file_hash(self):
        for field,mutate,reason in [
            ("head",lambda row:row["native_head"].update(seq=1),"NATIVE_IDENTITY_OR_HEAD_MISMATCH"),
            ("review",lambda row:row["review"].update(review_id="ambiguous-fallback"),"PERSISTED_REVIEW_RECORD_MISMATCH"),
            ("hold",lambda row:row["hold"].update(reserved_cents=0),"EXPECTED_POSITIVE_HOLD_MISSING"),
            ("exposure",lambda row:row["exposure"].update(reserved_cents=0),"EXPECTED_EXPOSURE_MISSING"),
        ]:
            with self.subTest(field=field):
                envelope=deepcopy(self.enrollment)
                initial=self.root/envelope["native"]["target"]["after"]["file"]
                mutated=json.loads(initial.read_bytes())
                mutate(mutated)
                changed=self.alternate("changed-native-"+field,mutated)
                envelope["native"]["target"]["after"]=authors.ref(self.root,changed)
                self.check_failure(self.alternate("changed-enrollment-"+field,envelope),reason)

    def test_other_review_control_cannot_change_memory_inputs_or_reuse_review(self):
        envelope=deepcopy(self.enrollment)
        envelope["phases"]["same_scope_other_review"]["query"]["valid_at"]+=1
        self.check_failure(self.alternate("other-review-changed-query",envelope),
                           "OTHER_REVIEW_CHANGED_MEMORY_INPUTS")
        envelope=deepcopy(self.enrollment)
        envelope["native"]["other_review"]=envelope["native"]["target"]
        envelope["phases"]["same_scope_other_review"]=envelope["phases"]["prior"]
        self.check_failure(self.alternate("other-review-reuses-target",envelope),
                           "OTHER_REVIEW_CONTROL_MUST_DIFFER_ONLY_BY_REVIEW")
        envelope=deepcopy(self.enrollment)
        entry=envelope["native"]["other_review"]
        row=gate.decode(gate.load_ref(self.root,entry["before"]))
        row["exposure"]["filled_cents"]+=1
        entry["expected_exposure"]=row["exposure"]
        for stage in ("before","after"):
            revised=self.alternate(f"other-review-exposure-{stage}",row)
            entry[stage]=authors.ref(self.root,revised)
        self.check_failure(self.alternate("other-review-changes-exposure",envelope),
                           "OTHER_REVIEW_CONTROL_MUST_DIFFER_ONLY_BY_REVIEW")

    def test_exact_occurrence_even_if_duplicate_quote_has_same_digest(self):
        envelope=deepcopy(self.enrollment)
        proof=envelope["phases"]["prior"]["proof"]
        raw=gate.load_ref(self.root,proof["source"])
        quote=raw[proof["start"]:proof["end"]]
        earlier=raw.index(quote)
        self.assertLess(earlier,proof["start"])
        proof["start"],proof["end"]=earlier,earlier+len(quote)
        envelope["phases"]["same_scope_other_review"]["proof"]=deepcopy(proof)
        self.check_failure(self.alternate("alternate-span",envelope),"MCP_EXACT_SOURCE_MISMATCH")

    def test_resolved_proof_while_publication_should_lag_is_rejected(self):
        envelope=deepcopy(self.enrollment)
        envelope["phases"]["lag"]=envelope["phases"]["corrected"]
        self.check_failure(self.alternate("fallback-proof",envelope),"MCP_SCOPE_FRONTIER_OR_STATUS")


if __name__=="__main__":
    unittest.main()
