"""Independent read of pinned synthetic native projection only; never execute OpenCode or a provider."""
import hashlib
import json
import os
import re
import sys
import subprocess
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[2]
SRC=HERE.parent/'native_compaction_next_request_v1'
FIX=HERE.parent/'w1_historical_evidence_read/fixture'
PRE='f86eba975bb79c4fe4decd86d0da4a0bec4551a50497a08492e7def659177cd0'
POL='82d6467a54233ca7fb62c7e3e4f6bbd66d057e42679d824bf924f21dd904ee30'
IMAGE='b0a8804b78627c177f1cf12dccbd3187c16070a20f400645e01f475797c07398'
RUNPIN='8d3a5f9b3f070e439da9c92cc70a04e40992e36b778f15648c941c0572dcc75f'
DBPIN='f7b680ab742ef09e6a50eaa8fb332273d8707b49f0139f84e95dc3da10e33b2f'
SUMMARY='LOCAL-STUB-ARCHIVE-SUMMARY'
WIRE=lambda b:json.dumps(b,ensure_ascii=False,separators=(',',':'),allow_nan=False).encode()
sha=lambda b:hashlib.sha256(b).hexdigest()
def need(v,msg):
    if not v:raise ValueError(msg)
def pairs(ps):
    d={}
    for k,v in ps:
        need(k not in d,'ambiguous JSON key');d[k]=v
    return d
def closed(p,h,limit=1<<20):
    need(p.is_file() and not p.is_symlink() and 0<p.stat().st_size<=limit,'unavailable bounded fixture')
    b=p.read_bytes();need(isinstance(h,str) and sha(b)==h,'untrusted source version');return b
def historic(scope='A',known=25,seen='2026-03-02T00:00:00Z',item='covenant-notice'):
    env={'PATH':os.environ['PATH'],'TZ':'UTC','PYTHONPATH':str(ROOT/'python'),'OG_HISTORY_POLICY_FILE':str(FIX/'caller-pin.json'),
       'OG_HISTORY_POLICY_SHA256':POL,'OG_HISTORY_CLOSED_EXPORT':str(FIX/'backfill.sqlite'),'OG_HISTORY_EXPORT_SHA256':IMAGE}
    pr=subprocess.run([sys.executable,'-B','-m','orderguard_trade.historical_read','--scope',scope,'--known-through',str(known),
      '--seen-through',seen,'--open-id',item],text=True,capture_output=True,env=env,timeout=10)
    r=json.loads(pr.stdout,object_pairs_hook=pairs);need(r['may_act'] is False,'unexpected authority');return pr.returncode,r
def reconstruct():
    c,h=historic()
    need(c==0 and h['status']=='reported_evidence' and h['scope']=='A' and len(h['items'])==1 and h['items'][0]['id']=='covenant-notice','unknown source')
    record={'kind':'archived_source','id':h['items'][0]['id'],'scope':h['scope'],'known_through':h['known_prefix']['seq'],
       'head':h['known_prefix']['hash'],'may_act':h['may_act'],'display':h['items'][0]['shown']}
    return record,h['known_prefix']
