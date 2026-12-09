import json
import unittest
import progress as p

class ClosedProgress(unittest.TestCase):
    def setUp(self):
        self.m, self.full = p.load("full")
        _, self.short = p.load("short")
        _, self.hole = p.load("hole")

    def test_same_high_watermark_is_not_same_knowledge(self):
        full = p.receipt(self.m,self.full)
        hole = p.receipt(self.m,self.hole)
        for r in (full,hole):
            self.assertEqual(7,r["local_capture"]["highest_present_seq"])
            self.assertEqual([],r["observed_matching_sequences"])
            self.assertEqual((p.SOURCE,p.SCOPE),(r["source"],r["scope"]))
        self.assertEqual(("NO_MATCH_IN_THIS_SOURCE_THROUGH_CUT",[],7),
                         (full["finding"],full["missing_sequences"],full["local_capture"]["highest_contiguous_seq"]))
        self.assertEqual(("UNKNOWN",[5],4),
                         (hole["finding"],hole["missing_sequences"],hole["local_capture"]["highest_contiguous_seq"]))

    def test_append_one_and_reopen_previous_receipt(self):
        old = p.receipt(self.m,self.short)
        self.assertEqual(("UNKNOWN",[7],6),(old["finding"], old["missing_sequences"],old["local_capture"]["highest_contiguous_seq"]))
        row7 = self.full.splitlines(keepends=True)[-1]
        new, r = p.advance(self.m,self.short,row7)
        self.assertEqual(self.full,new)
        self.assertEqual("NO_MATCH_IN_THIS_SOURCE_THROUGH_CUT",r["finding"])
        self.assertEqual(old,p.receipt(self.m,self.short))
        self.assertEqual(old["observed_evidence"],r["observed_evidence"][:-1])

    def test_open_coverage_does_not_hide_existing_matching_row(self):
        r = p.receipt(self.m,self.hole,ticket="B")
        self.assertEqual(("MATCH_OBSERVED","UNKNOWN_MISSING_SEQUENCE",[6]),
                         (r["finding"],r["coverage"],r["observed_matching_sequences"]))
        proof = next(x for x in r["observed_evidence"] if x["seq"] == 6)
        lo,hi=proof["byte_range"]
        fragment=self.hole[lo:hi]
        self.assertEqual(proof["sha256"],p.sha(fragment))
        self.assertEqual(("B","confirmed"),(json.loads(fragment)["ticket"],json.loads(fragment)["kind"]))

    def test_cannot_repair_hole_or_rewrite_history_by_appending(self):
        with self.assertRaisesRegex(ValueError,"duplicate, rewind"):
            p.advance(self.m,self.hole,self.full.splitlines(keepends=True)[4])
        with self.assertRaisesRegex(ValueError,"disagrees"):
            p.receipt(self.m,self.full.replace(b'"confirmed"',b'"requested"'))

    def test_frontier_and_scope_not_chosen_by_candidate(self):
        with self.assertRaisesRegex(ValueError,"wrong frontier pin"):
            p.receipt(self.m.replace(b'"through_seq":7',b'"through_seq":6'),self.short)
        with self.assertRaisesRegex(ValueError,"requested source and scope"):
            p.receipt(self.m,self.full,scope="book-green")
        r=p.receipt(self.m,b"")
        self.assertEqual("UNKNOWN",r["finding"])
        self.assertIsNone(r["local_capture"]["highest_present_seq"])
        self.assertIsNone(r["local_capture"]["ingestion_wall_time"])

    def test_global_envelopes_are_not_a_per_book_clock_or_semantics(self):
        # Distinct scoped catalog, with an opaque other-book occurrence. No UTC invented.
        rows = [(1,b"Blue receipt"),(2,b"opaque:other-book"),(3,b"Blue note")]
        kw = dict(source="paper-journal",clock_id="global_ingress_seq",
                  envelope_scope="all enrolled headers",cutoff_seq=3,cutoff_label="after ingress 3")
        manifest = {"format":"og.source-frontier.envelopes.v1", "source":kw["source"],
                    "clock_id":kw["clock_id"],"envelope_scope":kw["envelope_scope"],"first_seq":1,
                    "through_seq":3,"cutoff_label":kw["cutoff_label"],
                    "rows":[{"seq":n,"sha256":p.sha(raw)} for n,raw in rows]}
        m=(json.dumps(manifest,sort_keys=True,separators=(",",":"))+"\n").encode()
        pin=p.sha(m)
        r=p.check_coverage(m,pin,observed=rows,**kw)
        self.assertEqual("COMPLETE_FOR_PINNED_CUT",r["coverage"])
        self.assertNotIn("finding",r)
        self.assertNotIn("opaque:",json.dumps(r))
        sparse=p.check_coverage(m,pin,observed=[rows[0],rows[2]],**kw)
        self.assertEqual(([2],1,3),(sparse["missing_sequences"],sparse["highest_contiguous_seq"],sparse["highest_present_seq"]))
        with self.assertRaisesRegex(ValueError,"clock"):
            p.check_coverage(m,pin,observed=rows,**dict(kw,clock_id="per_book_seq"))
        with self.assertRaisesRegex(ValueError,"commitment"):
            p.check_coverage(m,pin,observed=[rows[0],(2,rows[2][1])],**kw)

if __name__=="__main__":unittest.main()
