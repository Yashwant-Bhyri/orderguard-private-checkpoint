"""Author fictional observations and their external demo roster. No ledger, escrow or broker writer."""
import json,sys
from pathlib import Path
here=Path(__file__).resolve().parent;sys.path.insert(0,str(here.parents[2]/'python'))
from orderguard_autonomy.state import GENESIS,entry_hash
def observation_rsv(agent,oid,rid,amount,contract,node):
    return {'kind':'reserve','order':{'order_id':oid,'agent':agent,'contract_id':contract,'symbol':'SYN','side':'buy','quantity':amount,'limit_price':1,'idempotency_key':'original/'+oid,'venue':'fixture-only'},
            'reservation':{'order_id':oid,'reservation_id':rid,'domain':node,'notional_usd':amount,'risk_units':0.0}}
def trans(oid,to):return {'kind':'transition','order_id':oid,'to':to}
def chain(events):
    out=[];prior=GENESIS
    for n,e in enumerate(events,1):
        h=entry_hash(n,prior,e);out.append({'seq':n,'prev':prior,'hash':h,'event':e});prior=h
    return out
def main():
    d={'shared':'demo/desk-A','independent':'demo/desk-B'}
    rosters={'shared':[('amber','c-a','firm/A/amber'),('blue','c-b','firm/A/blue')],'independent':[('cedar','c-c','firm/B/cedar')]}
    aa=chain([observation_rsv('amber','O1','firm/A/amber#1:O1',50,'c-a','firm/A/amber'),trans('O1','submitted'),trans('O1','uncertain'),
              observation_rsv('blue','O2','firm/A/blue#1:O2',40,'c-b','firm/A/blue'),trans('O2','submitted'),trans('O2','acknowledged')])
    bb=chain([observation_rsv('cedar','O1','firm/B/cedar#1:O1',25,'c-c','firm/B/cedar'),trans('O1','submitted')])
    data={'format':'c12-pending-observations/1','streams':{}}
    reg={'format':'c12-local-pending-enrollment/1','scope_basis':'closed fictional paper roster; not an independent source attestation','domains':{}}
    for name,evs in [('shared',aa),('independent',bb)]:
        identity=d[name];capture='paper-stream/'+name+'/inc-001'
        data['streams'][capture]={'scope':identity,'cut_label':'t-close-07','currency':'USD','period':'point_in_time_open_reservations',
                                   'deliveries':evs+[evs[0],evs[2]] if name=='shared' else evs}
        reg['domains'][name]={'scope':identity,'stream':capture,'head':{'seq':len(evs),'hash':evs[-1]['hash']},
                'cut_label':'t-close-07','currency':'USD','period':'point_in_time_open_reservations','declared_roster_complete':True,
                'members':[{'agent':a,'contract_id':b,'escrow_node':c} for a,b,c in rosters[name]],'comparison_cap_major_USD':100,
                'what_if_extra_major_USD':{'amber':10,'blue':10} if name=='shared' else {}}
    (here/'enrollment.json').write_text(json.dumps(reg,indent=2)+'\n')
    (here/'observations.json').write_text(json.dumps(data,indent=2)+'\n')
if __name__=='__main__':main()
