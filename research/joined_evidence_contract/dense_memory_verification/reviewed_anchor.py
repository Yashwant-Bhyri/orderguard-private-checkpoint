"""Independent #14 public-fixture oracle; expected values do not come from producer outputs."""
import argparse,copy,hashlib,json,os,subprocess,sys,tempfile
from pathlib import Path
SCOPE='fictional/joined-evidence/shared-dependency'
PIN='4a12292014385e37aa3d8d4552a2d82685e38f8e'
# Transcribed from source declarations/review table, not by asking the implementation for its expected state.
SOURCES={
 'a1':('claim/a','Fictional A interpretation: 25 cartons.'),
 'a2':('claim/a','Fictional A interpretation: 15 cartons.'),
 'b1':('claim/b','Fictional B interpretation: 25 cartons.'),
 'b2':('claim/b','Fictional B interpretation: 15 cartons.'),
 'd1':('claim/shared','Fictional shared policy: 25 cartons.'),
 'd2':('claim/shared','Fictional shared policy: 15 cartons.'),
 's1':('claim/sibling','Fictional independent sibling: 91 envelopes.')}
TABLE={
 'original':(5,{'claim/a':('a1','d1'),'claim/b':('b1','d1'),'claim/sibling':('s1',)}),
 'lag':(7,{'claim/a':'UNAVAILABLE','claim/b':'UNAVAILABLE','claim/sibling':'UNAVAILABLE'}),
 'a_corrected':(7,{'claim/a':('a2','d2'),'claim/b':'CONTRADICTED','claim/sibling':('s1',)}),
 'both_corrected':(8,{'claim/a':('a2','d2'),'claim/b':('b2','d2'),'claim/sibling':('s1',)}),
 'missing_dependency':(8,{'claim/a':'UNAVAILABLE','claim/b':'UNAVAILABLE','claim/sibling':('s1',)})}
def sha(b): return hashlib.sha256(b).hexdigest()
def demand(x):
    if not x:raise ValueError('unexpected fixture outcome or occurrence')
def expected(revision):
    key,words=SOURCES[revision]
    q=words.encode()
    body=('校訂 — '+words+'\nExact reviewed occurrence: '+words+'\n').encode()
    lower=body.rindex(q);demand(lower!=body.index(q))
    return dict(key=key,revision=revision,source_id='fixture/shared/'+revision,source_sha256=sha(body),
                start=lower,end=lower+len(q),quote=words,span_sha256=sha(q))
def check(phase,claim,p):
    cut,targets=TABLE[phase]; want=targets[claim]
    d=sorted((claim,'claim/shared')) if claim!='claim/sibling' else [claim]
    demand(p['schema']=='orderguard.joined-evidence/v1' and p['authorizes_action'] is False)
    demand(p['request']==dict(scope=SCOPE,claim_key=claim,valid_at=46,known_cut=cut,required_keys=d))
    if isinstance(want,str): demand(p['status']==want and p['spans']==[])
    else: demand(p['status']=='RESOLVED' and p['spans']==[expected(r) for r in want])
def rejects(phase,claim,p):
    try:check(phase,claim,p)
    except ValueError:return
    raise AssertionError('deliberate wrong output passed the independent oracle')
def run(repo):
    # This import is used solely to observe actual v1 bytes produced in fresh MCP subprocesses.
    # No fixture-generated expected status, span, hashes, or source maps supplied here are inputs to check().
    sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
    import multi_root_fixture as actual
    actual.check_repo(repo)
    with tempfile.TemporaryDirectory() as t:
        cases={};pids=set();counterexamples=[]
        for stage,claim,packet,_request,_sources,status,receipt in actual._phase_data(Path(t).resolve(),repo):
            demand((stage,claim) not in cases);demand(receipt['child_pid'] not in pids);pids.add(receipt['child_pid'])
            check(stage,claim,packet);cases[stage,claim]=packet
        demand(set(cases)=={(s,k) for s,(_,targets) in TABLE.items() for k in targets})
        base=cases['both_corrected','claim/a']
        changed=copy.deepcopy(base);span=changed['spans'][1];lo=len('校訂 — '.encode());span.update(start=lo,end=lo+len(span['quote'].encode()))
        rejects('both_corrected','claim/a',changed);counterexamples.append('same_source_same_words_wrong_occurrence')
        changed=copy.deepcopy(base);changed['request']['scope']='fictional/foreign';rejects('both_corrected','claim/a',changed);counterexamples.append('wrong_scope')
        changed=copy.deepcopy(base);changed['spans'].pop();rejects('both_corrected','claim/a',changed);counterexamples.append('missing_required_shared_clause')
        rejects('lag','claim/a',cases['original','claim/a']);counterexamples.append('old_proof_reused_during_publication_lag')
        return {'fresh_mcp_checks':len(pids),'phase_root_pairs':len(cases),'oracle_mutants_rejected':counterexamples,
                'missing_source_withholds_affected_roots_only_when_published':True,
                'baseline_only':'No dense-ranker, model delivery, or ownership authentication was evaluated.'}
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--memory-repo',type=Path,required=True);a=p.parse_args()
    print(json.dumps(run(a.memory_repo.resolve()),indent=2))
