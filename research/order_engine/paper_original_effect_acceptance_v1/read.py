"""Observation only, no issuer imports. Independent observer of one externally pinned synthetic L8 run."""
import base64
import hashlib
import json
import os
import re
import sqlite3
import subprocess
import sys
from decimal import Decimal as D
from pathlib import Path

from cryptography.hazmat.primitives import serialization as ser
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
SRC = HERE.parent / "paper_corrective_lifecycle_v1" / "original-v1"
PINS = "e8f73de7fcec8c0bbde9464c5201b29d6ffd3785d2b8db1f84470c8438b9ad96"
PRE = "b0a5a7360a65a0dc8310b95aeb7ee410e83ce070f601ceb42c73f04bcb4c284f"
SDBS = ["paper.sqlite","held-cut.sqlite","legacy.sqlite","after-fault.sqlite"]
ARTS = {*SDBS,"source-public.pem","scope.json","mandate-signer.pem","parent.json",
        "read-original.json","read-approved.json","read-held.json","observed.json"}
sha = lambda b: hashlib.sha256(b).hexdigest()
digest = lambda p: sha(p.read_bytes())
jr = lambda n: json.loads((SRC/n).read_bytes())
canon = lambda obj: json.dumps(obj,sort_keys=True,separators=(",",":"),ensure_ascii=False,allow_nan=False).encode()
def need(x, msg):
    if not x: raise ValueError(msg)
def enrolled():
    need(digest(SRC/"pins.json")==PINS and digest(HERE/"EXPECTATIONS.md")==PRE,"outside pins changed")
    pins=jr("pins.json")
    for name in ARTS:
        need(digest(SRC/name)==pins[name],f"artifact pin mismatch: {name}")
    for name in SDBS:
        need(not any(Path(str(SRC/name)+end).exists() for end in ("-wal","-journal","-shm")),"not sealed")
    return pins
def cut(name):
    db=sqlite3.connect((SRC/name).as_uri()+"?mode=ro&immutable=1",uri=True)
    db.row_factory=sqlite3.Row
    try:
        db.execute("pragma query_only=on")
        db.execute("pragma trusted_schema=off")
        db.execute("begin")
        rows=[dict(r) for r in db.execute("select * from orders order by seq")]
        evs=[dict(r) for r in db.execute("select * from events order by seq")]
        meta=dict(db.execute("select k,v from meta where k in ('paper_execution_source_v1','paper_policy','mandate_id','schema')"))
        tr=dict(db.execute("select name,sql from sqlite_master where type='trigger'"))
    finally: db.close()
    h="0"*64
    for i,e in enumerate(evs,1):
        need(e['seq']==i and e['prev_hash']==h,"chain continuity")
        h=sha('|'.join([h,str(i),e['type'],e['order_id'] or '',e['payload']]).encode())
        need(e['hash']==h,"native stored hash mismatch")
    return rows,evs,meta,tr,{"seq":len(evs),"hash":h}
def invoke(name,q,pub="source-public.pem"):
    env={**os.environ,"NODE_PATH":str(ROOT.parent/"orderguard"/"node_modules"),"TSX_DISABLE_CACHE":"1"}
    p=subprocess.run(["node","--no-warnings",str(HERE/"native.cjs")],input=json.dumps({"file":name,"publicKey":pub,"query":q}),text=True,
                     capture_output=True,env=env,check=True)
    return json.loads(p.stdout)
