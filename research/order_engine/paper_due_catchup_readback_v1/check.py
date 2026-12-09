"""Read-only independent verifier; no import of catch-up producer, no simulation or clock advancement."""
from contextlib import contextmanager
from datetime import datetime,timezone
from pathlib import Path
import hashlib,json,sqlite3
D=Path(__file__).resolve().parent
SHA=lambda b:hashlib.sha256(b).hexdigest()
def pin(p,digest):
    assert isinstance(digest,str) and len(digest)==64 and p.is_file() and not p.is_symlink()
    b=p.read_bytes()
    assert SHA(b)==digest,p.name
    return b
@contextmanager
def image(p,digest):
    pin(p,digest)
    assert not any(Path(str(p)+x).exists() for x in ('-wal','-shm','-journal')),p.name
    db=sqlite3.connect(p.resolve().as_uri()+'?mode=ro&immutable=1',uri=True)
    try:
        db.row_factory=sqlite3.Row;db.execute('pragma trusted_schema=OFF');db.execute('pragma query_only=ON')
        assert db.execute('pragma quick_check').fetchone()[0]=='ok'
        yield db
    finally:
        db.close();pin(p,digest)
def dt(s):
    x=datetime.fromisoformat(s.replace('Z','+00:00'))
    assert x.tzinfo is not None and x.utcoffset()==timezone.utc.utcoffset(x)
    return x

BASE='47cdad01ba39127aa5dd5dcd2202f558dcb4645185a16a1a26ef95172bb00812'
SCOPE='fictional-attention-owner:paper-book:2030-v1'
RULE='check-open-B1-on-due-day-at-09UTC/v1'
DAY='2030-02-03'
ELIGIBLE=DAY+'T09:00:00Z'
def extract(db):
    assert db.execute('pragma foreign_key_check').fetchall()==[]
    one=db.execute('select pk,scope,incarnation,item_id,source_sha,rule,effective_due_day,occurs_utc,last_seen_utc from enrollment').fetchall()
    assert len(one)==1;en=dict(one[0])
    assert (en['pk'],en['scope'],en['item_id'],en['source_sha'],en['rule'],en['effective_due_day'],en['occurs_utc'])==(1,SCOPE,'B1',BASE,RULE,DAY,ELIGIBLE)
    ident=SHA(json.dumps(['attention-occurrence/v1',SCOPE,en['incarnation'],BASE,'B1',RULE,ELIGIBLE],ensure_ascii=True,separators=(',',':')).encode())
    hist=[dict(r) for r in db.execute('select seq,kind,occurrence_id,observed_at_utc,recorded_at_utc from history order by seq')]
    rows=[dict(r) for r in db.execute('select occurrence_id,scope,incarnation,item_id,effective_due_day,occurs_utc,identified_seq,ack_seq from attention')]
    assert hist and hist[0]['kind']=='enrolled' and hist[0]['occurrence_id'] is None and len(rows)<=1
    assert [r['seq'] for r in hist]==list(range(1,len(hist)+1))
    assert [r['kind'] for r in hist]==['enrolled','identified','acknowledged'][:len(hist)]
    assert all(dt(r['observed_at_utc'])<=dt(r['recorded_at_utc'])<=dt(en['last_seen_utc']) for r in hist)
    assert all(r['occurrence_id']==ident for r in hist[1:])
    assert bool(rows)==(len(hist)>1)
    if rows:
        r=rows[0]
        assert (r['occurrence_id'],r['scope'],r['incarnation'],r['item_id'],r['effective_due_day'],r['occurs_utc'])==(ident,SCOPE,en['incarnation'],'B1',DAY,ELIGIBLE)
        assert r['identified_seq']==hist[1]['seq'] and dt(hist[1]['observed_at_utc'])>dt(ELIGIBLE)
        assert r['ack_seq']==(hist[2]['seq'] if len(hist)==3 else None)
    return en,hist,rows,ident

def asof(en,hist,*,for_time,known_by,cut_seq,scope,inc,item):
    # READER, not a scheduler. Reconstruct only from held event rows rather than today's ack pointer.
    if (scope,inc,item)!=(en['scope'],en['incarnation'],en['item_id']):
        return 'not_enrolled'  # no scope or occurrence revealed
    visible=[r for r in hist if r['seq']<=cut_seq and dt(r['observed_at_utc'])<=dt(known_by) and dt(r['recorded_at_utc'])<=dt(known_by)]
    if not visible:return 'enrollment_not_yet_observed'
    if dt(for_time)<dt(en['occurs_utc']):return 'not_yet_eligible'
    if not any(r['kind']=='identified' for r in visible):return 'eligible_but_no_identification_in_this_cut'
    if not any(r['kind']=='acknowledged' for r in visible):return 'identified_pending_local_ack'
    return 'acknowledged_locally'

