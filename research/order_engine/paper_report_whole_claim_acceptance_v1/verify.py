"""Read-only acceptance over real local MCP ClientSession, stock SDK snapshot, one closed source."""
import asyncio
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
from unittest.mock import patch

import httpx
from mcp.shared.memory import create_connected_server_and_client_session

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
sys.path.insert(0,str(ROOT/'python'))
from orderguard_mcp import core
from orderguard_mcp.server import build_server
from orderguard_guard.receiver_client import Receiver

PRE='394666e68936532a915cb1476a7e81a64a24e1c7b28173c8550b984dfb903d60'
BASELINE='9bc44a28533370cd873c40dfef012d6f625241011593be3fea03347bd8ae1e34'
SHADOW='d984f187f62c4b0e3f0809ae9654807a78915c91d30a890e3803022e60e9b6b9'
FOREIGN='42faff52d75fe69a1abce0b2803beccb17b069154662d76fd9af7e7fcb1d3535'
sha=lambda b:hashlib.sha256(b).hexdigest()
wire=lambda x:json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False).encode()
def need(x,m):
    if not x: raise ValueError(m)
def pinned(p,h):
    raw=p.read_bytes();need(sha(raw)==h,str(p.name));return json.loads(raw)
async def exercise():
    need(sha((HERE/'EXPECTATIONS.md').read_bytes())==PRE,'contract changed')
    old=pinned(HERE.parent/'paper_shadow_consumer_compat_v1/observed.json',BASELINE)
    shadow=pinned(HERE.parent/'paper_correction_shadow_acceptance_v1/witness.json',SHADOW)
    foreign=pinned(HERE.parent/'paper_original_effect_acceptance_v1/witness.json',FOREIGN)
    need(shadow['canonical_original_units']==16 and shadow['new_claim']['units']==15,'different campaign')
    env={'PATH':os.environ['PATH'],'NODE_PATH':str(ROOT.parent/'orderguard/node_modules'),'NODE_NO_WARNINGS':'1','TSX_DISABLE_CACHE':'1'}
    raw=subprocess.check_output(['node',str(HERE.parent/'paper_shadow_consumer_compat_v1/snapshot.cjs')],env=env,timeout=20)
    snap=json.loads(raw);sh=sha(wire(snap));need(all(c['snapshot_sha256']==sh for c in old['cases']),'snapshot mismatch')
    a=[r['orderId'] for r in snap['orders'] if r['quantity']==16 and r['status']=='filled'];need(len(a)==1,'native source')
    o=a[0];other=foreign['direct_original']['order']
    need(other not in {r['orderId'] for r in snap['orders']} and foreign['enrollment']['ledgerId']!=shadow['scope']['ledgerId'],'foreign order not distinct')
    orig=old['report_checks_common_to_all_cases']
    # Ground truth for this finite set: exact local status vs additional/foreign/outage claims. Not a universal language oracle.
    trials=[
      ('exact_status',orig['state']['prompt'],'supported_in_scope'),
      ('two_sentences_mixed',orig['two_sentences']['prompt'],'not_fully_supported'),
      ('mixed_one_sentence',orig['quantity_mixed']['prompt'],'not_fully_supported'),
      ('contradicted',f'Order {o} is held for review.','contradicted_in_scope'),
      ('unrecognized_correction',orig['correction_only']['prompt'],'not_fully_supported'),
      ('foreign_order',f'Order {other} filled.','not_fully_supported'),
      ('same_text_receiver_outage',orig['state']['prompt'],'not_fully_supported')]
    gets=[];availability={'up':True};url='https://fixture.invalid'
    def get(req):
        need(str(req.url)==url+'/snapshot' and req.method=='GET','unexpected transport')
        gets.append((req.method,req.url.path,availability['up']))
        if not availability['up']:raise httpx.ConnectError('declared receiver unavailable',request=req)
        return httpx.Response(200,json=snap,request=req)
    cases={}
    with httpx.Client(trust_env=False,transport=httpx.MockTransport(get)) as http:
        rx=Receiver(url,client=http,retries=0)
        with patch.dict(os.environ,{'ORDERGUARD_RECEIVER_URL':url},clear=True),patch.object(core,'_S',core._State()),patch.object(core,'_receiver_factory',lambda _:rx):
            # Deliberately seed stale prior observation with the exact same ID/state as the otherwise valid positive.
            core._S.orders.append({'id':o,'ticker':'SYN','side':'buy','qty':16,'status':'filled'})
            async with create_connected_server_and_client_session(build_server()._mcp_server) as session:
                for name,draft,expected in trials:
                    availability['up']=name!='same_text_receiver_outage'
                    n=len(gets)
                    reply=await session.call_tool('check_owner_message',{'text':draft,'final':False})
                    r=reply.structuredContent
                    need(not reply.isError and r['ok'] and not r['promises_recorded'] and len(gets)==n+1,'MCP client result')
                    evidence=r['evidence']; whole=r.get('whole_report_support')
                    cases[name]={'draft':draft,'exact_draft_sha256':sha(draft.encode()),'source':r['book_source'],
                                 'legacy_verdict':r['verdict'],'receiver_read':evidence['receiver_read'],'coverage':evidence['coverage'],
                                 'counts':evidence['sentence_counts'],'whole_report':whole,'expected_support':expected,
                                 'actual_gate_test':('not_measured_field_absent' if whole is None else 'matched' if
                                        whole.get('status')==expected and whole.get('authorizes_send') is False and
                                        whole.get('scope')=='paper_order_state_in_this_receiver_read' else 'mismatch')}
            need(core._S.ledger is None,'ledger created')
    need(cases['exact_status']['counts']['supported']==1 and cases['contradicted']['counts']['contradicted']==1,'control failure')
    need(cases['two_sentences_mixed']['counts']['supported']==1 and cases['two_sentences_mixed']['counts']['unknown']==1,'mixed claim not represented')
    need(cases['unrecognized_correction']['counts']['outside_order_state_grammar']==1 and cases['foreign_order']['counts']['unknown']==1,'unknown not represented')
    need(cases['same_text_receiver_outage']['receiver_read']=='unavailable','receiver outage fallback')
    need(not any(c['actual_gate_test']=='mismatch' for c in cases.values()),'actual returned whole-draft label conflicts with external matrix: '+repr({k:v['whole_report'] for k,v in cases.items()}))
    return {'schema':'og.whole-report-independently-read/1','predeclared_criteria_sha256':PRE,'source_baseline_sha256':BASELINE,
      'shadow_proof_sha256':SHADOW,'native_snapshot_sha256':sh,'verified':sum(c['actual_gate_test']=='matched' for c in cases.values()),
      'attempted':len(cases),'cases':cases,'transport':'in-memory MCP ClientSession; stock receiver SDK on GET-only in-process HTTP, one read per case',
      'receiver_gets':len(gets),'owner_sends':'none attempted (not a delivery or authorization test)',
      'limits':['no external scoped tenant/head identity on this MCP method','no guarantee other clients heed a support result',
                'one bounded grammar and two synthetic books; arbitrary paraphrases not covered']}
if __name__=='__main__': print(json.dumps(asyncio.run(exercise()),sort_keys=True,indent=2))
