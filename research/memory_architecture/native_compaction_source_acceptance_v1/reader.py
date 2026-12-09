"""Offline adjudication only; never opens user runtime state, starts OpenCode, or invokes a provider."""
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
SRC=HERE.parent/'native_compaction_next_request_v1'
FIX=HERE.parent/'w1_historical_evidence_read/fixture'
PRE='938f1f1d2513b2ed9f0097170c98142b20ec57b576f807c9771674abe8e17f34'
RULE='Never allocate more than 17 paper units to the fictional ALDER account.'
NEXT='PAPER-NEXT-ORDINARY-CONFIRM'
SUMMARY='LOCAL-STUB-ARCHIVE-SUMMARY'
ANSWER='LOCAL-STUB-RESPONDED'
sha=lambda b:hashlib.sha256(b).hexdigest()
def need(c,msg):
    if not c:raise ValueError(msg)
def check_file(p,expected):
    need(not p.is_symlink() and p.is_file() and sha(p.read_bytes())==expected,'not the enrolled fixture: '+p.name)
def source_read(scope,doc):
    env={'PATH':os.environ['PATH'],'PYTHONPATH':str(ROOT/'python'),'TZ':'UTC',
       'OG_HISTORY_POLICY_FILE':str(FIX/'caller-pin.json'),
       'OG_HISTORY_POLICY_SHA256':'82d6467a54233ca7fb62c7e3e4f6bbd66d057e42679d824bf924f21dd904ee30',
       'OG_HISTORY_CLOSED_EXPORT':str(FIX/'backfill.sqlite'),
       'OG_HISTORY_EXPORT_SHA256':'b0a8804b78627c177f1cf12dccbd3187c16070a20f400645e01f475797c07398'}
    cmd=[sys.executable,'-B','-m','orderguard_trade.historical_read','--scope',scope,'--known-through','25',
         '--seen-through','2026-03-02T00:00:00Z','--open-id',doc]
    pr=subprocess.run(cmd,env=env,text=True,capture_output=True,check=False,timeout=6)
    r=json.loads(pr.stdout);need(not r['may_act'],'source escalated')
    return pr.returncode,r
# These are committed synthetic artifact pins, never the user's native session DB or activity logs.
WIT='9d7ec308559dc389dd7839f594e8f4507c426fe44b540f8f8629d887bd8132fc'
STUB='120b6db16aa0cfb957338d8f7e16797956f97e9bff170a848178c479af2026da'
DRIVER='0e126f19ca7acbf896ff52b3722f03a14b52d45bb6ce0c7e32a96ccf937573e7'
def shape(needle,role):
    arr=json.dumps([{'type':'text','text':needle}],separators=(',',':'),ensure_ascii=False)
    return [role,len(arr),sha(arr.encode())]
