"""A queued scoped document gap, closed by an independent original, not by number of articles."""
import argparse,copy,hashlib,importlib.util,json,sqlite3,sys,tempfile
from pathlib import Path
D=Path(__file__).resolve().parent;LAB=D.parents[1];C08=LAB/'c08_compiled_evidence';PRIOR=LAB/'c08_source_corrob_read'
def rawhash(b):return hashlib.sha256(b).hexdigest()
def enc(x):return json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()
def digest(x):return rawhash(enc(x))
def require(v,s):
    if not v:raise ValueError(s)
require(rawhash((C08/'compile_read.py').read_bytes())=='7c7969ae82d5a3f771be5459a5947b9db9a64aa338593588fb02288307e2d382','non-enrolled compiler')
sys.path.insert(0,str(C08));from compile_read import compile_read
# A process-private instance of the unmodified handback compiler with one explicit claim-evidence
# vocabulary addition. No other agent's profile table or source file is changed.
p=LAB/'lead/unsupported_handback_v1/handback.py';require(rawhash(p.read_bytes())=='999628ab3b9b6cb45e7fdb9bd95b8708c2df9f9f4ca891fe0ff0e67307bb0968','unsupported handback compiler')
spec=importlib.util.spec_from_file_location('c08_local_handback',p);helper=importlib.util.module_from_spec(spec);spec.loader.exec_module(helper)
helper.PROOF_TYPES['scoped_independent_original']=('registered source-records desk','The independently enrolled camera original cited by the digest, with its registry receipt, matching this room, metric, observation time, value and unit.','A third publisher, another copy of the steward count, a camera digest without the original, or a source for any different claim.')
PINS={'early':'90aee597f4ccf0f10657bf11fcb3ec9f55f469e042d2615d7c820fd86db2a160','later':'00a8a7a69fef81b915645b1b5ed6f2fa0510bcdd9d1af047a93c0e2747e1a8a0'}
REG='fe19ea1516ece946c8650afdaccf81e20ff03166daed9266743cf4222a318061'
CAM='2156fe67672aaed935c9cb61e69ad5a9bdae3acfe74e48d228c1e105471e125e'
def payload(cut):return compile_read(cut,with_spans=True)
def grade(cut,p):
    require(cut in PINS and digest(p)==PINS[cut] and p['prior_enrollment_pin']==REG and not p['rule_evaluated'],'non-enrolled or changed upstream receipt')
    obs=p['typed_observation_evidence'];q=obs['query'];groups=p['root_qualified_input']['sources'];spans=obs['primary_spans']
    require(q['scope']==p['scope'] and sorted('enrolled:'+s['mechanism'] for s in spans)==sorted(groups) and all(s['known_at']<=p['knowledge_cut'] for s in spans),'group or time mismatch')
    return q,spans
def status(label,**details):
    return dict(label=label,real_world_truth='not_adjudicated',other_properties='not_established',authority='not_evaluated',action='none',owner_contact=False,**details)
def opening(p,q,spans):
    gaps=p['unresolved_inputs'];require(len(gaps)==1 and gaps[0].get('missing_root')=='camera' and len(spans)==1,'expected one unresolved original')
    e=dict(case='C08 nursery opening corroboration',scope=p['scope'],subject='independently documented occupied trays at the 09:00 nursery survey',known_at=p['knowledge_cut'],effective_at=q['observed_at'],source_kind='trusted_development_fact_review',observation_sha256=digest(p),issues=[dict(kind='missing_fact',profile='scoped_independent_original')])
    h=helper.compile_handback(e,trusted_event_sha256=digest(e),authorized_scope=e['scope'],known_at=e['known_at'],effective_at=e['effective_at'])
    require(h['state']=='handback_prepared' and len(h['gaps'])==1,'existing compiler refused')
    return status('waiting_for_named_independent_original',query=q,knowledge_cut=p['knowledge_cut'],known_enrolled_primaries=[s['id'] for s in spans],outlet_to_root=p['citing_outlets_by_verified_source_kind'],requested_id=gaps[0]['missing_root'],from_digest=gaps[0]['citation_ref'],request_id=h['gaps'][0]['proof_request_id'],typed_handback=h,reportable_claim=None)
class Station:
    """No remote API or search operation; capability is reading exactly the named fixed paper original."""
    def __init__(self,mode='enrolled'):
        require(mode in {'enrolled','same_steward','absent'},'bad development fixture');self.mode=mode;self.calls=0
    def original(self,id,reg):
        require(self.calls==0 and id=='camera' and reg==REG,'unregistered lookup');self.calls+=1
        if self.mode=='absent':return None
        return (PRIOR/'source'/('camera.txt' if self.mode=='enrolled' else 'manual.txt')).read_bytes()
