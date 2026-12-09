"""Actual legacy account & MCP public functions, actual native snapshot projection; GET-only in-memory HTTP fixture."""
from pathlib import Path
import os,json,subprocess,sys,hashlib
from unittest.mock import patch
import httpx
D=Path(__file__).resolve().parent;ROOT=D.parents[3];sys.path.insert(0,str(ROOT/'python'))
from orderguard_guard.receiver_client import Receiver
from orderguard_guard.broker import ReceiverPaperBroker
from orderguard_mcp import core
def ask(filename):
    env={k:os.environ[k] for k in ('PATH','TMPDIR') if k in os.environ}
    env.update(NODE_PATH=str(ROOT.parent/'orderguard/node_modules'),TSX_DISABLE_CACHE='1',NODE_NO_WARNINGS='1')
    snap=json.loads(subprocess.check_output(['node',str(D/'snapshot.cjs'),filename],env=env,timeout=10))
    calls=[]
    def get(r):
        assert (r.method,r.url.path)==('GET','/snapshot')
        calls.append([r.method,r.url.path]);return httpx.Response(200,json=snap,request=r)
    with httpx.Client(transport=httpx.MockTransport(get),trust_env=False) as http:
        rx=Receiver('https://local.invalid',client=http,retries=0)
        public=rx.snapshot();assert public==snap
        b=ReceiverPaperBroker(rx,starting_cash=100000);pos=b.positions();cash=b.cash()
        by={r['clientOrderId']:r for r in public['orders']}
        one,two=by['paper-sim-original'],by['paper-sim-approval']
        with patch.dict(os.environ,{'ORDERGUARD_RECEIVER_URL':'https://local.invalid'},clear=True),patch.object(core,'_S',core._State()),patch.object(core,'_receiver_factory',lambda _:rx):
            reports={}
            for label,msg in [('first',f"Order {one['orderId']} filled."),('second',f"Order {two['orderId']} filled."),('publisher_claim','The local execution publisher signed this occurrence.')]:
                r=core.check_owner_message(msg,final=False)
                reports[label]={'verdict':r['verdict'],'source':r['book_source'],'coverage':r['evidence']['coverage'],'order_checks':[c['status'] for c in r['order_state_checks']],
                            'checked_order_ids':[c['order_ids'] for c in r['order_state_checks']],'promises_recorded':r['promises_recorded']}
                assert r['book_source']=='receiver' and r['promises_recorded']==[]
        assert all(r['clientOrderId'] and r['status'] in ('filled','held') for r in snap['orders'])
        assert len(calls)==6 and all(x==['GET','/snapshot'] for x in calls)
        orig=json.loads((D.parent/'original.json').read_bytes());sig_id=orig['occurrence']['id']
        assert sig_id not in json.dumps(public) and 'paperExecutionOriginalV1' not in json.dumps(public)
        assert reports['first']['order_checks']==['supported']
        assert reports['publisher_claim']['order_checks']==[] and reports['publisher_claim']['coverage']=='none_decided',reports
        assert (pos,cash)==(({'SYN':100},99000.0) if filename=='paper.sqlite' else ({'SYN':40},99600.0))
        assert (reports['second']['order_checks']==['supported'])==(filename=='paper.sqlite'),reports
        return {'source_db':filename,'snapshot_keys':sorted(public),'order_row_fields':sorted(one),'sdk_positions':pos,'sdk_cash_with_100000_paper_opening':cash,
            'observed_order_states':{k:by[k]['status'] for k in sorted(by)},'original_signature_or_occurrence_in_default_snapshot':False,
            'mcp_reports':reports,'local_mock_gets':len(calls),'network_calls':0,'submissions':0,'owner_messages_sent':0}
if __name__=='__main__':print(json.dumps({'held_then_final':[ask('held-cut.sqlite'),ask('paper.sqlite')]},indent=2))
