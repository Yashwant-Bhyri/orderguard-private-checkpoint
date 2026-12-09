from copy import deepcopy
from pathlib import Path
import tempfile,unittest
from experiment import *
from freeze import form
class Lab(unittest.TestCase):
    def setUp(self):
        self.events,self.gold=load();self.rows=parse_candidate(self.events);self.pr=propose(self.events);self.before=trace_core(self.events);self.dg=journal_hash(self.events)
    def gate(self,rows=None,pr=None,events=None,corefn=core):
        return assess(events or self.events,self.gold,self.pr if pr is None else pr,self.rows if rows is None else rows,self.before,self.dg,corefn)
    def query(self,b,r,c):return lookup(self.events,self.rows,b,r,c)
    def test_actual(self):
        d=run();self.assertTrue(d["gate"]["promoted_into_candidate_view"]);self.assertEqual((d["gate"]["new_query_candidate_matches"],d["simple_scan_matches"]),(9,9))
        self.assertEqual(d["journal_sha256_after"],d["journal_sha256_before"]);self.assertEqual(d["gate"]["core_replay_count"],44)
    def test_wait_for_new_form(self):
        self.assertIsNone(propose(self.events[:3]));self.assertEqual(propose(self.events[:4])["discovered_at"],4)
    def test_declaration_is_an_attributed_statement(self):
        d=self.query("A","S17",4);self.assertEqual(d["state"],"source_declares");self.assertIs(d["economic_authority"],False)
    def test_refers_to_proven_span_not_summary(self):
        d=self.query("A","S17",7);e=self.events[6];a,b=d["byte_span"]
        self.assertEqual(e.raw[a:b].decode(),d["quote"]);self.assertEqual(d["supersedes"],"C1");self.assertEqual(d["basis"],"O1")
        self.assertFalse(e.raw[:a].isascii())
    def test_no_cross_scope_override(self):
        self.assertEqual(self.query("A","S17",7)["state"],"source_withdraws");self.assertEqual(self.query("B","S17",7)["state"],"source_declares")
    def test_future_withdrawal_does_not_update_old_cut(self):
        self.assertEqual(self.query("A","S17",6)["source_id"],"C1");self.assertEqual(self.query("A","S17",7)["source_id"],"C2")
    def test_copied_notice_and_dangling_basis_never_become_new_facts(self):
        self.assertFalse(any(r["id"] in ("IM","BROKEN") for r in self.rows));self.assertEqual(self.query("A","S18",9)["state"],"no_source")
    def test_no_winner_on_unlinked_disagreement(self):
        b=form("S17","declared","O1","none","A separate declaration with unclear lineage.")
        newer=self.events+(Event(11,"A","other","S17","custodian-fixture","document",b,sha(b)),)
        self.assertEqual(lookup(newer,parse_candidate(newer),"A","S17",11)["state"],"ambiguous_sources")
    def test_forged_promoted_role_is_rejected(self):
        pr=deepcopy(self.pr);pr["capability"]="settlement_confirmation";self.assertFalse(self.gate(pr=pr)["promoted_into_candidate_view"])
    def test_dropped_fact_is_rejected(self):
        self.assertFalse(self.gate(rows=self.rows[:-1])["promoted_into_candidate_view"])
    def test_shifted_multibyte_span_fails(self):
        rs=deepcopy(self.rows);rs[0]["span"][0]-=1;self.assertFalse(self.gate(rows=rs)["promoted_into_candidate_view"])
    def test_tag_elevation_fails_even_if_quote_matches(self):
        rs=deepcopy(self.rows);rs[0]["tag"]="verified_settled";self.assertFalse(self.gate(rows=rs)["promoted_into_candidate_view"])
    def test_any_old_answer_change_blocks_promotion_even_if_utility_improves(self):
        def poisoned(ev,b,r,c):return ["madeup","not-original"] if (b,r,c)==("B","S18",2) else core(ev,b,r,c)
        d=self.gate(corefn=poisoned);self.assertEqual(d["new_query_candidate_matches"],9);self.assertFalse(d["promoted_into_candidate_view"])
    def test_mutating_archived_bytes_blocks_even_when_no_queried_value_changes(self):
        change=list(self.events);change[7]=change[7]._replace(raw=change[7].raw+b"!")
        self.assertFalse(self.gate(events=tuple(change))["promoted_into_candidate_view"])
if __name__=="__main__":unittest.main()