def run(db,cut,p,station):
    try:q,spans=grade(cut,p)
    except (ValueError,TypeError,KeyError):return {'outcome':status('unsupported_or_changed_input',reportable_claim=None),'requests_created':0,'lookup_calls':0}
    task=digest([REG,'two_enrolled_originals',q]);db.execute('CREATE TABLE IF NOT EXISTS handoff(task TEXT PRIMARY KEY, early TEXT NOT NULL, reserved INTEGER NOT NULL, later TEXT)');db.commit()
    if cut=='early':
        earlier=opening(p,q,spans)
        with db:n=db.execute('INSERT OR IGNORE INTO handoff VALUES(?,?,0,NULL)',(task,enc(earlier).decode())).rowcount
        got=db.execute('SELECT early FROM handoff WHERE task=?',(task,)).fetchone()[0]
        return {'outcome':json.loads(got),'requests_created':n,'lookup_calls':0,'delivery':'new_internal_gap' if n else 'historical_replay'}
    current=db.execute('SELECT early,reserved,later FROM handoff WHERE task=?',(task,)).fetchone()
    if current is None:return {'outcome':status('no_enrolled_open_request',reportable_claim=None),'requests_created':0,'lookup_calls':0}
    early=json.loads(current[0]);request=early['request_id'];id=early['requested_id']
    # The upstream validated graph now registers the *requested* additional source for the same
    # claim; a second unrelated family or a new date/metric may not close this handback.
    candidate=[s for s in spans if s['id']==id]
    require(len(candidate)==1 and len({s['mechanism'] for s in spans})==2 and all(x in {s['id'] for s in spans} for x in early['known_enrolled_primaries']) and early['knowledge_cut']<candidate[0]['known_at']<=p['knowledge_cut'],'wrong change or time')
    with db:win=db.execute('UPDATE handoff SET reserved=1 WHERE task=? AND reserved=0',(task,)).rowcount
    if not win:
        last=db.execute('SELECT later FROM handoff WHERE task=?',(task,)).fetchone()[0]
        return {'outcome':json.loads(last) if last else status('lookup_reserved_result_unknown',request_id=request,reportable_claim=None),'requests_created':0,'lookup_calls':0,'delivery':'replay_no_lookup'}
    c=candidate[0];reason='no_original_returned';support=False
    try:
        b=station.original(id,REG)
        if b is not None:
            require(rawhash(b)==c['body_sha256']==CAM,'different_record_or_body');a,z=c['supporting_bytes'];require(0<=a<z<=len(b) and json.loads(b[a:z])==q,'not_this_claim')
            support=True;reason='requested_primary_body_and_exact_typed_span_match'
    except (ValueError,TypeError,KeyError,OSError,UnicodeError) as ex:reason=str(ex) if isinstance(ex,ValueError) and str(ex) in {'different_record_or_body','not_this_claim'} else 'no_usable_original'
    verdict=status('corroborated_within_this_registry' if support else 'independent_original_not_admitted',request_id=request,knowledge_cut=p['knowledge_cut'],published_original_known_at=c['known_at'],reason=reason,gap_status='specific_gap_closed' if support else 'still_unresolved',reportable_claim=q if support else None,scope_limit='Only support for the specified observation, measured at the earlier time, as known by this later cutoff.',supporting_primaries=[{'id':s['id'],'family':s['mechanism'],'registration_ref':s['registration_ref'],'body_sha256':s['body_sha256'],'byte_span':s['supporting_bytes']} for s in spans] if support else [],attempt_spent=True)
    with db:db.execute('UPDATE handoff SET later=? WHERE task=? AND reserved=1 AND later IS NULL',(enc(verdict).decode(),task))
    return {'outcome':verdict,'requests_created':0,'lookup_calls':station.calls,'delivery':'on_admitted_later_input'}
def demo():
    early=payload('early');later=payload('later');out={}
    for name in ('enrolled','same_steward','absent'):
        with tempfile.TemporaryDirectory() as t:
            db=sqlite3.connect(str(Path(t)/'journal'));rows=[]
            for cut,p in [('early',early),('early',early),('later',later),('later',later),('early',early)]:
                rows.append(run(db,cut,p,Station(name)))
            db.close();out[name]=rows
    return out
if __name__=='__main__':
    c=argparse.ArgumentParser();c.add_argument('--demo',action='store_true');c.add_argument('--cut',choices=('early','later'));c.add_argument('--journal',type=Path);c.add_argument('--delivery',choices=('enrolled','same_steward','absent'),default='enrolled');a=c.parse_args()
    if a.demo and not a.journal and not a.cut:res=demo()
    elif not a.demo and a.journal and a.cut:
        db=sqlite3.connect(a.journal)
        try:res=run(db,a.cut,payload(a.cut),Station(a.delivery))
        finally:db.close()
    else:c.error('specify --demo or --cut and --journal')
    print(json.dumps(res,sort_keys=True,ensure_ascii=False))
