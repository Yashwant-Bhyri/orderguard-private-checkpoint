"""Characterize today's real consumer behavior. No correction, writer, socket, or financial action."""
import copy,json,sys,subprocess,os
from pathlib import Path
from unittest.mock import patch
D=Path(__file__).resolve().parent;R=D.parents[2];sys.path.insert(0,str(R/'python'))
import httpx
from orderguard_guard.receiver_client import Receiver
from orderguard_guard.broker import ReceiverPaperBroker,SnapshotUnavailable
from orderguard_mcp import core
ENV={k:os.environ[k] for k in ('PATH','TMPDIR') if k in os.environ};ENV.update(TSX_DISABLE_CACHE='1',NODE_NO_WARNINGS='1',NODE_PATH=str(R.parent/'orderguard/node_modules'))
reported=json.loads(subprocess.check_output(['node',str(D/'closed_read.cjs')],env=ENV))
def consume(wire):
    calls=[]
    def get(req):
        assert (req.method,req.url.path)==('GET','/snapshot')
        calls.append(req.url.path);return httpx.Response(200,json=wire,request=req)
    with httpx.Client(transport=httpx.MockTransport(get),trust_env=False) as h:
        rx=Receiver('https://paper.invalid',client=h,retries=0)
        broker=ReceiverPaperBroker(rx,starting_cash=100000)
        def measure(fun):
            try:return fun()
            except SnapshotUnavailable as err:return {'unavailable':err.code}
        pos=measure(broker.positions);cash=measure(broker.cash)
        with patch.dict(os.environ,{'ORDERGUARD_RECEIVER_URL':'https://paper.invalid'},clear=True),patch.object(core,'_S',core._State()),patch.object(core,'_receiver_factory',lambda _:rx):
            book,_=core._trusted_book()
            check=core.check_owner_message(f"Order {reported['targetId']} filled.",final=False)
            return {'sdk_positions':pos,'sdk_cash_on_declared_100000_opening':cash,'mcp_projected_positions':book.positions,
                    'named_mcp_status_claim_checked':[c['status'] for c in check['order_state_checks']],'snapshots_read':len(calls)}
wire=reported.pop('wire')
real=consume(wire);a=copy.deepcopy(wire);a['projectionState']='correction_unavailable';b=copy.deepcopy(wire);next(o for o in b['orders'] if o['orderId']==reported['targetId'])['correctedExecutedUnits']=15
assert real['sdk_positions']=={'SYN':19} and real['sdk_cash_on_declared_100000_opening']==99810 and real['mcp_projected_positions']=={'SYN':19.0}
new_header=consume(a);extra_cell=consume(b)
assert new_header['sdk_positions']==real['sdk_positions'] and new_header['mcp_projected_positions']==real['mcp_projected_positions']
assert extra_cell['sdk_positions']=={'unavailable':'unsupported_execution_schema'} and extra_cell['mcp_projected_positions']=={'SYN':19.0}
print(json.dumps({'native_real_closed_cut':reported,'unchanged_native_snapshot_and_actual_readers':real,
    'compatibility_probes_not_producer_outputs':{'unknown_top_level_projection_marker':new_header,'one_extra_per_row_corrected_field':extra_cell},
    'actual_booked_correction':None,'orders_or_transmissions':0},indent=2,sort_keys=True))
