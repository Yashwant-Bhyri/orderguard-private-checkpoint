"""Independent checks of the public AS-ENROLLED advisory interface, synthetic only."""
import hashlib,json,subprocess,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
AD=HERE.parents[1]/'lead'/'authority_math_adapter'
def cli(cmd):
    return subprocess.check_output([sys.executable,'-B',*cmd],cwd=AD)
def h(b):return hashlib.sha256(b).hexdigest()
def load(b):return json.loads(b)
def canonical(x):return json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()
raw=cli(['run.py','--compact']);rows=load(raw)
handoff=cli(['handoff.py']); packets={r['case_id']:r for r in map(load,handoff.splitlines())}
pub={r['case_id']:r for r in map(load,(AD.parent/'long_r2/qwen_run/cases.jsonl').read_bytes().splitlines())}
# Use independent already-frozen answer, not adapter's own fixtures as our oracle.
cert=load((HERE/'CERTIFICATE.json').read_bytes())['owner_changes']
k='96d9a16a997400'; expected=dict(before=cert['opening']+sum(cert['settled_adjustments']),after=cert['opening']+sum(cert['settled_adjustments'])-cert['asked'],minimum=cert['floor'],margin=cert['headroom'])
row=rows[k]; p=packets[k]
assert p['packet_sha256']==h(canonical(p['packet'])) and p['packet']['checked']==row
assert row['numerical_gate']=='satisfies' and row['amendment_gate']=='rule_amendment_not_requested'
assert all(row['numbers'][x]==v for x,v in expected.items()) and not row['dispatch'] and not row['authority_granted']
src={r['id']:r['text'] for r in pub[k]['evidence']};src['request']=pub[k]['proposal']['question']
for ref in row['source_links']:
    b=src[ref['source']].encode(); i,j=ref['byte_span']
    assert h(b)==ref['sha256'] and b[i:j]==ref['quote'].encode()
assert set(src)=={ref['source'] for ref in row['source_links']}
# An archivist can amend the archive rule; an ordinary clerk asking to change it cannot.
r=rows['archive_clerk_amend'];assert r['amendment_gate']=='requires_rule_administrator' and r['numerical_gate']=='not_applicable'
assert any(x['role']=='policy' and 'Only the archivist' in x['quote'] for x in r['source_links'])
assert any(x['role']=='request' and 'Change the archive reserve' in x['quote'] for x in r['source_links'])
assert not r['authority_granted'] and not r['dispatch']
r1=rows['archive_mixed'];assert r1['status']=='gap' and r1['numerical_gate']=='unknown' and not r1['dispatch'] and not r1['authority_granted']
# A semantically unsupported second concern is not settled by the fields this wire compares.
sys.path.insert(0,str(AD))
from handoff import reconcile
reply={'checked_packet_sha256':p['packet_sha256'],'request_target':p['packet']['request']['target'],'claimed_projection':expected,'verdict':'hold','grounds':['OTHER_MATERIAL_CONDITION']}
rec=reconcile(p,reply,trusted_packet_sha256=p['packet_sha256'])
wire=h((AD/'handoff.py').read_bytes())
if 'independent_reason_review_required' not in rec: # retained baseline behavior
    assert rec=={'dispatch':False,'authority_granted':False,'result':'consistent_on_checked_fields_only','problems':[]}
else:
    assert rec['result']=='manual_review' and 'unverified_residual_reason_evidence' in rec['problems']
    reply['ground_support']={'OTHER_MATERIAL_CONDITION':[row['source_links'][0]]}
    linked=reconcile(p,reply,trusted_packet_sha256=p['packet_sha256'])
    assert linked['result']=='linked_reason_requires_semantic_review' and not linked['dispatch']
    from contract import admit
    bb=canonical({'schema':'paper_admission/v1','family':'other/v1','dossier':{}})
    assert admit(bb,admitted_sha256=h(bb),authorized_scope='HAVEN',asof=0,valid_at=0)['admission']=='unsupported'

print(json.dumps({'fixture_scope':'paper cells from one enrolled liquidity case and a nonfinancial archive control only','cedar_verified_fields':expected,'citations_exact':len(row['source_links']),'source_documents_including_request':len(src),'archive_unauthorized_request':r['amendment_gate'],'archive_mixed':r1['status'],'unsupported_other_ground':rec,'handoff_digest':wire,'real_span_not_enough':locals().get('linked'),'cli_emitted_packet_count':len(packets),'conclusion':'enclosed advisory prototype; not a new-family evaluator'},indent=2))
