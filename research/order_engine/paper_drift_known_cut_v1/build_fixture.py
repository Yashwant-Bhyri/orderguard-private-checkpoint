"""Opt-in local fixture enrollment only. Copies public bytes; never signs and never overwrites a directory."""
import datetime as dt,hashlib,json,pathlib,sys
P=pathlib.Path;HERE=P(__file__).resolve().parent;ROOT=HERE.parents[2]
PAPER=ROOT/'research/system_one_lab/c11_purpose_drift_view/paper.json'
PRIOR=HERE.parent/'paper_drift_after_revision_observation_v1/witness.json'
canon=lambda x:json.dumps(x,ensure_ascii=False,separators=(',',':'),sort_keys=True,allow_nan=False).encode()
sha=lambda x:hashlib.sha256(x).hexdigest()
def build(out):
    out.mkdir();docs=out/'objects';cuts=out/'cuts';host=out/'operator'
    for d in (docs,cuts,host):d.mkdir()
    def place(d,data):
        b=canon(data) if not isinstance(data,bytes) else data
        key=sha(b);p=d/(key+'.json')
        if p.exists():assert p.read_bytes()==b
        else:p.write_bytes(b)
        return key
    assert sha(PAPER.read_bytes())=='acc8a8cf3b655227faf54e8df952ca2dd02326c13d099da43e80f9ef611a7718'
    previous=PRIOR.read_bytes();assert sha(previous)=='adfadfd706826e2e01581a7c63dfd9773a9d313c85f5dc652c07a88ebdf18477'
    earlier=json.loads(previous)['controlled_same_21_work_rows']
    # Preserve verbatim the one previously captured artifact as opposed to generating a new native answer.
    old=previous.decode();tag='"before_read_no_amendment": ';assert old.count(tag)==1
    sub=old.partition(tag)[2];obj,end=json.JSONDecoder().raw_decode(sub);fragment=sub[:end].encode()
    assert obj==earlier['before_read_no_amendment']
    s=json.loads(PAPER.read_bytes());scope=s['scope']
    tape={'scope':scope,'activity':s['activity'][:21],'work_catalogue':s['work_catalogue']}
    tape_pin=place(docs,tape);archived_pin=place(docs,fragment)
    def receipt(n,src,previous_receipt):
        # This is when this controlled, named local store observed the object, not a 2025 publication time.
        at=dt.datetime.now(dt.timezone.utc).isoformat(timespec='microseconds')
        record={'seq':n,'received_at_utc':at,'object_sha256':place(docs,src),'scope':scope,'previous_receipt':previous_receipt}
        return record
    r1=receipt(1,s['original_purpose'],None)
    r2=receipt(2,s['one_possible_change'],sha(canon(r1)))
    note=receipt(2,s['casual_note'],sha(canon(r1)))
    def cut(lst):
        return {'schema':'og.fixture-purpose-inbox/1','scope':scope,'tape':tape_pin,'count':len(lst),'receipts':lst,'tip':sha(canon(lst[-1]))}
    def put_cut(name,obj,role):return {'label':name,'sha256':place(cuts,obj),'role':role}
    absent=cut([r1,r2]);absent['receipts']=[r1]; # commitment still refers to seq 2; receipt bytes missing
    registry={'schema':'og.separately-enrolled-purpose-cuts/1','scope':scope,'book':'museum-A','tape':tape_pin,
      'cuts':{x['label']:x for x in (put_cut('old',cut([r1]),'recorded_basis'),put_cut('later',cut([r1,r2]),'retrospective_basis'),put_cut('missing-arrival',absent,'negative_control'),put_cut('transcript-claim',cut([r1,note]),'negative_control'))},
      'report':{'cut':'old','cut_sha256':place(cuts,cut([r1])),'tape':tape_pin,'fragment':archived_pin,'prior_artifact':sha(previous),'prior_selector':'controlled_same_21_work_rows.before_read_no_amendment','full_native_old_view_digest_in_prior_artifact':earlier['captured_original_past_read_sha256']}}
    x=canon(registry);(host/'registry.json').write_bytes(x)
    return sha(x)
if __name__=='__main__':print(build(P(sys.argv[1])))
