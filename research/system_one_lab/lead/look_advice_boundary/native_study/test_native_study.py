from pathlib import Path
import json
import tempfile
import unittest
from witness import run, study, NOW, fixture, read_advisory, Look

class Tests(unittest.TestCase):
    def test_study_readout(self):
        v=run(); rows=v["after_actual_study_writer"]; c=v["strict_score_cli"]
        self.assertEqual(c["recorded_unique"],7)
        self.assertEqual(c["outcomes"],dict(no_added_objection=1,hold_suggested=3,unclear=1,unavailable=2))
        self.assertEqual(c["objections_with_all_claimed_sources_shown"],1)
        self.assertEqual(c["other_objections_including_no_citations"],2)
        self.assertEqual(v["scripted_turns_per_new_read"],[2,2,2,2,0,2,1])
        self.assertEqual(rows[1]["reason"],rows[2]["reason"])
        self.assertEqual(rows[1]["claimed_source_exposure"],[["paper-shelf-original","source_content_shown"]])
        self.assertEqual(rows[2]["claimed_source_exposure"],[])
        self.assertEqual(rows[5]["claimed_source_exposure"],[["unopened-paper-source","not_observed_in_tracked_tool_evidence"]])
        self.assertIsNone(v["before_native_look"][0]["returned"])
        self.assertIsNone(v["before_native_look"][4]["returned"])

    def test_strict_no_objection_and_stale_read(self):
        db=fixture("A");self.addCleanup(db.db.close)
        for text in ("go?","go\nI am not sure",["go"],"stop:", "stop: test\nother"):
            s=read_advisory(Look(db, lambda _:json.dumps(dict(answer=text,sources=[]))), "shelf", NOW)
            self.assertEqual(s["status"],"unclear")
        look=Look(db,lambda _: self.fail("reader used"),news=lambda _:self.fail("feed used"))
        self.assertEqual(read_advisory(look,"shelf",NOW,symbol="FICT")["basis"], "news_stale")

    def test_files_never_mixed_overwritten_or_scored_twice(self):
        with tempfile.TemporaryDirectory() as td:
            f=Path(td)/"data";f.write_text('{"arm":"legacy","held":null}\n')
            with self.assertRaises(ValueError):study.strict_score("new",path=f)
            with self.assertRaises(FileExistsError):study.strict_run("new",requests=[],ask=lambda _:None,path=f)
            self.assertEqual(f.read_text(),'{"arm":"legacy","held":null}\n')
            db=fixture("E");self.addCleanup(db.db.close)
            q=Path(td)/"duplicate";study.strict_run("new",requests=[("m",0,"A",db,"review",NOW)]*2,
                                                     ask=lambda _:self.fail("reader used"),path=q)
            with self.assertRaises(ValueError):study.strict_score("new",path=q)

if __name__=="__main__":unittest.main()
