"""Consumer-side unit checks on one actual existing source; no fixture generation."""
from copy import deepcopy
from dataclasses import replace
import json
from binding import HERE,Pins,checked_file,decode,verify,sha,canon
from check import PRODUCER,check
def main():
    inp=PRODUCER/'inputs';r=PRODUCER/'readbacks'
    held,unknown=(decode(checked_file(r/(n+'.json'),65536)) for n in ('held','unknown'))
    pins=Pins(**decode(checked_file(HERE/'reference-pins.json',16384)))
    args=dict(caller_db=inp/'caller.sqlite',enrollment_file=inp/'caller-enrollment.json',native_db=inp/'receiver.sqlite',scope_file=inp/'read-scope.json',pins=pins)
    first=verify(held,**args);assert first['status']=='same_original_local_hold_at_pinned_cut',first
    j=first['joined']
    assert j['local_reservation_at_cut']=={'value':40000,'currency':'USD','unit':'cent'}
    assert j['requested_action']=={'symbol':'SYN','quantity':40,'limit_price':10.0,'side':'buy'}
    assert j['caller_cut']=={'domain':'one-slot-caller-claim','ordinal':1} and j['native_source_cut']['head']==pins.native_head
    assert j['intent_instance']==held['caller']['anchor']['enrollment']['intent_instance']
    tests=[]
    def refusal(name,res,reason):
        assert res['status']=='unknown' and res['reason']==reason and res['joined'] is None,(name,res)
        assert all(res[k] is None for k in ('owner_delivery','original_ack','venue_outcome','remaining_working_units')) and not res['may_release'] and not res['may_resend']
        tests.append([name,reason])
    refusal('real prior read from the same caller; receiver not yet available',check(unknown,pins,inp),'no_observed_receiver_at_pinned_cut')
    refusal('same key and terms but no native bytes to reopen',verify(held,**(args|{'native_db':HERE/'not-a-database'})),'pinned_receiver_reader_unavailable')
    refusal('separately enrolled different receiver generation',check(held,replace(pins,receiver_epoch='local:other-generation'),inp),'same_receiver_incarnation_not_enrolled')
    refusal('same closed file, operator expected a different head',check(held,replace(pins,native_head={'seq':1,'hash':'a'*64}),inp),'source_cut_not_bound')
    changed=deepcopy(held);changed['material_observation']['quantity']=39
    refusal('same dollar field/unchanged key but different displayed number of units',check(changed,pins,inp),'operator_material_projection_not_from_same_original_and_cut')
    changed=deepcopy(held);changed['receiver']['original_economic_event']['notional_cents']=400
    refusal('same scope and key but altered native notional',check(changed,pins,inp),'presented_receiver_does_not_equal_reopened_original')
    changed=deepcopy(held);changed['closure']['reservation_unit']='USD'
    refusal('custodian unit changed from cents to dollars, even if repinned',check(changed,replace(pins,closure_sha256=sha(canon(changed['closure']))),inp),'source_amount_unit_not_established')
    changed=deepcopy(held);changed['caller']['anchor']['enrollment']['intent_instance']='other'
    refusal('wire names other original caller intent',check(changed,pins,inp),'caller_original_not_observed_or_changed')
    return {'actual_positive':first,'contrary_reads':tests,'new_orders_or_database_writes':0}
if __name__=='__main__':print(json.dumps(main(),indent=2))
