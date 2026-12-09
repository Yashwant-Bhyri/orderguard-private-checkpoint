import importlib.util,json,subprocess,sys,unittest
from pathlib import Path
from unittest.mock import patch
D=Path(__file__).resolve().parent
sp=importlib.util.spec_from_file_location('og_paper_capacity_owner_entry',D/'project.py')
p=importlib.util.module_from_spec(sp);sp.loader.exec_module(p)

class OwnerOnly(unittest.TestCase):
    def test_exact_scoped_fresh_outputs(self):
        actual={}
        for slot,opts,name in [('demo-red',[],'red'),('demo-blue',[],'blue'),('demo-blue',['--ledger-only'],'blue-ledger-only')]:
            raw=subprocess.check_output([sys.executable,'-I','-B',str(D/'project.py'),slot,*opts])
            self.assertEqual(raw,(D/(name+'.json')).read_bytes())
            r=json.loads(raw);actual[name]=r
            self.assertEqual(r['actions'],[]);self.assertFalse(r['may_retry']);self.assertIsNone(r['venue_outcome'])
            self.assertIsNone(r['available_cash']);self.assertFalse(r['draft_sent'])
            # Owner response carries neither the other ticket/material nor the pooled state.
            for token in ('pool-P','account-P','owner-P','caller-red','caller-blue','p-red','p-blue',
                          'q-green','pool-Q','ceiling_minor','opening_charged','8000','10000','11500'):
                self.assertNotIn(token,raw.decode())
        self.assertEqual(actual['red']['observed_final_reply'],'committed_to_paper_book')
        self.assertEqual(actual['red']['local_amount_charged_at_cut'],{'minor_units':6000,'currency':'USD'})
        self.assertEqual(actual['blue']['observed_final_reply'],'denied_by_capacity')
        self.assertEqual(actual['blue']['local_amount_charged_at_cut']['minor_units'],0)
        self.assertIsNone(actual['blue-ledger-only']['observed_final_reply'])
        self.assertIsNone(actual['blue-ledger-only']['earlier_check'])
        self.assertNotIn('refus',actual['blue-ledger-only']['draft'])
        self.assertEqual(actual['blue-ledger-only']['local_amount_charged_at_cut']['minor_units'],0)

    def test_missing_or_substituted_return_preserves_only_verifiable_own_charge(self):
        b=(p.READER/'pool-P-physical.json').read_bytes();manifest=(p.NATIVE/'pins.json').read_bytes()
        def read_wrong(path):
            self.assertEqual(path,'returns/p-blue.json')
            return (p.NATIVE/'returns/p-red.json').read_bytes()
        for f in (read_wrong, lambda _:b''):
            got=p.selected_evidence_read(b,slot='demo-blue',manifest=manifest,return_loader=f)
            self.assertIsNone(got['observed_final_reply']);self.assertEqual(got['local_amount_charged_at_cut']['minor_units'],0)
        def no(_):raise AssertionError("no sibling or any return read in ledger-only mode")
        self.assertIsNone(p.selected_evidence_read(b,slot='demo-blue',ledger_only=True,manifest=manifest,return_loader=no)['observed_final_reply'])
        for book,m in ((b'{}',manifest),(b,b'{}')):
            self.assertEqual(p.selected_evidence_read(book,slot='demo-red',manifest=m,return_loader=no),p.I.unavailable())
        with patch('pathlib.Path.read_bytes',side_effect=AssertionError('must stop before source IO')):
            self.assertEqual(p.read('demo-blue',expected_caller='caller-red'),p.I.unavailable())

    def test_no_io_capability_and_only_own_call_return_requested(self):
        def no(*a,**k):raise AssertionError("no mutable or network interfaces")
        with patch('socket.socket.connect',side_effect=no),patch('subprocess.Popen',side_effect=no),patch('sqlite3.connect',side_effect=no):
            self.assertEqual(p.read('demo-red')['observed_final_reply'],'committed_to_paper_book')
        for m in ('orderguard_guard.broker','orderguard_mcp.core','orderguard_trade.gateway'):self.assertNotIn(m,sys.modules)
if __name__=='__main__':unittest.main()
