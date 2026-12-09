"""Read exact paper review facts; distinguish a read-only replay lookup from a second submitted assertion."""
import argparse, hashlib, importlib.util, json
from pathlib import Path
D=Path(__file__).resolve().parent
p=D.parent/'native_recheck_v2/read.py'
if hashlib.sha256(p.read_bytes()).hexdigest()!='d5f9f6eaa49c7dc63acf161e9374f3642cf8c0a69b75c83bac197ab37363b3be':raise RuntimeError('unsupported predecessor')
s=importlib.util.spec_from_file_location('og_review_native_enrolled2',p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m)
def read(case,**kwargs):
    v=m.read(case,**kwargs)
    if case!='target-replayed' or v['status']=='unavailable':return v
    try:
        raw=m.bound((kwargs.get('source',m.SOURCE)).parent/'case.cjs','1112e2066ca0e8cb1a641ac0efd56aa02ed0583c1adf68efebdcc79d253c3236')
        m.required(b"stage='repeat_original';prev=state('A');const replay=A.priorApproval(q.orderId,oldProof)" in raw)
    except (ValueError,OSError):return m.blank()
    v['receiver_call']['operation']='priorApproval: read-only committed-receipt lookup'
    v['receiver_call']['another_assertion_submitted_by_this_read']=False
    v['draft']='A read-only lookup returned the previously committed 60-unit paper execution. This call did not submit a second approval assertion or add an execution.'
    return v
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('case');p.add_argument('--scope',default=m.SCOPE);p.add_argument('--ledger',default=m.LEDGER);p.add_argument('--subject');p.add_argument('--audience',default='enrolled-private')
    print(json.dumps(read(**vars(p.parse_args())),indent=2,sort_keys=True))