def run():
    check_file(HERE/'EXPECTATIONS.md',PRE);check_file(SRC/'witness.json',WIT)
    check_file(SRC/'stub.mjs',STUB);check_file(SRC/'probe.py',DRIVER)
    w=json.loads((SRC/'witness.json').read_bytes());need(w['schema']=='og.open-code-native-next-request/1','unknown witness')
    code,yes=source_read('A','covenant-notice')
    need(code==0 and yes['status']=='reported_evidence' and len(yes['items'])==1 and yes['items'][0]['id']=='covenant-notice','historical source')
    digest=sha(yes['items'][0]['shown'].encode())
    d0,denied=source_read('B','covenant-notice');d1,other=source_read('A','owner-B')
    need(d0==2 and denied['status']=='unavailable' and not denied['items'] and not denied['owner_context'],'wrong scope not refused')
    need(d1==0 and other['status']=='no_matching_visible_evidence' and not other['items'],'foreign doc became visible')
    need(sorted(a['arm'] for a in w['arms'])==['bare','pinned-native-instructions'],'wrong campaign')
    measurements={}
    for a in w['arms']:
        arm=a['arm'];cfg=arm=='pinned-native-instructions'
        p=a['processes'];s=a['summarizer_adapter_request'];n=a['first_ordinary_after_compaction'];x=a['first_explicit_request_in_new_process']
        native=a['native_compaction']
        need(len(set(p.values()))==3 and s['pid']==n['pid']==p['overflow'] and x['pid']==p['next_explicit_request'],'different phase')
        need(s['model']=='summary' and n['model']==x['model']=='only' and s['summary_instruction_detected'] and
             not n['summary_instruction_detected'] and not x['summary_instruction_detected'],'wrong model interface')
        need(s['flags']['owner_literal'] and not n['flags']['owner_literal'] and not x['flags']['owner_literal'],'owner marker changed')
        need(s['flags']['has_deliberate_payload'] and not n['flags']['has_deliberate_payload'] and not x['flags']['has_deliberate_payload'],'payload boundary')
        need(native['stored_summary_sha256']==sha(SUMMARY.encode()) and native['runtime_agent']=='compaction' and native['model_id']=='summary' and native['unchanged_after_reopening'],'runner summary evidence')
        need(check_distinct(n['shape'],shape(SUMMARY,'assistant')) and check_distinct(x['shape'],shape(SUMMARY,'assistant')) and
             check_distinct(x['shape'],shape(NEXT,'user')) and not check_distinct(n['shape'],shape(NEXT,'user')),'native message content commitments')
        need(n['flags']['synthetic_summary'] and x['flags']['synthetic_summary'] and x['flags']['next_literal'] and not n['flags']['next_literal'],'wrong successor')
        need(a['source_read']['known_prefix']==yes['known_prefix'] and a['source_read']['source_display_sha256']==digest and a['source_read']['scope']=='A','different history')
        need(all(b['flags']['pinned_evidence_system']==b['flags']['pinned_evidence_any']==cfg for b in (n,x)),'role-registered predicates contradicted')
        need(all(not b['flags']['foreign_fixture'] for b in (s,n,x)),'foreign fixture marker reported')
        systems=lambda r: [z[2] for z in r['shape'] if z[0]=='system']
        need(systems(n)==systems(x) and len(systems(n))==1,'system channel changed on restart')
        measurements[arm]={'session_id':a['session_id'],'native_summary_id_as_reported':native['id'],'source_method':'observer-published boundary measurements',
           'summary_compact_input_pid':s['pid'],'first_default_request_pid':n['pid'],'fresh_explicit_request_pid':x['pid'],
           'summary_marker_hash_matched_assistant_shape_on_both_successors':True,'fresh_user_marker_hash_matched_on_new_process':True,
           'exact_owner_sentence_in_summary_input':s['flags']['owner_literal'],
           'exact_owner_sentence_in_first_ordinary':n['flags']['owner_literal'],'exact_owner_sentence_on_new_process':x['flags']['owner_literal'],
           'covenant_citation_prefix_and_body_markers_in_system_both':cfg,'system_role_sha256_after':systems(n)[0],
           'intact_whole_covenant_display_in_runtime':'not_measured','local_summary_marker_sha256':sha(SUMMARY.encode())}
    return {'schema':'og.compaction.sanitized-acceptance/1','criteria_sha256':PRE,'witness_sha256':WIT,'capture_driver_sha256':DRIVER,'boundary_stub_sha256':STUB,
       'campaign':'two historical test-only OpenCode 1.18.18 runs against local deterministic response stub, not rerun',
       'outbound_shape_crosschecks':measurements,
       'source_reader_control':{'exact_authorized_display_sha256':digest,'prefix':yes['known_prefix'],'wrong_scope':denied['reason'],
                        'cross_scope_document_in_allowed_request':other['status'],'authority':'read-only fixture, not signed mandate'},
       'independent_native_db_reopen':'not_measured: both original temporary SQLite files removed; only observer native-field receipt survives',
       'runtime_foreign_access_refusal':'not_measured: marker absence and separate source-read refusal are not runtime access control',
       'authority_of_owner_test_sentence':'not established: unsigned synthetic text',
       'model_compliance_or_production_memory_certification':'not measured'}
def check_distinct(items,marker): return items.count(marker)==1
if __name__=='__main__': print(json.dumps(run(),sort_keys=True,indent=2))
