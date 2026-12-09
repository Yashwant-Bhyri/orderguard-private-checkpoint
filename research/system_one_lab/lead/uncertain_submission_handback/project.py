"""Read-only display of one caller-admitted synthetic mapper return. No receiver/router/network imports."""
from pathlib import Path
import json,hashlib,re,sys,math
D=Path(__file__).resolve().parent;sys.path.insert(0,str(D.parent/'authority_math_adapter'))
from checked_view import combine,receipt_digest
FILE_PIN='4b462407a572532fcdbd05946cd5218a9f15959bfdf3e99ebc05612a98126829'
PRODUCER={'mapper':'bb64a7f6792c8f6f471e785c10718bbcbcadc2d7d155ea4add611dca1b28b54d','router':'327989dc35b72c7c8472d0134ca90ea2762935420bad820b685c7347d06058b5'}
def canon(x):return json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()
def h(b):return hashlib.sha256(b).hexdigest()
def goodkey(s):return isinstance(s,str) and re.fullmatch(r'[A-Za-z0-9_.-]{8,64}',s)
def unavailable(why):
 return {'status':'unavailable','issue':why,'statement':'No trusted paper submission outcome is available. Neither placement nor nonplacement may be asserted.',
         'placement_proved':False,'nonplacement_proved':False,'external_lookup_performed':False,'retry_performed':False,'permission':False,'cash_release':'not_determined',
         'next':'Preserve the original trace and obtain a separately verified binding; do not resend or present a fill/rejection.'}
def view(e,*,trusted_row_sha256,registered_command):
 try:
    if h(canon(e))!=trusted_row_sha256 or e['source']!='orderguard_mcp.core.submit_order' or e['mode']!='offline_synthetic_mapper' or e['source_code_digests']!=PRODUCER:return unavailable('unadmitted_paper_source')
    b=e['call_binding'];n=e['native_result'];metrics=e['capture']
    if b!=registered_command or not (goodkey(b['requested_client_order_id']) and goodkey(b['original_client_order_id']) and isinstance(b['request_fingerprint'],str) and re.fullmatch(r'[0-9a-f]{64}',b['request_fingerprint'])):return unavailable('wrong_original_command')
    if not (n.get('ok') is True and n.get('layers')=='L5+L6+L8' and type(n['submitted']) in (bool,type(None))):return unavailable('invalid_mapper_return')
    if metrics['receiver_is_in_memory'] is not True or any(type(metrics[k])!=int or metrics[k]!=0 for k in ('external_socket_attempts','readback_calls','second_submit_calls','owner_notifications')):return unavailable('unsupported_transport_boundary')
    tag=n['status'];sent=n['submitted'];calls=metrics['fixture_original_posts'];gate=n['gate']['decision'];placement=False;nonplacement=False;simulated_fill=False
    if type(calls)!=int:return unavailable('malformed_post_counter')
    if tag=='unconfirmed' and sent is None:
        if (gate!='allow' or n.get('next_step')!='reconcile_original' or n.get('request_fingerprint')!=b['request_fingerprint'] or n.get('requested_client_order_id')!=b['requested_client_order_id'] or n.get('reconcile_client_order_id')!=b['original_client_order_id'] or calls!=1 or n.get('replay') is not False):return unavailable('unbound_or_unsupported_unconfirmed_receipt')
        why='The paper receiver did not return a usable acknowledgement. The gate allowed this attempt, but neither placement nor nonplacement is established.'
        next_step='Inspect the original client ID '+b['original_client_order_id']+' through a separately verified read-only reconciliation path. No lookup has been made. Do not retry using this or a replacement ID, or tell the owner the order filled or was rejected.'
    elif tag=='refused' and sent is False and gate=='refuse' and calls==0:
        nonplacement=True;why='The local paper gate refused this command before the transport was invoked. No placement was made by this invocation; this is not a venue rejection.';next_step='Keep the local gate decision with the command. No automatic retry, cancellation, owner message or release.'
    elif tag=='held' and sent is False and gate=='hold' and calls==0:
        nonplacement=True;why='The local paper gate held this command for review before transport. It is not a filled order or a venue rejection.';next_step='Keep the decision pending for its existing human review. Do not retry or infer cash release.'
    elif tag=='filled' and sent is True and gate=='allow' and calls==1 and isinstance(n.get('order_id'),str) and n['order_id'] and type(n.get('quantity'))==int and n['quantity']>0 and type(n.get('price')) in (int,float) and math.isfinite(n['price']):
        placement=True;simulated_fill=True;why='The in-memory fixture receiver returned a paper fill receipt. No trading venue, live account or cash movement was observed.';next_step='Retain the paper receipt. This fixture cannot establish real-world placement, settlement or available cash.'
    else:return unavailable('unsupported_or_contradictory_status')
    fact={'subject':b['case'],'scope':b['scope'],'source_kind':'native_paper_submission_mapper','known_at':'offline capture of this call','effective_at':'no economic effective time asserted',
          'unit':'paper call result','status':'observed','evidence_receipts':[trusted_row_sha256],
          'claim_limit':'Only the pinned local test invocation and explicitly mocked receiver; no live venue, settlement, later history or spend permission.',
          'values':{'native_status':tag,'native_submitted':sent,'placement_proved_in_fixture':placement,'nonplacement_proved_for_this_call':nonplacement,'simulated_fill_receipt':simulated_fill}}
    return {'status':tag,'statement':why,'next':next_step,'original_client_order_id':b['original_client_order_id'],'requested_client_order_id':b['requested_client_order_id'],'request_fingerprint':b['request_fingerprint'],
            'placement_proved':placement,'nonplacement_proved':nonplacement,'cash_release':'not_determined','external_lookup_performed':False,'retry_performed':False,'permission':False,'checked_vs_advisory':combine(fact,expected_fact_sha256=receipt_digest(fact))}
 except (KeyError,TypeError,ValueError,AttributeError,OverflowError):return unavailable('malformed_observation')
def all_views():
 p=(D/'captured.json').read_bytes()
 if h(p)!=FILE_PIN:raise ValueError('unregistered fixture capture')
 for e in json.loads(p):
    # FILE_PIN is the independent artifact boundary here. A real caller must supply its own trusted ticket and event hash.
    yield view(e,trusted_row_sha256=h(canon(e)),registered_command=e['call_binding'])
if __name__=='__main__':print(json.dumps(list(all_views()),indent=2,sort_keys=True,ensure_ascii=False))
