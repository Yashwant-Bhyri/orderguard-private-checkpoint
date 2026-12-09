"""These are tests of our independent read projector, not trials of the runtime."""
from copy import deepcopy
import unittest
import read

class Refusal(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.w=read.json.loads(read.closed(read.SRC/'typed-retained.json',read.RUNPIN),object_pairs_hook=read.pairs)
        cls.record,cls.cut=read.reconstruct()
    def test_no_upgrade_on_mismatching_source_bytes(self):
        w=deepcopy(self.w);w['source']['text']['display']+=' (revised, not enrolled)'
        with self.assertRaisesRegex(ValueError,'source record'):read.adjudicate(w,self.record,self.cut)
    def test_no_data_credit_for_system_label(self):
        w=deepcopy(self.w)
        w['following_tool_result']['occurrences'][0]['role']='system'
        with self.assertRaisesRegex(ValueError,'wrong native output'):read.adjudicate(w,self.record,self.cut)
    def test_missing_proof_is_not_ordinary_exposure(self):
        w=deepcopy(self.w)
        w['first_ordinary_explicit_restart']['occurrences']=[]
        with self.assertRaisesRegex(ValueError,'missing or privileged'):read.adjudicate(w,self.record,self.cut)
    def test_offset_length_does_not_replace_call_binding(self):
        w=deepcopy(self.w)
        w['following_tool_result']['occurrences'][0]['toolCallId']='some-other-call'
        with self.assertRaisesRegex(ValueError,'wrong native output'):read.adjudicate(w,self.record,self.cut)
if __name__=='__main__':unittest.main()
