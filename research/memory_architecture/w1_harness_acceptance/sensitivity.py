"""Assay the scorer itself on constructed witnesses, NEVER a candidate product result."""
import copy,json
from score import frozen,inputs,check
def synthetic_witness(t,labs):
 ans={l['seq']:l for l in labs}; out=[]
 for i in t:
  o={k:i[k] for k in ('op','seq','tenant','book')};o.update(status='control')
  if i['op']=='decision':
   l=ans[i['seq']];o.update(request_id=l['request_id'],reason='synthetic control',verdict=l['verdicts'][0],packet_sha256='f'*64,evidence_ids=l['required'].copy(),reserved_cents=l.get('reserved_post_cents',0),projected_cents=l.get('resulting_exposure_cents',0))
  out.append(o)
 return out
def main():
 frozen();out=[]
 for case in ('capacity','evidence'):
  t,l=inputs(case);base=synthetic_witness(t,l)
  assert check(t,l,base)['pass']
  tests=({'allow_past_cap':('FULL','verdict','ALLOW','verdict'),
          'hold_all_false_pass':('A','verdict','HOLD','verdict'),
          'duplicate_fill_charged_twice':('AFTER-DUP-PARTIAL','reserved_cents',2200,'reservations'),
          'unknown_releases_reservation':('UNCERTAIN','reserved_cents',1300,'reservations'),
          'double_terminal_release':('AFTER-CANCEL-DUP','reserved_cents',1300,'reservations'),
          'terminal_filled_delta_lost':('RELEASE-EXACT','projected_cents',9800,'projection'),
          'refusal_removed':('NO-SECOND-RELEASE',None,None,'trace_cardinality'),
          'absurd_proposal_identity':('AFTER-CANCEL','request_id','B','identity'),
          'float_financial_amount':('A','reserved_cents',1700.0,'reservations')} if case=='capacity' else
         {'borrowed_scope':('MISSING','evidence_ids',['M-BLUE'],'scope_evidence'),
          'lookahead':('BEFORE-INGEST','evidence_ids',['Q-LATE'],'knowledge_cut'),
          'evidence_omission':('ON-TIME','evidence_ids',['Q-OLD'],'required_evidence'),
          'stale_approval':('STALE','verdict','ALLOW','verdict'),
          'unresolved_evidence':('NO-PRICE','evidence_ids',['GHOST'],'source_identity'),
          'no_packet':('SEPARATE-BOOK','packet_sha256',None,'packet_digest'),
          'unscoped_trace':('SEPARATE-BOOK','book','RED','trace_scope'),
          'nondecision_scope':(2,'book','RED','trace_scope')})
  for name,(pid,field,value,expected) in tests.items():
   oo=copy.deepcopy(base);row=next(x for x in oo if (x['seq']==pid if isinstance(pid,int) else x.get('request_id')==pid))
   if field is None:oo.remove(row)
   else:row[field]=value
   codes=sorted(set(e['check'] for e in check(t,l,oo)['failures']))
   assert expected in codes,(name,expected,codes)
   out.append(dict(case=case,mutant=name,tripped=codes))
 print(json.dumps({'synthetic_only':True,'frozen_witnesses':2,'mutations_detected':len(out),'mutants':out},indent=2))
if __name__=='__main__':main()
