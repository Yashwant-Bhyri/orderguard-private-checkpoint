"""Independent receiver recomputes packet digests from exact CLI process bytes."""
import hashlib
import json
import subprocess
import sys
import unittest
from pathlib import Path
import handoff as h
ROOT=Path(__file__).resolve().parent

def invoke(c,cap,packet_budget=None):
    return subprocess.run([sys.executable,'-B',str(ROOT/'handoff.py'),'--case',c,
                           '--max-declared-wire-bytes',str(cap)]+([] if packet_budget is None else ['--max-packet-bytes',str(packet_budget)]),capture_output=True,timeout=20)
def encode(x):
    return json.dumps(x,separators=(',',':'),sort_keys=True,ensure_ascii=False).encode()

class ReceiverChecks(unittest.TestCase):
    def test_budget_applied_to_actual_delivered_bytes(self):
        for c,pin in h.PINS.items():
            with self.subTest(c=c):
                source=h.read(c); packet=json.loads(source)['packet']; inner=encode(packet)
                generous=invoke(c,100000);self.assertEqual(generous.returncode,0);self.assertFalse(generous.stderr)
                wire=generous.stdout
                self.assertEqual(encode(json.loads(wire)),wire)
                self.assertGreater(len(wire),len(wire.decode('utf-8')))
                self.assertGreater(len(wire),len(inner))
                parts=json.loads(wire)['parts']
                self.assertEqual([row['type'] for row in parts],['host_note','read_only_evidence'])
                extracted=parts[1]['text'].encode(); self.assertEqual(extracted,inner)
                self.assertEqual(hashlib.sha256(extracted).hexdigest(),pin)
                exact=invoke(c,len(wire)); self.assertEqual(exact.returncode,0);self.assertEqual(exact.stdout,wire)
                for limit in (len(wire)-1,len(wire.decode('utf-8')),len(inner)):
                    short=invoke(c,limit);self.assertEqual(short.returncode,4);self.assertEqual(short.stdout,b'')
                    self.assertEqual(short.stderr,b'consumer wire capacity exceeded\n')
    def test_joined_two_budget_axes_with_optional_record(self):
        c='case-027'
        # Upstream owns required/optional selection. Downstream charges the actual bytes, no truncation.
        for required_or_full,expected_pin in ((4127,h.PINS[c]),(4601,h.OPTIONAL_LATE_PIN)):
            result=invoke(c,99999,required_or_full);self.assertEqual(result.returncode,0)
            wire=result.stdout; pkt=json.loads(wire)['parts'][1]['text'].encode()
            self.assertEqual(hashlib.sha256(pkt).hexdigest(),expected_pin)
            self.assertEqual(len(pkt),required_or_full)
            exact=invoke(c,len(wire),required_or_full)
            self.assertEqual(exact.returncode,0);self.assertEqual(exact.stdout,wire)
            short=invoke(c,len(wire)-1,required_or_full)
            self.assertEqual((short.returncode,short.stdout),(4,b''))
        # Inner shortage with huge outer budget: producer withholds; never emit a synthetic empty packet.
        unavailable=invoke(c,99999,4126)
        self.assertEqual((unavailable.returncode,unavailable.stdout,unavailable.stderr),(3,b'',b'reference unavailable\n'))
    def test_wrong_reference_or_partial_never_becomes_a_wire(self):
        c='case-027';source=h.read(c)
        for modify in (lambda o:o.update(status='unavailable'),lambda o:o.update(new_effect=True),
                       lambda o:o.update(grants_authority=True),lambda o:o['packet']['evidence'].pop(),
                       lambda o:o['packet'].update(case_id='case-051'),lambda o:o.update(packet_sha256='0'*64)):
            o=json.loads(source); modify(o)
            with self.assertRaises(ValueError): h.request(c,encode(o))
        with self.assertRaises(ValueError): h.request(c,b'{"packet":{}, "packet":{}}')
    def test_producer_diagnostics_are_not_a_canonical_payload(self):
        for c in h.PINS:
            raw=h.read(c);p=json.loads(raw);inner=encode(p['packet'])
            self.assertNotEqual(hashlib.sha256(raw).digest(),hashlib.sha256(inner).digest())
            self.assertGreater(len(raw),len(inner))
if __name__=='__main__': unittest.main()
