"""Contract-only controls. No transport or ledger implementation, no generated economic results."""
import unittest
from matrix import assess,one

def cut(z=0,owner='1',pool='2',mandate='3',n=0):
    return {'owner_binding':owner*64,'pool_binding':pool*64,'mandate_binding':mandate*64,
            'orders':n,'parent_cents':2000+z,'child_cents':z}
def witness():
    return {'source_capture_sha256':'0'*64,'fresh_scoped_reads':True,'before':cut(),'after':cut()}
class Coverage(unittest.TestCase):
    def test_absence_and_single_scoped_failure(self):
        self.assertEqual(assess(None)['by_status']['not_measured'],4)
        r=witness();r.update(parent_gate_passed=True,fault_boundary='after_order_insert_before_sqlite_commit',
              observed_exception='injected_insertion_audit_failure',parent_effect_inside_observed_transaction=True)
        self.assertEqual(one('rollback',r)['status'],'pass')
        r['after']['parent_cents']+=1;self.assertEqual(one('rollback',r)['status'],'fail')
        r['fault_boundary']='after_commit';self.assertEqual(one('rollback',r)['status'],'not_measured')
    def test_serial_duplicate_cannot_receive_credit(self):
        r=witness();r.update(native_connection_bindings=['1'*64,'2'*64],both_ready_before_release=True,
            same_original_and_material=True,demand_cents=10,after=cut(10,n=1),
            native_returns=[{'kind':'inserted','order_binding':'2'*64},{'kind':'replay','order_binding':'2'*64}])
        self.assertEqual(one('concurrent_duplicate',r)['status'],'pass')
        r['both_ready_before_release']=False;self.assertEqual(one('concurrent_duplicate',r)['status'],'not_measured')
    def test_epoch_and_independence(self):
        r=witness();r.update(supplied_epoch_binding='1'*64,enrolled_epoch_binding='2'*64,new_original=True,
              native_return='stale_parent_epoch');self.assertEqual(one('stale_epoch',r)['status'],'pass')
        r['native_return']='inserted';self.assertEqual(one('stale_epoch',r)['status'],'fail')
        p=cut(owner='9',pool='8',mandate='7')
        r=witness();r.update(other_before=p,other_after=dict(p),after=cut(10,n=1),new_original=True,authority_current=True,
                              demand_cents=10,native_return='inserted')
        self.assertEqual(one('separate_owner',r)['status'],'pass')
        r['other_after']['parent_cents']+=1;self.assertEqual(one('separate_owner',r)['status'],'fail')
if __name__=='__main__':unittest.main()
