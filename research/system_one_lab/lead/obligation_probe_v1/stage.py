"""Custodian-side public ingress. Exports one closed prompt capsule, no keys/gold/parent checkout."""
import argparse,sys,json,hashlib,os
from pathlib import Path
from protocol import h,canon
D=Path(__file__).resolve().parent;LAB=D.parents[1];sys.path.insert(0,str(LAB/'long_obligation_admission'))
from admission import admit,ORIGINAL_MANIFEST_PIN
sys.path.insert(0,str(LAB/'lead/authority_math_adapter'))
from evidence_display import availability
PUB=LAB/'long_obligation_dev/public_inputs';SALT=b'OG-paper-initiative/2026-12-09/probe-r1/frozen'
def order(x):return h(SALT+b':'+x.encode())
def checked_cases(public=PUB):
 raw=(public/'manifest.json').read_bytes()
 if h(raw)!=ORIGINAL_MANIFEST_PIN:raise ValueError('unadmitted_manifest')
 return sorted((r['case_id'] for r in json.loads(raw)),key=order)
def make(public,key):
 control=admit(public,key,ORIGINAL_MANIFEST_PIN)
 if control['status']!='admitted_selected_set':return None,{'case_id':key,'status':'admission_refused','reason':control['reason'],'verified_fulfillment':'not_determined','dispatch':False}
 pth=public/key/'packet.json';buf=pth.read_bytes()
 if h(buf)!=control['packet_sha256']:raise ValueError('post_admission_mutation')
 original=json.loads(buf);meta=control['scope'];receipt=h(canon(control)+b'\n')
 display=availability(subject=key,scope=meta['book'],known=meta['known_by'],effective=meta['decision_at'],selected_set_admitted=True,independent_receipt=receipt)
 if display['checked']['status']!='observed' or display['semantic_readiness']['discharge']!='not_determined':raise ValueError('coverage_adapter_refused')
 records=sorted(original['records'],key=lambda r:order(r['id']))
 packet={k:original[k] for k in ('book','question','known_by','decision_at')};packet['records']=[{k:r[k] for k in ('id','book','issuer','source','effective_at','recorded_at','text')} for r in records]
 for r in packet['records']:
    if r['recorded_at']>packet['known_by'] or r['book']!=packet['book']:raise ValueError('coverage_error')
 packet['selected_evidence_limit']='Available selected records only; known does not necessarily mean currently effective. No finding or authority is confirmed.'
 b=canon(packet)+b'\n'
 return b,{'case_id':key,'status':'admitted_input_only','original_packet_sha256':control['packet_sha256'],'admission_receipt_sha256':receipt,'capsule_sha256':h(b),'length_bytes':len(b),'selected':len(records),'dispatch':False}
def stage(dest,public=PUB):
 dest.mkdir(mode=0o700,parents=True,exist_ok=False);rows=[]
 for ix,key in enumerate(checked_cases(public)):
    b,rec=make(public,key);slot='slot-%02d'%ix;rec['slot']=slot;rows.append(rec)
    if b is not None:
        x=dest/slot;x.mkdir(mode=0o700);(x/'input.json').write_bytes(b)
 (dest/'custodian.json').write_bytes(canon(rows)+b'\n')
 return rows
if __name__=='__main__':
 a=argparse.ArgumentParser();a.add_argument('destination',type=Path);args=a.parse_args();rows=stage(args.destination);print(json.dumps(rows,sort_keys=True))
