import unittest
import trial
class Controls(unittest.TestCase):
    def test_source_scope_independent_of_words(self):
        self.assertEqual(len({c[3] for c in trial.DATA[:3]}),1)
        for c,expected in zip(trial.DATA[:3],('adopted','not_established','not_established')):
            self.assertEqual(trial.filter_claim('adopted',trial.note(c),trial.witness(c),trial.ANCHORS),expected)
    def test_no_manufactured_yes(self):
        for c in trial.DATA:
            self.assertEqual(trial.filter_claim('not_established',trial.note(c),trial.witness(c),trial.ANCHORS),'not_established')
    def test_simulated_witness_integrity(self):
        c=trial.DATA[0]; n,w=trial.note(c),trial.witness(c)
        for invalid,proof in [(n,None),(dict(n,words='different'),w),(dict(n,record_id='unknown'),w),(n,dict(w,collection='other'))]:
            self.assertEqual(trial.filter_claim('adopted',invalid,proof,trial.ANCHORS),'not_established')
    def test_filter_cannot_judge_a_proposal(self):
        c=trial.DATA[4]
        self.assertEqual(trial.filter_claim('adopted',trial.note(c),trial.witness(c),trial.ANCHORS),'adopted')
        self.assertFalse(trial.EXPECTED[c[0]])
if __name__=='__main__': unittest.main()
