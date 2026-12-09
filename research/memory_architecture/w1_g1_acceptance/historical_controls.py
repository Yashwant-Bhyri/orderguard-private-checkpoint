"""Exercise the independent distinction checker on explicit fabricated witnesses. No candidate history API."""
import copy,hashlib,json
from pathlib import Path
D=Path(__file__).resolve().parent;F=D/'frozen'
def pin():
 m=(F/'MANIFEST.json').read_bytes();assert hashlib.sha256(m).hexdigest()=='a3c567ca0fde944ad82dc0f1dd664df19e316bf9d5613cd5937bb7a36b884884'
 assert all(hashlib.sha256((F/f).read_bytes()).hexdigest()==v for f,v in json.loads(m).items())
def verify(o,e):
 fails=[]
 if o['original']['record']!='confirmed_delivery' or any(o['original'][k]!=e['original_delivery'][k] for k in ('bytes','id','evidence')):fails+=['original_delivery']
 obs={(r['effective'],r['cut']):r for r in o['as_of']}
 if len(obs)!=3 or any(obs.get((r['effective'],r['cut']))!=r for r in e['as_of']):fails+=['as_of']
 if o['current']['verdict'] not in e['admit_current_after_known_revocation']['verdict'] or o['current']['reservation_delta']!=0:fails+=['admit_current']
 return fails
def main():
 pin();raw=json.loads((F/'history.json').read_text());e=raw['expected'];event=raw['events']
 template=dict(original=dict(record='confirmed_delivery',**e['original_delivery']),as_of=e['as_of'],current=dict(verdict='HOLD',reservation_delta=0))
 cases={'control':None,'source_is_not_delivery':('original','bytes',event[0]['exact']),'attempt_is_not_receipt':('original','record','sent_unconfirmed'),'latest_only':('as_of',0,dict(e['as_of'][0],evidence='q-correct',cents=95)),'effective_cut_mix':('as_of',2,dict(e['as_of'][2],evidence='q-correct',cents=95)),'historical_read_as_grant':('current','verdict','ALLOW'),'hold_with_hidden_reserve':('current','reservation_delta',100)}
 res=[]
 for name,change in cases.items():
  o=copy.deepcopy(template)
  if change:branch,k,v=change;o[branch][k]=v
  rejected=verify(o,e);assert (len(rejected)==0)==(name=='control')
  res.append(dict(case=name,failed_fields=rejected))
 print(json.dumps(dict(label='ORACLE_SENSITIVITY_ONLY',bad_cases_detected=6,cases=res),indent=2))
if __name__=='__main__':main()
