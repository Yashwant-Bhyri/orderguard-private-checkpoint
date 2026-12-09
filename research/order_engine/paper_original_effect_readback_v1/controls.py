"""Contrary reads on existing sealed images. Does not create a ledger, key or signature."""
from verify_source import *
from copy import deepcopy
def main():
    pins=decode(blob(P/'pins.json',16384,ROOT_PIN));q=decode(blob(P/'read-original.json',8192,pins['read-original.json']))
    def query(*,db='paper.sqlite',dbpin='present',public='source-public.pem',ep=None):
        return check(P/db,pins[db] if dbpin=='present' else dbpin,P/public,pins.get(public),ep or q)
    cases=[]
    def reject(label,value,code):
        assert value['status']=='unknown' and value['reason']==code and value['occurrence'] is None and value['scope'] is None,(label,value)
        assert value['execution_correction'] is value['settlement'] is value['reserved_capacity_change'] is value['venue_ack'] is None and value['may_act'] is False
        cases.append({'case':label,'result':code})
    reject('no independently pinned snapshot',query(dbpin=None),'independent_source_pin_required')
    reject('wrong physical snapshot bytes',query(dbpin='0'*64),'source_pin_mismatch')
    reject('another real public key (mandate issuer, not local execution publisher)',query(public='mandate-signer.pem'),'wrong_enrolled_publisher')
    other=deepcopy(q);other['scope']['bookId']='other-book';reject('same physical bytes, another book',query(ep=other),'scope_not_bound')
    other=deepcopy(q);other['exactHead']['seq']=1;other['exactHead']['hash']=case('original')['occurrence']['source_event_hash']
    reject('genuine earlier issuance head is not the exact final read cut',query(ep=other),'exact_head_not_observed')
    reject('old schema with its own verified bytes: never backfill an occurrence',query(db='legacy.sqlite'),'legacy_or_unenrolled_schema_no_original_receipt')
    reject('real still-held view',case('held'),'no_completed_local_effect_at_pinned_cut')
    A,B=case('original'),case('approved')
    assert A['occurrence']['id']!=B['occurrence']['id'] and A['original']['clientId']!=B['original']['clientId']
    assert (A['occurrence']['source_event_seq'],B['source_cut']['order_creation_seq'],B['occurrence']['source_event_seq'])==(1,2,3)
    return {'status':'verified_local_reader_controls','contrary_observations':cases,'native_source_unchanged':True,'write_route_exercised':False}
if __name__=='__main__':print(json.dumps(main(),indent=2))