SRC=D.parent/'paper_due_durable_catchup_v1'/'observed'
CAP='9e617b672c15cc69a96a221fbc801ac636699ce54c11643aa93783ecfcb104cc'
INSTALL='ad32775911acf0c1a6cd57c85b2b384d6923076cb801b339188ffe87fd10be1a'
def run():
    assert __debug__
    raw=json.loads(pin(SRC/'capture.json',CAP))
    inst=json.loads(pin(SRC/'installation.json',INSTALL))
    assert raw['schema']=='og.paper-attention-catchup-capture/1' and inst=={'scope':SCOPE,'incarnation':raw['incarnation']}
    assert raw['source_sha256']==BASE
    source=pin(SRC/'accountability.json',BASE)
    assert source==pin(D.parent/'paper_due_after_receiver_gap_v1'/'before.accountability.json',BASE)
    orig=json.loads(source)['items']
    assert [o['id'] for o in orig]==['B1','B2'] and all(o['status']=='open' and o['due']==DAY for o in orig)
    order=['before_shutdown','while_down','caught_unacked','after_ack','final_restart']
    images=[];rows=[]
    for i,label in enumerate(order):
        p=SRC/(label+'.sqlite');pinned=raw['cuts'][label]
        with image(p,pinned['file_sha256']) as db:en,hist,attention,oid=extract(db)
        assert en['incarnation']==inst['incarnation']
        assert len(attention)==[0,0,1,1,1][i] and len(hist)==[1,1,2,3,3][i]
        assert [{'kind':r['kind'],'seq':r['seq'],'occurrence_id':r['occurrence_id'],'recorded_at':r['recorded_at_utc'],'observed_at':r['observed_at_utc']} for r in hist]==pinned['history']
        if images:assert images[-1][1]==hist[:len(images[-1][1])]
        images.append((en,hist,attention))
        rows.append({'checkpoint':label,'identified_count':len(attention),'ack_count':int(bool(attention and attention[0]['ack_seq'] is not None)),'last_serial':hist[-1]['seq']})
    assert raw['cuts'][order[0]]['file_sha256']==raw['cuts'][order[1]]['file_sha256']
    en,hist,attention=images[-1];runs=raw['runs']
    assert runs['first_restart']['pending_ids']==runs['restart_before_ack']['pending_ids']==[oid]
    assert [runs[n]['new_occurrences'] for n in ('first_restart','restart_before_ack','restart_after_ack')]==[1,0,0]
    assert runs['restart_after_ack']['pending_ids']==[] and runs['restart_after_ack']['ack_seq']==hist[2]['seq']
    assert runs['first_local_ack']['new_ack'] is True and runs['repeat_same_ack']['new_ack'] is False
    assert all(runs[n]['ok'] is False for n in ('wrong_scope_ack','wrong_generation_ack','wrong_occurrence_ack'))
    first=hist[1]['recorded_at_utc'];ack=hist[2]['recorded_at_utc']
    assert dt(ELIGIBLE)<dt(first)<=dt(ack); assert (dt(first)-dt(ELIGIBLE)).total_seconds()==25*3600
    def read(t,seq,scope=SCOPE,item='B1',at=ELIGIBLE):
        return asof(en,hist,for_time=at,known_by=t,cut_seq=seq,scope=scope,inc=inst['incarnation'],item=item)
    known={'due_but_before_restart':read(ELIGIBLE,3),'first_restart':read(first,2),'retrospective_at_identification_cut':read(ack,2),
           'after_local_ack':read(ack,3),'wrong_scope':read(ack,3,scope='different'),'unenrolled_sibling':read(ack,3,item='B2')}
    assert list(known.values())==['eligible_but_no_identification_in_this_cut','identified_pending_local_ack','identified_pending_local_ack',
                                  'acknowledged_locally','not_enrolled','not_enrolled']
    # The controller (not this reader) recorded the process lifecycle. Readable records alone do not prove process liveness.
    exited=raw['terminated_and_reaped_worker']
    assert exited['method']=='SIGKILL' and exited['wait_returncode']==-9 and exited['pid']==runs['live_before_due']['pid']
    return {'schema':'og.catchup-durable-readback/1','source_capture_sha256':CAP,'occurrence_id':oid,'duty':'B1',
            'source_due_day':DAY,'reminder_eligible_utc':ELIGIBLE,'first_identified_utc':first,'locally_acknowledged_utc':ack,
            'simulation_delay_hours':25,'independent_physical_checkpoints':rows,'as_known_at_eligibility_and_serial_frontier':known,
            'B1_and_B2_source_status':['open','open'],'owner_delivery':None,'economic_discharge':None,
            'process_witness':'SIGKILL/reap reported by pinned controller; process absence not derivable from SQLite',
            'clock_scope':'scenario UTC plus SQLite sequence; not elapsed outage or trusted off-host time'}
if __name__=='__main__':print(json.dumps(run(),indent=2))