def check_receipt(o,q,rows,events,scope,pub,kind,n):
    need(o['status']=='verified_local_original' and o['correction'] is None and o['venueAck'] is None and o['actionAuthority'] is False,"unexpected authority")
    receipt=o['receipt']; b=receipt['body']; order=b['order']
    rr=[r for r in rows if (r['order_id'],r['client_order_id'],r['action_hash'])==(q['orderId'],q['clientOrderId'],q['actionHash'])]
    ee=[e for e in events if e['order_id']==q['orderId'] and 'paperExecutionOriginalV1' in json.loads(e['payload'])]
    need(len(rr)==len(ee)==1,"ambiguous original")
    r,e=rr[0],ee[0]
    need(r['status']=='filled' and e['type']==kind and e['hash']==receipt['eventHash'],"receipt kind or hash mismatch")
    raw=json.loads(e['payload'])['paperExecutionOriginalV1']
    need(raw=={'body':b,'signature':receipt['signature']},'native output different from signed archived bytes')
    pub.verify(base64.urlsafe_b64decode(receipt['signature']+"=="),canon(b))
    need(b['scope']==q['scope']==scope and b['knownBy']==dict(eventType=kind,seq=e['seq'],previousHash=e['prev_hash']),'enrollment/event binding')
    need(b['type']=='orderguard.local-paper.original-execution.v1' and b['source']=='L8_local_full_at_trusted_price' and b['revision']==1,'not an original')
    need(re.fullmatch(r'[0-9a-f]{32}',b['executionOccurrenceId']) and b['executionOccurrenceId']!=q['orderId'],'missing occurrence')
    need(order==dict(id=r['order_id'],clientId=r['client_order_id'],actionHash=r['action_hash'],symbol=r['symbol'],side=r['side']),'order mismatch')
    ex=b['executed']
    need(ex['units']==n==r['quantity'] and ex['unit']=='instrument_units' and
         D(ex['priceUsdPerUnit'])==D(str(r['fill_price']))==D('10') and
         n*D(ex['priceUsdPerUnit'])*100==ex['notionalUsdCents']==r['notional_cents'],'actual product fixture cents mismatch')
    material={'order':order['id'],'instrument':order['symbol'],'side':order['side'],'occurrence_id':b['executionOccurrenceId'],
              'revision':b['revision'],'event_type':kind,'event_seq':e['seq'],'event_sha256':e['hash'],
              'units':n,'usd_per_unit':ex['priceUsdPerUnit'],'usd_cents':ex['notionalUsdCents']}
    return material
