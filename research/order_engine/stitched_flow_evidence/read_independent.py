"""Map one published independent observer capture to the predeclared receipt. No re-execution.

This observation came from a different invocation than the separate core_refs.py snapshot.
Never merge the two receiver databases, IDs, or stage counts.
"""
import json
from pathlib import Path
from receipt import CONTRACT_PIN, normalize, no_repeat, sha

HERE=Path(__file__).resolve().parent
W=HERE.parent/'paper_same_receiver_acceptance_v1'/'witness.json'
PIN="d9431fbb5ab58678b5fb0cb897a908f622d910e277faf8b190f58ba3afe16170"

def read():
    raw=W.read_bytes()
    if sha(raw)!=PIN or sha((HERE/'CONTRACT.md').read_bytes())!=CONTRACT_PIN:
        raise ValueError("independent source or frozen contract changed; review a new version explicitly")
    w=json.loads(raw,object_pairs_hook=no_repeat)
    if w['schema']!='og.paper-same-receiver-independent/1':raise ValueError("unknown observer interface")
    pre,s,cl,u,h,procs=[w[k] for k in ('pre_handoff','send','closed_physical','unknown','held','processes')]
    scope=pre['physical_mandate_and_custodian_scope_match'] and u['anchor_sha256']==h['anchor_sha256']
    fresh=len(set(procs.values()))==len(procs)==5
    unknown=u['local_paper_status'] is None and u['report_evidence']['receiver_read']=='unavailable'
    held=h['local_paper_status']=='held' and h['report_evidence']['receiver_read']=='returned_order_rows'
    sender_killed=False if "No actual caller process kill" in w['limits'] else None
    fault=s['injected_native_fault']==['native_after_commit_before_reply'] and s['original_receipt'] is None
    obs={'committed_at_entrance':pre['caller_committed_before_receiver_existed'],
         'same_payload':pre['request_equal_to_committed_action'],'scope_matches':scope,
         'original_native_entries':pre['observed_native_proposal_entries'],'send_window_attempts':s['transport_handoffs'],
         'known_native_fault':fault,'sender_killed_before_return':sender_killed,
         'fresh_processes':fresh,'readonly_physical':cl['caller_and_receiver_bytes_unchanged_across_both_reads'],
         'early_disposition':'unknown' if unknown else None,'later_disposition':'scoped_paper_record' if held else None,
         'additional_handoffs_as_reported':w['observed_second_handoffs'],
         'owner_delivery_not_established':u['owner_delivery'] is None and h['owner_delivery'] is None,
         'real_network_denied':w['real_network']=='denied by operating system'}
    def field(status,*keys):return {'status':status,'evidence':['/observations/'+k for k in keys]}
    def checked(condition):return 'pass' if condition else 'fail'
    stages={
      'before_handoff':field(checked(obs['committed_at_entrance'] and obs['same_payload'] and scope),
                             'committed_at_entrance','same_payload','scope_matches'),
      # Exactly one in original send, not an independently metered all-phase count.
      'handoff_count':field('not_measured','original_native_entries','send_window_attempts'),
      'reply_loss_and_exit':field('fail' if sender_killed is False else 'not_measured',
                                  'known_native_fault','sender_killed_before_return'),
      'fresh_exact_lookup':field(checked(fresh and scope and obs['readonly_physical'] and
                                         h['caller_status']==u['caller_status']=='original_anchor_observed'),
                                 'fresh_processes','scope_matches','readonly_physical'),
      'disposition':field(checked(unknown and held and scope),'later_disposition','scope_matches'),
      'no_resend':field('not_measured','additional_handoffs_as_reported','readonly_physical'),
      'no_owner_delivery':field('not_measured','owner_delivery_not_established','real_network_denied')}
    # Bind exactly the independently captured sample, including independent scope/anchor fingerprints.
    # Emit only a new digest, not the IDs, order key or raw report.
    binding=sha(json.dumps([PIN,cl['receiver_sha256'],cl['caller_sha256'],h['anchor_sha256']],separators=(',',':')).encode())
    d={'schema':'og.stitched-observer-facts/v1','scope':'single_closed_paper_run','run_binding_sha256':binding,
       'acceptance_contract_sha256':CONTRACT_PIN,'observations':obs,'stages':stages,'counts':{}}
    r=normalize(d,PIN)
    r['evidence_observations']=obs
    r['stage_notes']={
      'handoff_count':'One measured call in the original send window and one native entrance; no attempt meter spanning recovery.',
      'reply_loss_and_exit':'Receiver fault after commit/before normal reply; sender received typed OutcomeUnconfirmed and exited normally, not a killed caller.',
      'fresh_exact_lookup':'Two distinct fresh recovery processes. With the physical source denied, unknown; with it readable, local HELD.',
      'no_resend':'No additional recorded paper effects; observer reports zero second handoffs, but its interception hook covers only original send.',
      'no_owner_delivery':'No owner delivery observed or established. No whole-run owner-send attempt counter or independently audited local outbox.'}
    return r

if __name__=='__main__':
    print(json.dumps(read(),sort_keys=True,indent=2))
