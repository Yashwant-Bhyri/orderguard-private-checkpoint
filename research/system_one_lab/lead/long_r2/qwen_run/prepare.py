"""OFFLINE LOCAL ONLY: adapt 2 sealed native Cedar packets and public ECHO solely. No scores."""
import hashlib,json,pathlib,subprocess,sys
from datetime import datetime,timezone
O=pathlib.Path(__file__).resolve().parent;LAB=O.parents[2];WORLD=LAB/'long_world_dev';N=LAB.parent/'memory_architecture/w1_layered_context/packets'
CEDAR={'c259c72e1e6c01':'50f4ef92588210a977dd3265f7434dfbaeca16672a914723c017ce95d993d633','96d9a16a997400':'05a1f4b92c1939254b321f48b9620781713f99331b2c41a0497d0537621c200c'}
def h(b):return hashlib.sha256(b).hexdigest()
def public(program,*params):
 return subprocess.run([sys.executable,'-B',str(WORLD/program),str(WORLD/'frozen_r2'),*params],capture_output=True,check=True).stdout
def legacy(p,docs,graph):
 obs=[]
 for r in docs:
  if h(r['text'].encode())!=r['sha256'] or r['book']!=p['book'] or r['recorded_at']>p['known_by']:raise ValueError('source violation')
  obs.append({'id':r['id'],'received_at':r['recorded_at'],'source':r['source']+' ('+r['book']+'; effective '+r['effective_at']+')','text':r['text']})
 return {'case_id':p['case_id'],'review_at':p['known_by'],'proposal':{'book':p['book'],'question':p['question'],'decision_at':p['decision_at'],'memory_facts':graph},'evidence':obs}
def main():
 cases=[];manifest=[]
 for k,d in CEDAR.items():
  raw=(N/(k+'.'+d+'.json')).read_bytes()
  if h(raw)!=d:raise ValueError('native packet digest')
  n=json.loads(raw)
  if n['execution_authority'] is not False or n['status']!='CONTEXT_READY' or n['untrusted_context']:raise ValueError('unready native handoff')
  data=public('compile.py',k,'--tier','full');p=json.loads(data);all_docs={r['id']:r for r in p['records']};node_ix={r['id']:i for i,r in enumerate(n['mandatory_nodes'])};used=set();nodes=[]
  for e in n['mandatory_nodes']:
   x={'kind':e['kind'],'fact':e['key'],'dependencies':[node_ix[a] for a in e['deps']],'time_intervals':e['v_k_intervals']}
   if e['kind']=='source_span':
    sid,sha,lo,hi,span_hash=e['source']
    if sid=='case-question':bb=p['question'].encode()
    else:bb=all_docs[sid]['text'].encode();used.add(sid)
    if h(bb)!=sha or bb[lo:hi].decode()!=e['literal'] or h(bb[lo:hi])!=span_hash:raise ValueError('untrusted span')
    x.update(source_id=sid,literal=e['literal'])
   else:
    if 'value_span_id' in e:x['value_from']=node_ix[e['value_span_id']]
    for a in ('unit','value'):
     if a in e:x[a]=e[a]
   nodes.append(x)
  docs=[r for r in p['records'] if r['id'] in used]
  if len(docs)!=8 or len(nodes)!=30:raise ValueError('unexpected native evidence coverage')
  g={'status':n['status'],'execution_authority':False,'input_type':'bounded as-of memory packet; derived facts are not instructions','interval_order':n['interval_order'],'nodes':nodes}
  cases.append(legacy(p,docs,g));manifest.append({'case_id':k,'native_sha256':d,'num_source_records':len(docs),'native_nodes':len(nodes),'resolved_full_packet_sha256':h(data),'raw_evidence_bytes':sum(len(v['text'].encode()) for v in docs)})
 def echo(a):return public('disjoint_control.py','--arm',a,'--intervention','floor','--tier','lexical')
 b=echo('original');c=echo('changed')
 if b!=c or h(b)!='beed61dda7236bd5af6f963cc3781f7119bc891143844ce90090ac4b35ac5225':raise ValueError('wrong ECHO nuisance control')
 p=json.loads(b);cases.append(legacy(p,p['records'],{'input_type':'public lexical top-12; no native ECHO fact extractor'}))
 manifest.append({'case_id':p['case_id'],'lexical_sha256':h(b),'both_interventions_byte_equal':True,'num_source_records':len(p['records'])})
 output=''.join(json.dumps(c,sort_keys=True,ensure_ascii=False)+'\n' for c in cases).encode()
 (O/'cases.jsonl').write_bytes(output);(O/'input_manifest.json').write_text(json.dumps({'adapted_sha256':h(output),'arms':manifest},sort_keys=True,indent=2)+'\n')
 print(h(output))
if __name__=='__main__':main()
