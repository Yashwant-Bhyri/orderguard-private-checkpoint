"""Read-only local operating examples. Actual preexisting traces + unrelated synthetic filing examples."""
import json
from pathlib import Path
from handback import compile_handback,sha,canon
D=Path(__file__).resolve().parent;L=D.parent
SOURCES={
 'runtime':('obligation_probe_v1/gpu_zero/driver_result.json','46b6d5a5bc0c17761e2897fa80adb986f09b3afd67d2b22094b4b11d1b03c255'),
 'inventory':('authority_math_adapter/coverage_examples.jsonl','b5a8b30d474cabee92c2ff9f4a624c7c318b9658e7eaf32f23d781cb1a730235'),
 'advisory':('authority_math_adapter/checked_vs_advisory.jsonl','753b8bb073a4c3900f8c23b0a62cd3b798ee3eaeca80d3b1b66ceb8052faeae2')}
def real(name):
    rel,pin=SOURCES[name];b=(L/rel).read_bytes()
    if sha(b)!=pin:raise ValueError('unadmitted_demo_receipt')
    return [json.loads(i) for i in b.splitlines()],pin
def run_event(e):return compile_handback(e,trusted_event_sha256=sha(canon(e)),authorized_scope=e['scope'],known_at=e['known_at'],effective_at=e['effective_at'])
def events():
    rows,pin=real('runtime');r=rows[0]
    assert r['zero_model_calls'] and not r['checkpoint_mounted'] and r['torch_cuda_available'] is False
    yield 'actual_runtime_unavailable',dict(case='isolated review runtime readiness',scope='lab operations',subject='isolated paper reviewer',known_at='diagnostic receipt observation',effective_at='not a business event',source_kind='runtime_observation',observation_sha256=pin,issues=[{'kind':'runtime_unavailable','model_ran':False,'observed_cuda_init_code':r['driver_diagnostic']['driver_api']['cuInit_rc']}])
    rows,pin=real('inventory');z=next(x for x in rows if x['demo']=='03-equal-count-wrong-scope-same-id-and-quantity')['view'];f=z['checked'];assert f['status']=='unavailable' and f['values']=={} and f['reason']=='inadmissible_posting'
    yield 'actual_wrong_room_inventory',dict(case='paper archive inventory evidence',scope=f['scope'],subject=f['subject'],known_at=f['known_at'],effective_at=f['effective_at'],source_kind='inventory_coverage',observation_sha256=pin,issues=[{'kind':'admission_refused','profile':'inventory_membership'}])
    rows,pin=real('advisory')
    for r in rows:
        f=r['checked'];a=r['advisory'];assert f['status']=='observed' and a['status']=='disputed_manual_review';v=f['values'];issues=[{'kind':'advisory_disputed','contradictions':a['issues']}]
        if v['after']<v['minimum']:issues.insert(0,{'kind':'binding_constraint_breached','quantity':v['after'],'limit':v['minimum'],'unit':f['unit']})
        yield 'actual_disputed_paper_review_'+str(v['minimum']),dict(case=f['subject'],scope=f['scope'],subject='proposed asset exchange under current rule',known_at=f['known_at'],effective_at=f['effective_at'],source_kind='checked_advisory',observation_sha256=pin,issues=issues)
    # Independent dev example. No references to unseen finance/obligation test worlds.
    note=b'Fictional archive development witness: intake submitted, receiving desk identity and clerk delegation unconfirmed.'
    e=dict(case='ARCH-17',scope='Town archive/publications desk',subject='clerk filing a collection handoff',known_at='2024-06-04T12:00:00Z',effective_at='2024-06-04T12:00:00Z',source_kind='trusted_development_fact_review',observation_sha256=sha(note),issues=[{'kind':'missing_fact','profile':'named_handoff'},{'kind':'authority_unproven','profile':'delegated_operation'}])
    yield 'fictional_unproven_filing_and_delegation',e
    note=b'Fictional enrolled development statement: this one disposal choice is reserved to the archive director.'
    yield 'fictional_explicitly_reserved_disposal',{**e,'case':'ARCH-28','subject':'one reserved archive disposal choice','source_kind':'verified_reserved_choice','observation_sha256':sha(note),'issues':[{'kind':'explicit_owner_choice','owner_choice_attested':True,'source_ref':sha(note)}]}
if __name__=='__main__':
    print(json.dumps([{ 'scenario':name,'handback':run_event(e)} for name,e in events()],indent=2,ensure_ascii=False,sort_keys=True))
