"""Python adapter unit fixtures, not full signed-admission execution."""
import unittest
from dataclasses import replace
from threading import RLock
from types import SimpleNamespace
from orderguard_autonomy.admission import Admission, Decision
from typed_review import review_projection

class TestReviewProjection(unittest.TestCase):
    def setUp(self):
        self.receipt=Admission(Decision.HOLD,(),(),None,'hold-1')
        self.request=object()
        self.controller=SimpleNamespace(ledger=SimpleNamespace(lock=RLock()),held={'hold-1':self.request})
    def test_live_typed_wait_no_reserved_cents(self):
        self.assertEqual(review_projection(self.controller,self.receipt,self.request),dict(
          source='python_admission',kind='awaiting_review',reservedCents=0,releaseReason=None,grantsAuthority=False))
    def test_stale_wait_not_proof_of_release(self):
        self.controller.held.clear()
        self.assertIsNone(review_projection(self.controller,self.receipt,self.request)['reservedCents'])
    def test_bare_hold_not_zero(self):
        self.assertEqual(review_projection(self.controller,{'status':'hold'},self.request)['kind'],'unavailable')
    def test_conflicting_receipt_not_zero(self):
        self.assertIsNone(review_projection(self.controller,replace(self.receipt,reservation_id='r'),self.request)['reservedCents'])
    def test_colliding_hold_id_from_other_controller_is_not_proof(self):
        self.assertIsNone(review_projection(self.controller,self.receipt,object())['reservedCents'])
