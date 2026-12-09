"""Re-run real CLI queries; check compact behavioral and provenance controls."""
import copy,hashlib,json,pathlib,subprocess,sys
from adapter import candidate_links
HERE=pathlib.Path(__file__).resolve().parent;S=HERE/'samples'
load=lambda path:json.loads(path.read_bytes())
def main():
    cor=load(S/'corpus.json');count=0;out={}
    wanted={'current':('OBSERVED_CANDIDATE',['folio-7']), 'fork':('COMPETING_REFS',['folio-11','folio-7']),
            'wrong-scope':('DEPENDENCY_SCOPE_MISMATCH',[]),'shift-boundary':('VALIDITY_TRANSITION_UNRESOLVED',[]),
            'before-amendment':('OBSERVED_CANDIDATE',['bulletin-0'])}
    for name,(status,expect) in wanted.items():
        query=S/'queries'/(name+'.json');q=load(query)
        raw=subprocess.check_output([sys.executable,'-B',str(HERE/'adapter.py'),str(S/'corpus.json'),str(query)])
        assert raw==(S/'outputs'/(name+'.json')).read_bytes(),name
        r=json.loads(raw);assert (r['status'],[x['occurrence']['source_id'] for x in r['candidate_refs']])==(status,expect)
        assert not r['authorizes_action'] and not r['proves_operative_version'] and r['corpus_completeness']=='NOT_ESTABLISHED'
        for x in r['candidate_refs']:
            oid,bodyhash,lo,hi,spanhash=x['source_span']
            n=next(v for v in cor['nodes'] if v['occurrence']==x['occurrence']);b=n['body_utf8'].encode()
            assert oid==x['occurrence']['source_id'] and hashlib.sha256(b).hexdigest()==bodyhash
            assert hashlib.sha256(b[lo:hi]).hexdigest()==spanhash and b[lo:hi].decode()==x['quote']
            assert q['dependency_occurrence']==x['path_from_dependency'][0] and x['occurrence']==x['path_from_dependency'][-1]
            assert all(ref['scope']==q['scope'] for ref in x['path_from_dependency'])
            assert x['origin_role'] in cor['eligible_origin_roles'][q['scope']]
            count+=1
        out[name]=status
    q=load(S/'queries/current.json');fq=load(S/'queries/fork.json')
    reply=lambda c,req:candidate_links(c,**req)
    wrong_clock=copy.deepcopy(q);wrong_clock['known_cut']['clock']='not-the-ingested-clock'
    assert reply(cor,wrong_clock)['status']=='CLOCK_OR_CUTOFF_UNAVAILABLE'
    limited=copy.deepcopy(fq);limited['max_candidates']=1
    a=reply(cor,limited);assert a['status']=='COMPETING_REFS_EXCEED_BUDGET' and not a['candidate_refs']
    c=copy.deepcopy(cor);node=next(n for n in c['nodes'] if n['occurrence']['scope']==q['scope'] and n['occurrence']['source_id']=='folio-7')
    node['revises']['source_sha256']='0'*64;assert reply(c,q)['status']=='LINEAGE_REFERENCE_MISMATCH'
    c=copy.deepcopy(cor);n=next(n for n in c['nodes'] if n['occurrence']['scope']==q['scope'] and n['occurrence']['source_id']=='folio-7')
    n['body_utf8']+=' changed';assert reply(c,q)['status']=='SOURCE_PROOF_MISMATCH'
    c['nodes'].remove(n);r=reply(c,q)
    assert r['candidate_refs'][0]['occurrence']['source_id']=='bulletin-0' and r['corpus_completeness']=='NOT_ESTABLISHED'
    print(json.dumps({'cli_cases':out,'source_spans_rehashed':count,'controls':['wrong clock','fork over budget','wrong parent digest','changed source','silently missing amendment does not establish completeness']},indent=2))
if __name__=='__main__':main()
