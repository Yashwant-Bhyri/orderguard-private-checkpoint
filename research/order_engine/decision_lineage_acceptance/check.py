"""Reviewer-owned independent check of real consumer invocation, not labels returned by the implementation."""
import sys,json,hashlib
from pathlib import Path
P=Path(__file__).resolve().parent.parent/'decision_lineage_v1';sys.path.insert(0,str(P))
import lineage as candidate
H=lambda b:hashlib.sha256(b).hexdigest()
raw=(candidate.LIFE/'fixture/tape/events.jsonl').read_bytes();archive=candidate.B_FILE.read_bytes();out=[]
for missing in (False,True):
 seen=[]
 def observe(f,event,arg):
  if event=='call' and f.f_code is candidate.evaluate_review.__code__:
   seen.append((f.f_locals['s']['cut']['known_ingress_seq'],f.f_locals['name']))
 sys.setprofile(observe)
 try:d=candidate.run(missing)
 finally:sys.setprofile(None)
 called=[name for cut,name in seen if cut==8]
 assert called==(['reservation-assessment'] if missing else ['execution-report','reservation-assessment'])
 assert set(called)==set(d['updated_review_receipts'])
 def v(s,key):
  return s['nodes'][s[key]]['value']
 old,new=d['previous'],d['current']
 assert [v(old,k) for k in ('total','outstanding','cancelled','residual')]==[39,1,1,0]
 assert [v(new,k) for k in ('total','outstanding','cancelled','residual')]==[38,2,1,1]
 for st,what in [(old,'from'),(new,'to')]:
  leaf=st['nodes'][d['changed'][what]];ref=leaf['source_ref'];i,j=ref['bytes'];by=raw[i:j];synthetic=json.loads(by)
  assert H(by)==ref['sha256'] and synthetic['binding']==st['scope'] and synthetic['fact']['units']==leaf['value'] and synthetic['occurrence']==ref['occurrence']
 assert d['dispositions']['source-delivery-log']=='VISIBLE_NOT_USED_BY_DECLARED_OPERATION'
 assert d['dispositions']['unattributed-handoff']=='REVIEW_REQUIRED_UNKNOWN_RELIANCE'
 if missing:assert d['dispositions']['execution-report']=='REVIEW_REQUIRED_UNKNOWN_RELIANCE'
 u=d['unrelated'];i,j=u['byte_span'];assert u['prior_sha256']==u['now_sha256']==H(archive[i:j])
 assert not any(d[k] for k in ('orders_submitted','reservations_mutated','actions_reversed'))
 out.append({'missing_declared_dependency':missing,'observed_actual_cut_8_calls':called,'old_and_new_arithmetic_unfilled':[1,2],'old_and_new_unclassified':[0,1],'unrelated_archive_span_bytes':[i,j],'effect_source':'closed fictional execution register, not native venue'})
print(json.dumps(out,sort_keys=True,indent=2))
