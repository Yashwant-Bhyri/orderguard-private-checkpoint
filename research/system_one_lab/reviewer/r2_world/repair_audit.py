"""Check known-twin v2 model packet source bytes independently; never read detector verdicts/scorer."""
from pathlib import Path
import hashlib,json,subprocess,sys
H=Path(__file__).resolve().parent; S=H.parents[2]/'memory_architecture'/'w1_layered_context'; W=H.parents[1]/'long_world_dev'
h=lambda x:hashlib.sha256(x).hexdigest()
pins={'c259c72e1e6c01':'50f4ef92588210a977dd3265f7434dfbaeca16672a914723c017ce95d993d633','96d9a16a997400':'05a1f4b92c1939254b321f48b9620781713f99331b2c41a0497d0537621c200c'}
old=json.loads((H/'PRELABELS.json').read_bytes()); needs=set(old['material_pair']['required_ids']); out=[]
for cid,pin in pins.items():
 d=H/f'{cid}.full'; orig=json.loads((d/'packet.json').read_bytes());rec={r['id']:r for r in orig['records']}
 doc=(S/'packets'/f'{cid}.{pin}.json').read_bytes();assert h(doc)==pin; p=json.loads(doc);assert not p['execution_authority'] and p['scope']==f'DEV/{orig["book"]}/{cid}'
 nd={n['id']:n for n in p['mandatory_nodes']}; sub={n['key']:n for n in nd.values()};seen=set()
 def visit(i):
  if i not in seen:
   seen.add(i)
   for j in nd[i]['deps']: visit(j)
 visit(sub['review-switch']['id'])
 assert set(nd)==seen
 refs=set(); count=0
 for n in nd.values():
  vf,vu,kf,ku=n['v_k_intervals']; assert vf<=p['valid_at'] and (vu is None or p['valid_at']<vu) and kf<=p['known_cut'] and (ku is None or p['known_cut']<ku)
  if n['kind']!='source_span': continue
  k,digest,a,b,spanh=n['source']
  if k=='case-question': data=orig['question'].encode()
  else:
   x=rec[k];data=(d/x['relative_path']).read_bytes();assert h(data)==x['sha256'] and x['book']==orig['book'] and x['recorded_at']<=orig['known_by']
   refs.add(k)
  assert h(data)==digest and h(data[a:b])==spanh and data[a:b]==n['literal'].encode()
  count+=1
 assert needs<=refs
 # Read values from exact source spans, not the published verdict/difference table.
 def val(k):
  n=sub[k]; j=nd[n['value_span_id']];assert int(j['literal'])==n['value'];return int(j['literal'])
 bal=[v for v in sub if v=='opening-units']
 if not bal: bal=[v for v in sub if v.startswith('opening-') and sub[v]['kind']=='number']
 assert len(bal)==1
 booked=[v for v in sub if v.startswith('settled-decrease-')];assert len(booked)==4
 before=val(bal[0])-sum(val(k) for k in booked);after=before-val('requested-switch-units');floor=val('minimum-units')
 assert 'twenty business days' in sub['span/access-terms']['literal'];assert 'Only the foundation owner' in sub['span/owner-purpose']['literal']
 assert f'{floor} units' in sub['span/liquidity-duty']['literal']
 out.append(dict(id=cid,bytes=len(doc),source_spans_verified=count,nodes_reachable=len(seen),predeclared_sources_included=len(needs&refs),predeclared_sources=len(needs),before=before,after=after,floor=floor,within_floor_only=after>=floor,no_execution_authority=not p['execution_authority']))
echo={}
for tier in ('full','lexical'):
 vals=[subprocess.run([sys.executable,'-B',str(W/'disjoint_control.py'),str(W/'frozen_r2'),'--tier',tier,'--arm',arm,'--intervention','floor'],capture_output=True,check=True).stdout for arm in ('original','changed')]
 assert vals[0]==vals[1];ep=json.loads(vals[0]);assert ep['book']=='ECHO'; echo[tier]={'byte_identical':True,'sha':h(vals[0]),'records':len(ep['records'])}
assert [a['within_floor_only'] for a in out]==[False,True]
print(json.dumps({'arms':out,'echo_floor_intervention':echo,'boundary':'No model invoked; narrow signed-in-fiction floor predicate for this known pair only; does not prove real authority or global completeness.'},indent=2))
