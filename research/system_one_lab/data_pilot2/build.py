from pathlib import Path
import json,hashlib,sys
from world import *
from render import render
def emit(path,items):
 path.write_text(''.join(json.dumps(i,sort_keys=True,ensure_ascii=False)+'\n' for i in sorted(items,key=lambda s:tag(s.get('case_id',s.get('root',''))+'order'))))
def main(out):
 if out.exists() and any(out.iterdir()):raise ValueError('use empty output dir')
 out.mkdir(parents=True,exist_ok=True);inputs=[];keys=[];worlds=[]
 for m in range(4):
  for r in range(2):
   orig=build(m,r,0)
   for v in range(6):
    w=build(m,r,v);verdict,margin=judge(w)
    assert verdict==VERDICTS[v]
    diff=[k for k in orig if w[k]!=orig[k]]
    assert len(diff)==(v!=0)
    coreid=tag(f'latent/{orig["key"]}/{v}')
    worlds.append({'case_id':coreid,'world':w})
    for sty in ('letter','log'):
     jid=tag(f'view/{coreid}/{sty}')
     q=render(w,sty,jid)
     if v==3:req=[3,6] # governing rule and actually contested datum
     elif v==4:req=[0,5] # authentic selector and consequential context
     elif v==2:req=[1,6] # citation policy, registry vs editable proposal
     else:req=[0,1,3,4,6,7] # full derivative: authorized route, notice policy/sequence, verified mechanism
     keys.append({'case_id':jid,'root':orig['key'],'family':NAMES[m],'view':sty,'latent':coreid,'control_latent':tag(f'latent/{orig["key"]}/0'),'dev_only':True,'expected':verdict,'headroom_or_signer_margin_if_known':margin,'single_changed_field':diff,'eligible_scope':w['book'],'reference_evidence_ids':[q['events'][n]['id'] for n in req]})
     inputs.append(q)
 emit(out/'inputs.jsonl',inputs);emit(out/'development_key.jsonl',keys);emit(out/'worlds.jsonl',worlds)
if __name__=='__main__':main(Path(sys.argv[1]))