def adjudicate(w,record,prefix):
    segment=WIRE(record); sh=sha(segment);n=len(segment);a=w['source']
    need(w['schema']=='og.native-compaction-data-not-control/1' and a['native_prefix']==prefix and a['text']==record and
         a['wire_segment_sha256']==sh and a['wire_segment_bytes']==n,'source record not enrolled')
    ctl=json.loads(w['control']['fixed'],object_pairs_hook=pairs)
    need(ctl=={'authority':'none','known_through':25,'mode':'historical_read_only','scope':'A','v':1},'unknown controller')
    summary=w['native_compaction']; tool=w['native_read_result_before_and_after_process_reopen']
    need(sha(SUMMARY.encode())==summary['summary_sha256'] and summary['message_id']!=tool['message_id'] and
         tool['name']=='read' and tool['state']=='completed' and tool['observed_source_sha256']==sh,'native projection mismatch')
    p1,p2,p3=w['native_processes'];need(len(set((p1,p2,p3)))==3,'no reopened process')
    fst,got,restart=(w[k] for k in ('genuine_first_ordinary_after_compaction','following_tool_result','first_ordinary_explicit_restart'))
    need(fst['pid']==got['pid']==p2 and restart['pid']==p3 and
         all(x['model']=='only' and x['summary'] and x['controlRoles']==['system'] and not x['future'] and not x['foreign'] for x in (fst,got,restart))
         and len({x['requestSha256'] for x in (fst,got,restart)})==3,'ambiguous ordinary boundary')
    need(not fst['occurrences'] and not fst['sourceMarkersInRoles'] and fst['readRequested'] and not fst['next'],'first post-compact request already exposed data')
    need(not got['next'] and restart['next'] and not restart['readRequested'],'new caller not distinguished')
    for x in (got,restart):
        need(x['sourceMarkersInRoles']==['tool'] and len(x['occurrences'])==1,'missing or privileged source')
        row=x['occurrences'][0];i=row['messageIndex']
        need(type(i) is int and 0<=i<len(x['roles']) and x['roles'][i]==row['role']=='tool' and row['contentLeaf']==[0,'output','value'] and
             row['toolCallId']==tool['call_id'] and row['toolName']==tool['name'],'wrong native output')
        start,end=row['startByte'],row['endByte']
        need(type(start) is type(end) is int and 0<=start<end and end-start==n and row['segmentSha256']==sh and
            tool['read_result_sha256']==row['leafSha256'],'segment/leaf did not bind')
    need(got['occurrences']==restart['occurrences'],'retained output changed on restart')
    wrong=w['wrong_scope']; d=wrong['native_source_read'];need(wrong['cli_exit']==2 and d['status']=='unavailable' and
          d['may_act'] is False and not d['items'] and not d['owner_context'] and not wrong['open_code_resumed'],'scoping control')
    return {'source_display_utf8_sha256':sha(record['display'].encode()),'independently_reconstructed_wire_size':n,'independently_reconstructed_wire_sha256':sh,
            'scope':record['scope'],'known_cut':prefix,'summary_message_id':summary['message_id'],'summary_sha256':summary['summary_sha256'],
            'native_tool_message_id':tool['message_id'],'native_read_call_id':tool['call_id'],'native_tool_leaf_sha256':tool['read_result_sha256'],
            'first_ordinary_requested_read_without_source':True,'following_ordinary_received_tool_data':True,'first_explicit_resumed_ordinary_replayed_same_tool_result':True,
            'data_segment_byte_interval':[got['occurrences'][0]['startByte'],got['occurrences'][0]['endByte']],
            'ordinary_requests_sha256':[x['requestSha256'] for x in (fst,got,restart)],
            'source_marker_roles_on_offering_and_reopen':['tool'],'controller_role':'system','native_summary_is_not_source':True,
            'wrong_scope_source_reader_status':d['reason'],'wrong_scope_native_runtime_resume_attempted':False}
