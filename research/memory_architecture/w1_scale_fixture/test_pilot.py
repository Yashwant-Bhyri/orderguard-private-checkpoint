"""Boundary, fault-sensitivity and reproducibility tests. No product code imported."""
import copy, json, tempfile, unittest
from pathlib import Path
import generate
import verify

HERE=Path(__file__).resolve().parent
ORACLE=json.loads((HERE/"oracle.json").read_text())
def rows(): return generate.timeline(generate.SEEDS[0],slots=1)
def pick(rs,scope,kind,**fields):
    return next(r for r in rs if (r["tenant"],r["book"])==scope and r["kind"]==kind
                and all(r["data"].get(k)==v for k,v in fields.items()))

class PaperFixtureTests(unittest.TestCase):
    def test_wrong_book_on_late_correction(self):
        rs=rows(); pick(rs,("T00","A"),"reference",revision=2)["book"]="B"
        with self.assertRaisesRegex(verify.Invalid,"temporal/correction_committed/T00"): verify.audit(rs,ORACLE,"correction")

    def test_time_travel_on_delayed_commit(self):
        rs=rows(); r=pick(rs,("T00","A"),"reference",revision=2)
        r["commit_at"]=r["observed_at"]
        with self.assertRaisesRegex(verify.Invalid,"temporal/seen_not_committed/T00"): verify.audit(rs,ORACLE,"correction")

    def test_archived_report_rewritten(self):
        rs=rows();pick(rs,("T00","A"),"report_issued")["data"]["observed_value"]=15
        with self.assertRaisesRegex(verify.Invalid,"temporal/issued/T00"): verify.audit(rs,ORACLE,"correction")

    def test_early_release_without_ordered_terminal(self):
        rs=rows();r=pick(rs,("T00","A"),"cancel_request");r.update(kind="cancel_terminal",source_role="simulated_receiver")
        with self.assertRaisesRegex(verify.Invalid,"terminal without earlier request"): verify.audit(rs,ORACLE,"correction")

    def test_changed_duplicate_falsely_appears_new(self):
        rs=rows()
        duplicate=[r for r in rs if r["kind"]=="partial" and r["tenant"]=="T00"][-1];duplicate["source_id"]="FILL-2"
        with self.assertRaisesRegex(verify.Invalid,"ledger/duplicate/T00"): verify.audit(rs,ORACLE,"correction")

    def test_tampered_duplicate_payload_quarantined(self):
        rs=rows()
        duplicate=[r for r in rs if r["kind"]=="partial" and r["tenant"]=="T00"][-1];duplicate["data"]["units"]+=1
        with self.assertRaisesRegex(verify.Invalid,"inconsistent duplicate"): verify.audit(rs,ORACLE,"correction")

    def test_unknown_kind_not_silently_accepted(self):
        rs=rows();r=pick(rs,("T01","A"),"noise");r["kind"]="unknown_pilot_type"
        with self.assertRaisesRegex(verify.Invalid,"unknown/role-inconsistent"): verify.audit(rs,ORACLE,"correction")

    def test_equal_time_reorder_killed_even_if_totals_unchanged(self):
        rs=rows()
        a=pick(rs,("T00","A"),"proposal",order_id="O1");b=pick(rs,("T00","A"),"proposal",order_id="O3")
        # Reassign arrivals, keeping economic amounts and valid contiguous durable sequence numbers.
        a["data"],b["data"]=b["data"],a["data"];a["source_id"],b["source_id"]=b["source_id"],a["source_id"]
        with self.assertRaisesRegex(verify.Invalid,"tie/order/T00"): verify.audit(rs,ORACLE,"correction")

    def test_scope_control_stays_absent(self):
        rs=rows();r=pick(rs,("T00","B"),"reference");r["tenant"]="T01"; r["book"]="A"
        with self.assertRaisesRegex(verify.Invalid,"temporal/issued/T01|scope/other_book"): verify.audit(rs,ORACLE,"correction")

    def test_byte_corruption_and_resealed_semantic_corruption(self):
        with tempfile.TemporaryDirectory(dir=HERE) as t:
            d=Path(t);m=generate.generate(d,generate.SEEDS[0]);file=d/"timeline.jsonl"
            rs=[json.loads(x) for x in file.read_text().splitlines()]
            pick(rs,("T00","A"),"reference",revision=2)["data"]["value"]=150
            file.write_bytes(b"".join(generate.wire(r) for r in rs))
            with self.assertRaisesRegex(verify.Invalid,"digest mismatch"):verify.verify(d)
            m["sha256"]["timeline.jsonl"]=generate.sha(file.read_bytes())
            (d/"fixture-manifest.json").write_bytes(generate.wire(m))
            with self.assertRaisesRegex(verify.Invalid,"temporal/correction_committed/T00"):verify.verify(d)

    def test_resealed_missing_retry_with_unchanged_ledger_rejected(self):
        with tempfile.TemporaryDirectory(dir=HERE) as t:
            d=Path(t);m=generate.generate(d,generate.SEEDS[0]);file=d/"timeline.jsonl"
            rs=[json.loads(x) for x in file.read_text().splitlines()];n=len(rs)
            rs=[r for r in rs if not (r["kind"]=="partial" and r["tenant"]=="T00" and r["commit_at"]=="2027-03-20T10:02:30Z")]
            self.assertEqual(len(rs),n-1)
            for i,r in enumerate(rs,1):r["fixture_seq"]=i
            file.write_bytes(b"".join(generate.wire(r) for r in rs))
            m["sha256"]["timeline.jsonl"]=generate.sha(file.read_bytes());m["rows"]=len(rs)
            (d/"fixture-manifest.json").write_bytes(generate.wire(m))
            with self.assertRaisesRegex(verify.Invalid,"coverage/exact_partial_scopes"):verify.verify(d)

    def test_extra_identical_retry_in_other_book_rejected(self):
        rs=rows();extra=copy.deepcopy([r for r in rs if r["kind"]=="partial"][-1]);extra["book"]="B";extra["tenant"]="T00"
        rs.append(extra);rs.sort(key=lambda r:r["commit_at"])
        for i,r in enumerate(rs,1):r["fixture_seq"]=i
        with self.assertRaisesRegex(verify.Invalid,"coverage/exact_partial_scopes"):verify.audit(rs,ORACLE,"correction")

    def test_wrong_expected_file_rejected_even_if_manifest_resealed(self):
        with tempfile.TemporaryDirectory(dir=HERE) as t:
            d=Path(t);m=generate.generate(d,generate.SEEDS[0]);file=d/"expected.json";file.write_bytes(file.read_bytes()+b" ")
            m["sha256"]["expected.json"]=generate.sha(file.read_bytes());(d/"fixture-manifest.json").write_bytes(generate.wire(m))
            with self.assertRaisesRegex(verify.Invalid,"not the local frozen"):verify.verify(d)

    def test_matched_pair_changes_exactly_one_event(self):
        for seed in generate.SEEDS:
            original=generate.timeline(seed);twin=generate.timeline(seed,twin=True)
            def strip(rs): return [{k:v for k,v in r.items() if k!="fixture_seq"} for r in rs]
            reference_correction=pick(original,("T00","A"),"reference",revision=2)
            self.assertEqual(strip(twin),strip([r for r in original if r is not reference_correction]))

    def test_same_seed_repeat_and_different_noise(self):
        seen=set()
        for seed in generate.SEEDS:
            a=generate.timeline(seed);b=generate.timeline(seed)
            self.assertEqual(b"".join(map(generate.wire,a)),b"".join(map(generate.wire,b)))
            seen.add(generate.sha(b"".join(generate.wire(r) for r in a if r["kind"]=="noise")))
        self.assertEqual(len(seen),3)

if __name__=="__main__": unittest.main()