def everything():
    pins=enrolled()
    keys=[ser.load_pem_public_key((SRC/n).read_bytes()) for n in ('source-public.pem','mandate-signer.pem')]
    need(all(isinstance(k,Ed25519PublicKey) for k in keys),'not Ed25519')
    spki=lambda k:k.public_bytes(ser.Encoding.DER,ser.PublicFormat.SubjectPublicKeyInfo)
    scope=jr("scope.json");need(sha(spki(keys[0]))==scope["sourceKeySha256"] and spki(keys[0])!=spki(keys[1]),'keys not independently distinct')
    par=jr('parent.json');payload=base64.b64decode(par['payload']);keys[1].verify(base64.b64decode(par['signature']),payload)
    need(sha(payload)[:16]==scope['parentId']==scope['mandateId'],'signed parent scope')
    obs=jr('observed.json')
    orig=jr('read-original.json');app=jr('read-approved.json');held=jr('read-held.json')
    rows,ev,meta,_,head=cut('paper.sqlite')
    need(json.loads(meta['paper_execution_source_v1'])==scope and json.loads(meta['paper_policy'])['ledgerId']==scope['ledgerId'],'physical enrollment')
    need(orig['exactHead']==app['exactHead']==head,'incorrect final head')
    o1=invoke('paper.sqlite',orig);o2=invoke('paper.sqlite',orig)
    need(o1==o2,'fresh process original unstable')
    original=check_receipt(o1,orig,rows,ev,scope,keys[0],'filled',40)
    approved=check_receipt(invoke('paper.sqlite',app),app,rows,ev,scope,keys[0],'approved',60)
    need(original['occurrence_id']!=approved['occurrence_id'],'not distinct occurrences')
    rh,eh,mh,_,hh=cut('held-cut.sqlite')
    need(held['exactHead']==hh and held['scope']==scope and all(held[k]==app[k] for k in ('orderId','clientOrderId','actionHash')) and
         eh==ev[:len(eh)] and len(eh)<len(ev) and json.loads(mh['paper_execution_source_v1'])==scope,'cuts not anchored to same enrollment and prefix')
    hr=[r for r in rh if r['order_id']==app['orderId']]
    he=[e for e in eh if e['order_id']==app['orderId']]
    need(len(hr)==len(he)==1 and hr[0]['status']=='held' and hr[0]['fill_price'] is None and he[0]['type']=='held' and 'paperExecutionOriginalV1' not in json.loads(he[0]['payload']),'hold promoted')
    need(invoke('held-cut.sqlite',held)=={'status':'no_original_observed','receipt':None},'held should not be an original')
    rl,el,ml,_,hl=cut('legacy.sqlite')
    need([r['status'] for r in rl]==['filled'] and rpair(rl[0])==rpair(next(r for r in rows if r['order_id']==orig['orderId'])) and
         ml['schema']=='1' and 'paper_execution_source_v1' not in ml and [e['type'] for e in el]==['filled'] and
         not any('paperExecutionOriginalV1' in json.loads(e['payload']) for e in el),'legacy enrollment or effect changed')
    # Genuine final-file ancestor, not a manufactured hash mismatch.
    stale={**orig,'exactHead':hh}
    negs={'wrong_public_key':invoke('paper.sqlite',orig,'mandate-signer.pem'),
          'wrong_tenant':invoke('paper.sqlite',{**orig,'scope':{**scope,'tenantId':'unrelated-tenant'}}),
          'wrong_ledger_incarnation':invoke('paper.sqlite',{**orig,'scope':{**scope,'ledgerId':('0'*32 if scope['ledgerId']!='0'*32 else '1'*32)}}),
          'ancestor_head_in_final_file':invoke('paper.sqlite',stale),
          'opt_out_legacy':invoke('legacy.sqlite',{**orig,'exactHead':hl})}
    need(all(v=={'status':'unavailable','receipt':None} for v in negs.values()),'a refusal was promoted')
    rf,ef,mf,tf,hf=cut('after-fault.sqlite')
    need(not rf and not ef and 'fixture_fault' in tf and json.loads(mf['paper_execution_source_v1'])==scope,'failure-time cut missing or dirty')
    sig='observed_sourced_event_before_order_write'
    need('BEFORE INSERT ON orders' in tf['fixture_fault'] and '$.paperExecutionOriginalV1.signature' in tf['fixture_fault'] and sig in tf['fixture_fault'] and sig==obs['rollback_error'] and
         obs['rollback_seen_from_new_connection']=={'events':0,'orders':0},'missing fault timing evidence')
    need(obs['approved']['result']['reason']=='owner_passkey_approved' and obs['approved']['result']['orderId']==app['orderId'],'approval source not recorded')
    need(enrolled()==pins,'source changed while reading')
    return {'schema':'og.local-paper.original-independent-observation/1','inputs_manifest_sha256':PINS,'expectations_sha256':PRE,
            'enrollment':scope,'exact_final_head':head,'physical_pins':{k:pins[k] for k in SDBS},
            'direct_original':original,'after_approval_original':approved,
            'preapproval':{'native_held_seq':he[0]['seq'],'cut':hh,'read':'no_original_observed','fill_price':None},
            'legacy':{'order_status':'filled','distinct_enrollment':json.loads(ml['paper_policy'])['ledgerId']!=scope['ledgerId'],
                      'physical_signed_occurrences':0,'original_read':'unavailable'},
            'fresh_positive_reader_processes':2,'external_requests_refused':{k:v['status'] for k,v in negs.items()},
            'insertion_rollback':{'error_from_sole_driver':sig,'independent_closed_cut':hf,'physical_orders':len(rf),
                'physical_originals':len(ef),'saw_live_exception_directly':False},
            'signing_failure_rollback':'not_measured','correction':'not_measured','venue_execution_or_settlement':'not_measured',
            'filesystem_scope':'pinned closed local files only, no WAL/SHM/journal'}
def rpair(r):
    return tuple(r[k] for k in ['order_id','client_order_id','action_hash','quantity','fill_price','notional_cents'])
if __name__=='__main__':
    print(json.dumps(everything(),sort_keys=True,indent=2))