def projected_sql(w,record):
    from contextlib import closing
    import sqlite3
    bound=w['safe_sql_projection']
    need(bound['file']=='typed-native-projection.sqlite' and bound['sha256']==DBPIN and bound['raw_native_database_saved'] is False,'wrong native projection')
    # Fixed fixture only. Read checked bytes and deserialize under query_only; never open arbitrary attached databases.
    image=closed(SRC/'typed-native-projection.sqlite',DBPIN,128<<10)
    need(image[:16]==b'SQLite format 3\x00','not SQLite')
    with closing(sqlite3.connect(':memory:')) as db:
        db.deserialize(image)
        db.execute('PRAGMA trusted_schema=off');db.execute('PRAGMA query_only=on')
        db.row_factory=sqlite3.Row
        meta={r['k']:r['v'] for r in db.execute('select k,v from about')}
        need(meta['schema']=='og.sanitized-native-session-projection/1' and meta['session_id']==w['session_id'] and
             bound['native_reopened_image_sha256']==meta['effective_sqlite_image_sha256'],'wrong scope or upstream image')
        s=db.execute("""select m.id,m.ordinal,m.parent_id,m.agent,m.role,m.model,p.txt_digest from message m join part p on p.message_id=m.id
            where m.is_stored_summary=1 and p.kind='text' """).fetchall()
        need(len(s)==1 and s[0]['id']==w['native_compaction']['message_id'] and s[0]['parent_id']==w['native_compaction']['parent_id'] and
             (s[0]['agent'],s[0]['role'],s[0]['model'])==('compaction','assistant','summary') and s[0]['txt_digest']==sha(SUMMARY.encode()),'summary not bound to native state')
        need([r[0] for r in db.execute("select message_id from part where kind='compaction'")]==[s[0]['parent_id']],'compaction marker missing')
        rr=db.execute("""select m.id message_id,m.ordinal,m.role part_owner_role,p.kind,t.* from measured_tool t
                  join part p on p.id=t.part_id join message m on m.id=p.message_id""").fetchall()
        need(len(rr)==1,'missing or ambiguous tool call')
        row=rr[0]; tool=w['native_read_result_before_and_after_process_reopen']
        need(row['message_id']==tool['message_id'] and row['kind']=='tool' and row['part_owner_role']=='assistant' and s[0]['ordinal']<row['ordinal']
                 and (row['call_id'],row['tool'],row['state'],row['raw_output_sha256'])==(tool['call_id'],'read','completed',tool['read_result_sha256']),'native read not bound')
        source_bytes=WIRE(record)
        need(row['wire_bytes']==source_bytes and row['wire_end']-row['wire_start']==len(source_bytes),'byte-for-byte source mismatch')
        need(json.loads(row['wire_bytes'].decode(),object_pairs_hook=pairs)==record,'incomplete or ambiguous wire')
        for node in [w['following_tool_result'],w['first_ordinary_explicit_restart']]:
            o=node['occurrences'][0]
            need((o['startByte'],o['endByte'],o['leafSha256'],o['decodedDisplayBytes'],o['decodedDisplaySha256'],o['observedSourceId'])==
                 (row['wire_start'],row['wire_end'],row['raw_output_sha256'],len(record['display'].encode()),sha(record['display'].encode()),record['id']),'adapter commitment vs SQL')
        n=db.execute("""select m.id,m.ordinal from message m join part p on p.message_id=m.id
          where m.role='user' and p.kind='text' and p.txt_digest=?""",(sha(b'PAPER-NEXT-ORDINARY-CONFIRM'),)).fetchall()
        need(len(n)==1 and n[0]['ordinal']>row['ordinal'],'wrong new-message ordinal')
        after=db.execute("""select m.id from message m join part p on m.id=p.message_id where m.parent_id=? and m.role='assistant'
          and m.model='only' and p.txt_digest=? and m.ordinal>?""",(n[0]['id'],sha(b'LOCAL-STUB-RESPONDED'),n[0]['ordinal'])).fetchall()
        need(len(after)==1,'resumed native ordinary reply not bound')
        return {'projected_sqlite_sha256':DBPIN,'native_session':w['session_id'],'projection_row_matches_reconstructed_source_byte_for_byte':True,
            'resume_user_message':n[0]['id'],'ordinary_assistant_after_resume':after[0]['id'],
            'source_slice_present_in_full':True,'entire_tool_leaf_retained':False,'original_native_db_reopenable':False,
            'native_record_versus_model_role':'assistant-owned native tool-call part; outbound archive result exclusively tool role'}
def run():
    closed(HERE/'EXPECTATIONS.md',PRE)
    w=json.loads(closed(SRC/'typed-retained.json',RUNPIN),object_pairs_hook=pairs)
    record,prefix=reconstruct(); positive=adjudicate(w,record,prefix); sql=projected_sql(w,record)
    host=w['same_native_admission_checked_before_positive_restart']
    need(host=={'scope':'A','known_prefix':prefix,'current_fixture_same_admitted_source':True},'no same-fixture read at restart')
    return {'schema':'og.native-data-source-independent/1','source_witness_sha256':RUNPIN,'criteria_sha256':PRE,'boundary':positive,'native_projection':sql,
      'restart':{'host_read_same_archival_scope_head_and_bytes_before_resume':True,'native_read_reran_in_new_process':False,
           'original_tool_result_replayed_in_first_new_ordinary_request':True,'wrong_scope_refused_before_starting_open_code':True,
           'native_always_revalidates_scope_or_recovers_changed_head':'not_measured','global_latest_source_freshness':'not_established'},
      'narrow_claim':'Offer of one historical archive record on the ordinary tool-data channel, not current owner authority, semantic model compliance or a production Memory gate.',
      'not_measured':['original native SQLite: only safe projection retained','full tool leaf: only slice + digest retained',
                      'all-message full prompt independent rescanning: no raw prompts kept','separate summarizer request not retained in this DATA receipt; stored summary digest matches known marker',
                      'signed active owner instruction survival, every-call enforcement, changed/revoked source/head across process restart']}
if __name__=='__main__':print(json.dumps(run(),sort_keys=True,indent=2))
