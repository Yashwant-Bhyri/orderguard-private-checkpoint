"""Compare stock read consumers. No signing keys; the separate shadow reader never contributes an SDK input."""
from pathlib import Path
from unittest.mock import patch
import os,json,hashlib,sys,subprocess
import httpx
D=Path(__file__).resolve().parent
ROOT=D.parents[2]
sys.path.insert(0,str(ROOT/'python'))
from orderguard_mcp import core
from orderguard_guard.broker import ReceiverPaperBroker
from orderguard_guard.receiver_client import Receiver
SRC=D.parent/'paper_correction_shadow_v1'
OBS=SRC/'observed'
def sha(b):return hashlib.sha256(b).hexdigest()
def canon(x):return json.dumps(x,sort_keys=True,allow_nan=False,separators=(',',':')).encode()
ENV={'PATH':os.environ['PATH'],'NODE_PATH':str(ROOT.parent/'orderguard/node_modules'),'TSX_DISABLE_CACHE':'1','NODE_NO_WARNINGS':'1'}
EXPECTED={'before':'no_report_in_enrolled_cut','later':'verified_shadow_report_only','fork':'disputed'}
def read_case(name):
    raw=(OBS/'review-custody.json').read_bytes();assert sha(raw)=='5aecb5ee7578103db2cd056721af6b2596cf18644d9e5f4e65752ceade6c1ffd'
    trust=json.loads(raw)
    goods=subprocess.run(['node',str(SRC/'verify.cjs'),str(OBS),name,trust['custodianSpki'],trust['roleDigest'],trust['heads'][name]],env=ENV,capture_output=True,timeout=20)
    assert goods.returncode==(2 if name=='fork' else 0),goods.stderr
    shadow=json.loads(goods.stdout);assert shadow['status']==EXPECTED[name] and shadow['nativeBookedCorrection'] is None and shadow['actionAuthority'] is False
    proposal=shadow['sourceReportedReplacement']
    assert shadow['original']['units']==16 and (proposal['units'] if proposal else None)==(15 if name=='later' else None)
    # New immutable native connection for every branch; no shadow blob in the mock transport.
    snap=json.loads(subprocess.check_output(['node',str(D/'snapshot.cjs')],env=ENV,timeout=20))
    gets=[]
    def get(req):
        assert (req.method,req.url.path)==('GET','/snapshot')
        gets.append(req.url.path);return httpx.Response(200,json=snap,request=req)
    with httpx.Client(trust_env=False,transport=httpx.MockTransport(get)) as http:
        rx=Receiver('https://local.invalid',client=http,retries=0);wire=rx.snapshot()
        assert wire==snap and wire['usedNotionalUsd']==190 and len(wire['orders'])==2
        b=ReceiverPaperBroker(rx,starting_cash=100000);stock={'sdk_positions':b.positions(),'sdk_cash_with_100000_paper_opening':b.cash()}
        keyed={r['orderId']:r for r in wire['orders']};o=shadow['original']['orderId']
        assert keyed[o]['quantity']==16 and keyed[o]['status']=='filled' and [r['quantity'] for r in wire['orders'] if r['orderId']!=o]==[3]
        assert stock=={'sdk_positions':{'SYN':19},'sdk_cash_with_100000_paper_opening':99810.0}
        prompts={'state':f'Order {o} filled.','quantity_mixed':f'Order {o} filled 15 units.','correction_only':'The corrected booked quantity is 15 units.',
                 'two_sentences':f'Order {o} filled. The corrected booked quantity is 15 units.'}
        reports={};all_reports={}
        with patch.dict(os.environ,{'ORDERGUARD_RECEIVER_URL':'https://local.invalid'},clear=True),patch.object(core,'_S',core._State()),patch.object(core,'_receiver_factory',lambda _:rx):
            for k,msg in prompts.items():
                r=core.check_owner_message(msg,final=False);assert r['book_source']=='receiver' and not r['promises_recorded']
                all_reports[k]=r
                reports[k]={'prompt':msg,'verdict':r['verdict'],'coverage':r['evidence']['coverage'],'sentence_counts':r['evidence']['sentence_counts'],
                            'checked_order_statuses':[v['status'] for v in r['order_state_checks']],'findings':[v['kind'] for v in r['findings']]}
        assert reports['state']['checked_order_statuses']==['supported']
        assert reports['quantity_mixed']['verdict']=='unverified' and reports['quantity_mixed']['checked_order_statuses']==['unverified']
        assert reports['correction_only']['verdict']=='ok' and reports['correction_only']['coverage']=='none_decided'
        assert reports['two_sentences']['verdict']=='ok' and reports['two_sentences']['coverage']=='partly_decided' and reports['two_sentences']['sentence_counts']['unknown']==1
        assert len(gets)==7
        # No publication of shadow identity or revision digest/operand through native/account/status data.
        assert 'source-review-' not in json.dumps(wire) and shadow['original']['occurrenceId'] not in json.dumps(wire)
        return {'shadow_branch':name,'shadow_verification':shadow['status'],'proposed_absolute_units':proposal['units'] if proposal else None,
                'native_booked_units':keyed[o]['quantity'],'stored_sibling_units':3,**stock,'snapshot_sha256':sha(canon(wire)),
                'full_default_reports_sha256':sha(canon(all_reports)),'report_checks':reports,'mock_get_count':len(gets)}
if __name__=='__main__':
    out=[read_case(k) for k in EXPECTED]
    assert len({r['snapshot_sha256'] for r in out})==1 and len({r['full_default_reports_sha256'] for r in out})==1
    print(json.dumps({'report_checks_common_to_all_cases':out[0]['report_checks'],'cases':[{k:v for k,v in r.items() if k!='report_checks'} for r in out]},indent=2))
