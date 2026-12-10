"""Non-author public synthetic route acceptance. Inputs and oracle are independent of the ranker."""
import argparse, copy, hashlib, importlib, json, sqlite3, subprocess, sys, tempfile
from pathlib import Path
NORTH={'tenant':'fictional-archive','book':'north','generation':'g1'}
EX1='資料: cartons require a linen cover.'
EX2='資料: cartons require two linen covers.'
ROOT='The handoff review follows the enrolled material clause.'
OTHER='Fictional independent sibling: 91 envelopes.'
Q='red folio workflow handoff'
def demand(x,msg):
    if not x: raise AssertionError(msg)
def sha(b):return hashlib.sha256(b).hexdigest()
def raw(o):return json.dumps(o,sort_keys=True,separators=(',',':'),ensure_ascii=False,allow_nan=False).encode()
def match(p,scope,seq,basis,*,tick=46):
    demand(p['status']=='RESOLVED' and p['authorizes_action'] is False,'not non-authoritative resolved proof')
    demand(p['cut']['scope']==scope and p['cut']['committed_seq']==seq and p['cut']['effective_tick']==tick,'cut mismatch')
    actual=p['required'];demand(len(actual)==len(basis),'lost or additional prerequisite')
    by={row['claim_key']:row for row in actual}
    demand(set(by)==set(basis),'foreign or incomplete prerequisite')
    for key,(index,txt) in basis.items():
        b=txt.encode(); r=by[key]
        demand((r['seq'],r['claim_key'],r['quote'],r['start'],r['end'],r['source_sha256'])
                ==(index,key,txt,0,len(b),sha(b)), 'wrong original occurrence or material bytes')
def withheld(p):
    demand(p['status'] in ('REQUIRED_UNAVAILABLE','REQUIRED_OVER_BUDGET') and p['authorizes_action'] is False and
           p['required']==[] and p['optional']==[] and 'receipt_sha256' not in p, 'partial or falsely supported basis')
def verify(candidate,pin):
    get=subprocess.run(['git','-C',str(candidate),'rev-parse','HEAD'],capture_output=True,check=True,text=True)
    path='research/decision_memory_routes/routes.py'
    staged=subprocess.run(['git','-C',str(candidate),'show',pin+':'+path],capture_output=True,check=True)
    demand(get.stdout.strip()==pin and staged.stdout==(candidate/path).read_bytes(), 'candidate not at supplied code pin')
    sys.path.insert(0,str((candidate/path).parent)); api=importlib.import_module('routes')
    with tempfile.TemporaryDirectory() as t:
        db=Path(t)/'review.sqlite'; a=api.Scope(**NORTH); sb=dict(NORTH,book='south');b=api.Scope(**sb)
        with api.Store(db) as store:
            def request(scope,roots=('review',),seq=None,budget=16384,query=Q):
                return api.Request(store.capture(scope,46,seq),roots,query,byte_budget=budget,optional_limit=1)
            def add(scope,arrival,key,text,**kw):return store.append(scope,arrival,key,text,**kw)
            # Exact repeated record text before the intended occurrence. No rank term in EX1.
            add(a,'old-copy','unrelated-copy',EX1)                            # 1
            x=add(a,'note-v1','exception',EX1)                                # 2
            r=add(a,'decision-v1','review',ROOT,requires=(x,))                 # 3
            add(a,'control-v1','separate',OTHER)                              # 4
            for i in range(128):
                add(a,f'd{i}',f'r/{i}',f'{Q} priority index item {i}.')       # 5..132
            add(b,'old-copy','unrelated-copy',EX1);y=add(b,'note-v1','exception',EX1)
            add(b,'decision-v1','review',ROOT,requires=(y,))
            before=store.remember(request(a));basis={'review':(3,ROOT),'exception':(2,EX1)}
            match(before,NORTH,132,basis)
            demand(len(before['optional'])==1 and before['optional'][0]['claim_key'].startswith('r/'),'no competing lexical hit selected')
            wrong=copy.deepcopy(before)
            next(i for i in wrong['required'] if i['claim_key']=='exception')['seq']=1
            try: match(wrong,NORTH,132,basis)
            except AssertionError:pass
            else:raise AssertionError('same-text wrong identity was accepted')
            foreign=store.remember(request(b));match(foreign,sb,3,basis)
            demand(store.reopen(a,foreign['receipt_sha256']) is None and store.reopen(b,before['receipt_sha256']) is None,'cross-scope receipt attached')
            try: add(b,'mixed','mixed',ROOT,requires=(x,))
            except ValueError:pass
            else:raise AssertionError('foreign dependency was written')
            demand(store.capture(b,46).committed_seq==3,'scope rejection changed state')
            add(a,'late-room-note','unrelated-late',Q+' label only')           # 133
            match(store.route(request(a)),NORTH,133,basis)                     # optional may differ
            withheld(store.route(request(a,roots=('review','not-enrolled'))))   # absent requested root
            withheld(store.route(request(a,budget=1)))                         # budget does not select parent alone
            x2=add(a,'note-v2','exception',EX2,supersedes=x)                  # 134
            stalled=store.route(request(a));withheld(stalled)                  # prior dependency is no longer active
            match(store.route(request(a,roots=('separate',))),NORTH,134,{'separate':(4,OTHER)})
            add(a,'decision-v2','review',ROOT,supersedes=r,requires=(x2,))     # 135
            repaired=store.remember(request(a));match(repaired,NORTH,135,{'review':(135,ROOT),'exception':(134,EX2)})
        with api.Store(db) as again:
            demand(raw(again.reopen(a,before['receipt_sha256']))==raw(before),'old basis replay drifted')
            demand(raw(again.reopen(a,repaired['receipt_sha256']))==raw(repaired),'new archive replay drifted')
            match(again.route(api.Request(again.capture(a,46,132),('review',),Q)),NORTH,132,basis)
        # Remove source material only in a separate disposable artifact. Keep the original and foreign scope.
        broken=Path(t)/'partial.sqlite'
        with sqlite3.connect(db) as src,sqlite3.connect(broken) as dst:src.backup(dst)
        with sqlite3.connect(broken) as fault:
            curs=fault.execute('UPDATE occurrences SET body=? WHERE arrival_id=? AND seq=?',(b'','note-v2',134))
            demand(curs.rowcount==1,'broken source artifact was not isolated')
        with api.Store(broken) as bad:
            withheld(bad.route(api.Request(bad.capture(a,46),('review',),Q)))
            match(bad.route(api.Request(bad.capture(b,46),('review',),Q)),sb,3,basis)
        return {'scope_entries_at_original':132,'original_enrolled_exception_sequence':2,
                'archived_original_reopens_byte_identically_after_repair_and_restart':True,
                'same_words_other_occurrence_rejected_by_independent_oracle':True,
                'zero_query_overlap_exception_survives_128_lexical_distractors':True,
                'absent_required_root_or_no_space_or_stale_dependency_yields_no_partial':True,
                'damaged_required_source_withholds_target_while_separate_scope_progresses':True,
                'late_unrelated_event_leaves_required_basis_unchanged':True,
                'cross_scope_attach_and_dependency_ref_denied':True,
                'within_source_occurrence_enrollment':'NOT_SUPPORTED_BY_THIS_WHOLE_RECORD_ROUTE',
                'candidate_sha':pin}
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--candidate',type=Path,required=True);p.add_argument('--pin',required=True)
    a=p.parse_args();print(json.dumps(verify(a.candidate.resolve(),a.pin),indent=2))
