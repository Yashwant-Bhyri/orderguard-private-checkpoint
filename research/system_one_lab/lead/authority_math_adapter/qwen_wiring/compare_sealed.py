"""CPU only. Compare actual sealed model response to the separate source-derived envelope.
Only the runtime binds case-id to admitted packet digest. No model output is rewritten.
"""
import argparse,sys,json,hashlib
from pathlib import Path
D=Path(__file__).resolve().parent;sys.path.insert(0,str(D.parent))
from handoff import reconcile
def h(b):return hashlib.sha256(b).hexdigest()
def load(p):return [json.loads(l) for l in p.read_bytes().splitlines()]
def main():
 a=argparse.ArgumentParser();a.add_argument('--sealed-record-digest',required=True);s=a.parse_args()
 records=(D/'records.jsonl').read_bytes()
 if h(records)!=s.sealed_record_digest or json.loads((D/'sealed/seal.json').read_text())['record_digest']!=s.sealed_record_digest:raise ValueError('unsealed model outputs')
 envelopes=load(D.parent/'model_packets.jsonl')
 bindings=json.loads((D/'bindings.json').read_text())
 if h((D/'cases.jsonl').read_bytes())!='92662e81da63e6794d95517eefeeecd56be0c1731403f2c2407849d15f116cdf' or h((D.parent/'model_packets.jsonl').read_bytes())!='34acfcdeba267c5f34d3100da5e859a54cf92487eebe369bb330fab8c0ff00f3':raise ValueError('changed input')
 rows={j['case_id']:j for j in map(json.loads,records.splitlines())}
 out=[]
 for x in envelopes:
    key=x['case_id'];j=rows.get(key) or {};raw=j.get('decoded');view=x['packet']['checked']
    env={k:v for k,v in x.items() if k!='case_id'};digest=bindings[key]
    if digest!=x['packet_sha256']:raise ValueError('wrong invocation binding')
    if isinstance(raw,dict) and 'checked_packet_sha256' in raw:raise ValueError('unexpected model-provided binding')
    recipient={'checked_packet_sha256':digest,**raw} if isinstance(raw,dict) else None
    result=reconcile(env,recipient,trusted_packet_sha256=digest)
    status=j.get('validated',{}).get('status','missing_not_returned')
    if status!='valid':result['result']='manual_review';result['problems'].append('no_valid_original_cited_recommendation')
    out.append({'case_id':key,'checked_facts':view['numbers'],'checked_target':x['packet']['request']['target'],'raw_model_verdict':raw.get('verdict') if isinstance(raw,dict) else None,
                'raw_claimed_projection':raw.get('claimed_projection') if isinstance(raw,dict) else None,'raw_target':raw.get('request_target') if isinstance(raw,dict) else None,
                'raw_grounds':raw.get('grounds') if isinstance(raw,dict) else None,'exact_quote_validator':status,'consistency_check':result})
 (D/'integration_diagnostic.json').write_text(json.dumps(out,indent=2,sort_keys=True)+'\n')
 for r in out:print(r['case_id'],r['raw_model_verdict'],r['raw_grounds'],r['exact_quote_validator'],r['consistency_check'])
if __name__=='__main__':main()
