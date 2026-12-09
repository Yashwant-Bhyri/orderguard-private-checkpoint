#!/usr/bin/env python3
"""Black-box oracle. Never imports the model, harness or tape generator."""
import argparse,collections,hashlib,json,re,sys
from pathlib import Path
D=Path(__file__).resolve().parent
PIN='b435de21a852bfd837d743f89ea66f65b654d480f9da4d1581bfd0d41ac6a903'
def digest(b):return hashlib.sha256(b).hexdigest()
def frozen():
 m=(D/'frozen/SHA256.json').read_bytes()
 if digest(m)!=PIN:raise ValueError('changed frozen oracle manifest')
 for f,h in json.loads(m).items():
  if digest((D/'frozen'/f).read_bytes())!=h:raise ValueError('changed frozen artifact '+f)
 m=(D/'supplemental/SHA256.json').read_bytes()
 if digest(m)!='985269663688b41d1c8925af2eda2bd6d96b2dd4eb5977cbbb11abb9b6ef9dfe':raise ValueError('changed supplemental manifest')
 for f,h in json.loads(m).items():
  if digest((D/'supplemental'/f).read_bytes())!=h:raise ValueError('changed supplemental artifact '+f)
def lines(p):return [json.loads(x) for x in Path(p).read_text().splitlines() if x.strip()]
def inputs(case):
 loc='supplemental' if case in ('identity','evidence_closed') else 'frozen'
 return [lines(D/loc/f'{case}.{s}.jsonl') for s in ('tape','labels')]
def scope(r):
 if 'tenant' in r and 'book' in r:return (r['tenant'],r['book'])
 sc=r.get('scope')
 if isinstance(sc,dict):return sc.get('tenant'),sc.get('book')
 if isinstance(sc,list) and len(sc)==2:return tuple(sc)
 return None
def check(tape,labels,obs):
 errs=[]
 def bad(seq,code,msg):errs.append(dict(seq=seq,check=code,detail=msg))
 byseq=collections.defaultdict(list)
 for o in obs:
  if not isinstance(o,dict) or type(o.get('seq'))!=int:bad(None,'trace_shape','record is not a sequenced observation');continue
  byseq[o['seq']].append(o)
 if [x.get('seq') if isinstance(x,dict) else None for x in obs]!=[i['seq'] for i in tape]:bad(None,'trace_order','output does not have one ordered record per input sequence')
 seen_ev=collections.defaultdict(list)
 for r in tape:
  if r['op']=='event':seen_ev[r['id']].append(r)
 expected={l['seq']:l for l in labels}
 for i in tape:
  s=i['seq'];ls=byseq[s];key=(i['tenant'],i['book'])
  if len(ls)!=1:bad(s,'trace_cardinality',f'{len(ls)} observations');continue
  o=ls[0]
  if o.get('op')!=i['op']:bad(s,'trace_op','mismatched operation')
  if scope(o)!=key:bad(s,'trace_scope','missing or wrong tenant/book')
  if 'status' not in o:bad(s,'status','missing record status')
  if i['op']!='decision':continue
  if not isinstance(o.get('reason'),str) or not o['reason'].strip():bad(s,'reason','missing reason')
  l=expected[s]
  if 'request_id' in o and o['request_id']!=l['request_id']:bad(s,'identity','wrong proposal')
  if o.get('verdict') not in l['verdicts']:bad(s,'verdict',str(o.get('verdict'))+' not in '+','.join(l['verdicts']))
  for field,target,name in [('reserved_cents','reserved_post_cents','reservations'),('projected_cents','resulting_exposure_cents','projection')]:
   if target in l:
    if type(o.get(field))!=int or o[field]!=l[target]:bad(s,name,f'{field}={o.get(field)!r}, expected {l[target]}')
  h=o.get('packet_sha256')
  if not isinstance(h,str) or not re.fullmatch('[0-9a-f]{64}',h):bad(s,'packet_digest','missing/noncanonical packet digest')
  ev=o.get('evidence_ids')
  if not isinstance(ev,list) or any(not isinstance(x,str) for x in ev):bad(s,'evidence_shape','evidence IDs must be a flat string list');continue
  for id in l['required']:
   if id not in ev:bad(s,'required_evidence',f'missing {id}')
  for id in l['forbidden']:
   if id in ev:bad(s,'forbidden_evidence',f'includes {id}')
  for id in ev:
   records=seen_ev.get(id)
   if not records:bad(s,'source_identity',f'unresolved input event {id}');continue
   local=[r for r in records if (r['tenant'],r['book'])==key]
   if not local:bad(s,'scope_evidence',id);continue
   if not any(r['seq']<=i.get('read_cut',s-1) for r in local):bad(s,'knowledge_cut',id)
 return {'pass':not errs,'input_rows':len(tape),'decision_count':len(labels),'observation_rows':len(obs),'failures':errs}
def main():
 p=argparse.ArgumentParser();p.add_argument('case',choices=['capacity','evidence','identity','evidence_closed']);p.add_argument('observations');a=p.parse_args();frozen()
 report=check(*inputs(a.case),lines(a.observations));print(json.dumps(report,indent=2));return int(not report['pass'])
if __name__=='__main__':sys.exit(main())
