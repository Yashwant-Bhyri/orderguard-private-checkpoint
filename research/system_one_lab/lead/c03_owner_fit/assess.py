"""Two distinct advisory questions. No domain coercion, deployment hooks, model or execution."""
import argparse,json,sys
from native_control import D,pin,identity,require,contrast,actual_fixture
DATA=D.parents[1]/'c03_useful_quantity'
BINDER_SHA='21b113f10be0827a756d9fd6ab68937301d2dd796fd3938f688509e1917ad2f2'
require(pin((DATA/'quantity.py').read_bytes())==BINDER_SHA,'quantity source changed')
sys.path.insert(0,str(DATA));import quantity
ARMS=('arm-a','arm-b','arm-c')
def unknown(reason):
 return {'status':'not_established','reason':reason,'owner_authorship':'not_established','authorization':'not_granted','dispatch':False}
def enrolled(packet,arm):
 if arm not in ARMS or not isinstance(packet,dict):return None
 actual=quantity.inputs(arm)
 if identity(actual)!=identity(packet):return None
 return actual
def evidence_view(domain,proposal_ref,arm,packet):
 if domain!='museum-weekly-service' or not proposal_ref:return unknown('no_enrolled_owner_or_planning_source_for_this_domain_and_proposal')
 p=enrolled(packet,arm)
 if p is None:return unknown('unbound_or_changed_source_packet')
 facts=p['facts']
 quote_fields=['offer_lot','offer_price','list_price','budget']
 bound=identity([p['scope'],p['as_known_at'],{k:facts[k] for k in quote_fields}])
 if proposal_ref!=bound:return unknown('different_proposal_or_cutoff')
 c=quantity.checked(p)
 require(c['case_id']==arm and c['scope']==p['scope'] and c['as_known_at']==p['as_known_at'] and c['action']=='none','unaligned_quantity_read')
 require(p['owner_authorship_or_assent']=='not_evidenced' and c['owner_intent_or_assent']=='unknown' and c['owner_authorization']=='not_established','unexpected provenance')
 typed=c['fit_for_stated_lunches'];kind=typed['status'];owner=unknown('Only a scoped service-planner brief is enrolled; there is no authenticated owner-origin record for this offer and period.')
 labels={'exceeds_stated_need':'documented_plan_calls_for_less','exact_stated_quantity_match':'quantity_matches_documented_plan','below_stated_need':'documented_plan_calls_for_more','unknown':'cannot_assess_quantity_missing_unit_or_source'}
 require(kind in labels,'not an enrolled quantitative result')
 return {'schema':'og.dev.scope-and-use-sidecar/v1','proposal_ref':bound,'case_id':arm,'checked_as_of':p['as_known_at'],'scope':p['scope'],'source_packet_sha256':identity(p),
    'proposition':'Does the quoted intact lot correspond to the documented service plan for this week?',
    'affordability':c['budget'],'documented_task_fit':{'status':labels[kind],'actual_checked_result':typed,'remaining_unknown_use':c['use_beyond_stated_lunches'],'suggested_internal_review':c['operator_read']},
    'stated_purpose':p['purpose_basis'],'decisive_inputs':{k:{y:v[y] for y in ('issuer','quote','unit','body_sha256','source_file','byte_span')} for k,v in facts.items()},
    'source_role':'paper_service_planner_not_verified_owner','owner_purpose_fit':owner,'owner_preference':'not_inferred','authorization':'not_granted','dispatch':False}
def planning(arm):
 p=quantity.inputs(arm);f=p['facts'];ref=identity([p['scope'],p['as_known_at'],{k:f[k] for k in ('offer_lot','offer_price','list_price','budget')}])
 return {'domain':'museum-weekly-service','agent_intent_advice':{'status':'not_applicable','reason':'Native scope_check asks a trading-model question about an order. A food-service offer is not that input. No model answered.'},'sidecar':evidence_view('museum-weekly-service',ref,arm,p),'action':'none'}
def native(*,reply=0.95,sidecar=None):
 ctl=actual_fixture(reply=reply)
 # This public native input contains no proposition-specific independently verified owner context.
 # Never attach a nonfinancial purpose just because the number or agent assertion happens to match.
 return {'domain':'native-paper-order','agent_intent_advice':ctl,'owner_purpose_fit':evidence_view(ctl['domain'],ctl['proposal_fingerprint'],None,sidecar),'native_advice_unchanged':True,'action':'none'}
def report():
 r=contrast()
 return {'native_library_control':native(),'native_boundary_contrast':{'metadata_changes_prepared_state':r['owner_metadata_changes_native_state'],'unavailable_control':r['unavailable_control'],'conclusion':r['conclusion']},
        'separate_paper_planning_examples':[planning(a) for a in ARMS],
        'reach':'Opt-in operator sidecar plus true native library control; no change to existing pre-trade code, HTTP/MCP endpoints or production authorization.'}
if __name__=='__main__':
 a=argparse.ArgumentParser();a.add_argument('--case',required=True,choices=(*ARMS,'native','compare'));o=a.parse_args()
 print(json.dumps(report() if o.case=='compare' else native() if o.case=='native' else planning(o.case),ensure_ascii=False,sort_keys=True))
