"""Independent saved-artifact checks; reads JSON only, no imports of builder or renderer."""
import collections,copy,json,pathlib,re,sys,hashlib
V=('proceed','proceed_and_notify','revise','investigate','ask_owner','hold')
def chk(ok,msg):
 if not ok:raise ValueError(msg)
def check(d):
 def get(name):return [json.loads(l) for l in (d/name).read_text().splitlines()]
 qs,ks,ws=get('inputs.jsonl'),get('development_key.jsonl'),get('worlds.jsonl')
 q={v['case_id']:v for v in qs};k={v['case_id']:v for v in ks};w={v['case_id']:v['world'] for v in ws}
 chk(len(q)==len(qs)==len(k)==len(ks)==96 and len(w)==len(ws)==48 and q.keys()==k.keys(),'ID coverage')
 by=collections.defaultdict(list); strata=collections.Counter();rr=set();positive=0;future=0
 for i,g in k.items():
  z=q[i];x=w[g['latent']];c=w[g['control_latent']]
  chk(set(z)=={'case_id','known_by','decision_at','book','proposal','events'},'input fields')
  chk(z['known_by']==z['decision_at'] and all(e['recorded']<=z['known_by'] for e in z['events']),'future evidence')
  ids=[e['id'] for e in z['events']];chk(len(ids)==len(set(ids)) and set(g['reference_evidence_ids'])<=set(ids),'evidence identity')
  chk(z['book']==g['eligible_scope']==x['book'],'scope')
  diff=[s for s in x if x[s]!=c[s]]
  chk(diff==g['single_changed_field'] and len(diff)==int(g['expected']!='proceed'),'one causal field')
  n=x['obs'];m=x['m'];r=x['r']
  if n is None:exp='investigate'
  else:
   valid=[(50+3*r<=30+r+n) if m==0 else False,(12+r+n<=43+3*r) if m==1 else False,(95+r+(55 if r else 50)<=130+r+(48 if n==1 else 0)) if m==2 else False,n!='east' if m==3 else False][m]
   exp='hold' if not valid else 'ask_owner' if x['owner']!='delegate' else 'revise' if x['ref']!=x['memo'] else 'proceed_and_notify' if x['ordinal']%5==0 else 'proceed'
  chk(exp==g['expected'],'independent decision reconstruction')
  by[g['latent']].append(i);strata[(g['view'],g['family'],g['expected'])]+=1;rr.add(g['root'])
 chk(len(rr)==8 and len(strata)==48 and set(strata.values())=={2},'root/label support')
 for l,twins in by.items():
  chk(len(twins)==2,'view count')
  a,b=(q[i] for i in twins);aa,bb=(k[i] for i in twins)
  chk({aa['view'],bb['view']}=={'letter','log'} and aa['expected']==bb['expected'],'view agreement')
  for e,f in zip(a['events'],b['events']):chk(all(e[s]==f[s] for s in ['id','source','book','effective','recorded']),'provenance stable between views')
 return dict(unique_decisions=len(w),model_visible_presentations=len(q),underlying_roots=len(rr),mechanism_style_verdict_groups=len(strata),rows_each_group=2,provider_requests=0,human_adjudications=0,file_digests={f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in sorted(d.glob('*.jsonl'))})
if __name__=='__main__':print(json.dumps(check(pathlib.Path(sys.argv[1])),indent=2,sort_keys=True))
