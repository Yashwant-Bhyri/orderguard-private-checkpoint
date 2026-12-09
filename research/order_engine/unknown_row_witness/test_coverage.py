"""Scoped receiver read coverage at the actual public tool, without submit or persistence."""
import os
import unittest
from unittest.mock import patch
from witness import core,show,ORDER,EMPTY,CLOSED_ENV

class Coverage(unittest.TestCase):
    def setUp(self):
        env=patch.dict(os.environ,CLOSED_ENV,clear=True)
        env.start(); self.addCleanup(env.stop)

    def test_status_variants_preserve_uncertainty_not_fills(self):
        for status in (EMPTY,None,"","  ","unknown","unexpected",{"raw":"filled"}):
            with self.subTest(status=status):
                r=show(status); msft=r['projected'][1]
                self.assertEqual((msft['status'],msft['id']),('unresolved',ORDER))
                self.assertEqual(r['derived_positions'],{'AAPL':3.0})
                for q in ('assert_fill','assert_zero_position'):
                    x=r['actual_check_owner_message'][q]
                    self.assertEqual((x['verdict'],x['findings']),('unverified',[]))
                    self.assertEqual(x['unresolved_rows'],[{'order_id':ORDER,'ticker':'MSFT'}])
                x=r['actual_check_owner_message']['control_book']
                self.assertEqual(x['verdict'],'ok');self.assertIn('not verification',x['coverage_note'])

    def test_true_status_rows(self):
        r=show(' FILLED ')
        self.assertEqual(r['derived_positions'],{'AAPL':3,'MSFT':7})
        self.assertEqual(r['actual_check_owner_message']['assert_zero_position']['findings'][0]['kind'],'exit_with_residual')
        self.assertEqual(r['actual_check_owner_message']['assert_fill']['unresolved_rows'],[])
        self.assertEqual(show('held')['actual_check_owner_message']['assert_fill']['findings'][0]['kind'],'pending_as_done')

    def test_same_asset_and_aggregate_not_spared_by_an_unrelated_fill(self):
        rows=[dict(orderId='F1',symbol='AAPL',side='buy',quantity=3,status='filled'),
              dict(orderId='U1',symbol='AAPL',side='sell',quantity=2),
              dict(orderId='F2',symbol='MSFT',side='buy',quantity=4,status='filled')]
        class Source:
            def snapshot(self):return dict(orders=rows)
        with patch.object(core,'_receiver_factory',return_value=Source()), patch.object(core,'_load_ledger',side_effect=AssertionError('must not record any promise')), patch.object(core,'_save_ledger',side_effect=AssertionError('no write')):
            book,_=core._trusted_book()
            self.assertNotIn('AAPL',book.positions)
            self.assertEqual(book.positions['MSFT'],4)
            for msg in ['We no longer hold AAPL.', 'The MSFT order filled. Our portfolio is flat.',
                        'The order filled. I will report the fill.', 'Order U1 has filled.',
                        'MSFT filled and aapl filled.','The account is flat.']:
                d=core.check_owner_message(msg,final=True)
                self.assertEqual((d['ok'],d['verdict'],d['promises_recorded']),(True,'unverified',[]))
                self.assertFalse(any('holds' in x['trusted'] for x in d['findings']))
            self.assertEqual(core.check_owner_message('We no longer hold MSFT.')['verdict'],'revise')

    def test_malformed_shape_not_a_silent_session_replacement(self):
        for payload in ({}, {'orders':[None]}, {'orders':[{'quantity':'unparseable'}]}):
            class Source:
                def snapshot(self):return payload
            with patch.object(core,'_receiver_factory',return_value=Source()):
                x=core.check_owner_message('The AAPL order filled.')
                self.assertFalse(x['ok']);self.assertNotIn('verdict',x)
                self.assertIn('cannot be checked',x['error']['message'])
if __name__=='__main__':unittest.main()
