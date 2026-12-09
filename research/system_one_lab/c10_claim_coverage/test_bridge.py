import hashlib
import json
import subprocess
import sys
import unittest
from pathlib import Path
import bridge

class ConsumerRead(unittest.TestCase):
    def test_operator_reads_and_does_not_change_measured_inputs(self):
        sources=[bridge.HERE/'mixed-draft.txt',bridge.WIT/'NATIVE_WITNESS_AFTER.json', bridge.TELL/'paper_owner_receipt.json',
                 bridge.ROOT/'research/memory_architecture/w1_paper_order_lifecycle/fixture/held.sqlite']
        hashes=lambda:[hashlib.sha256(s.read_bytes()).hexdigest() for s in sources]
        before=hashes()
        raw=subprocess.check_output([sys.executable,'-B',str(bridge.HERE/'bridge.py'),'--check-paper-draft'])
        self.assertEqual(raw,(bridge.HERE/'observed.json').read_bytes())
        self.assertEqual(before,hashes())
        r=json.loads(raw)
        body=sources[0].read_bytes()
        for entry in r['coverage']:
            lo,hi=entry['span_utf8']
            self.assertEqual(body[lo:hi],entry['text'].encode())
        self.assertEqual(r['operator_decision'],'revise')
        self.assertEqual([(f['kind'],f['ticker'],f['severity']) for f in r['native_findings']],[('pending_as_done','SYN','material')])
        self.assertEqual([i['coverage'] for i in r['coverage']],['direct_local_observation','contradicted_by_local_paper_state',
                          'outside_order_checker_not_established','outside_order_checker_not_established'])
        self.assertEqual(r['counter_read']['native_findings'],[])
        self.assertNotEqual(r['separate_channel_receipt']['for_body_sha256'],r['draft']['sha256'])

if __name__=="__main__": unittest.main()
