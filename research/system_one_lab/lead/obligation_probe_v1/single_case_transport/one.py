"""Mac custodian only. Local write of 4 regular files for a single slot. No transport or inference."""
import argparse, hashlib, json, os, sys, tempfile
from pathlib import Path
D = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(D))
import stage
from protocol import h, fmt
FREEZE='2f0b2920f58dbe99b5436e2cb6180d6b0c6ab17509621de67e74734022cfe2f5'
INDEX='8847752d35fd2a9123470678764b6ab483209bcf01a32bc80085ed2a5c79f8e0'
APP=('infer_one.py','protocol.py','task.md')
def pinned(path,sha):
    if path.is_symlink() or not path.is_file(): raise ValueError('not regular file')
    b=path.read_bytes()
    if h(b)!=sha: raise ValueError('digest mismatch')
    return b
def write(slot, dest):
    lock=fmt(pinned(D/'freeze.json',FREEZE))
    index=fmt(pinned(D/'input_manifest.json',INDEX))
    if type(slot) is not int or not 0<=slot<len(index) or len(index)!=7: raise ValueError('slot not admitted')
    row=index[slot]
    if row['slot']!='slot-%02d'%slot or row['status']!='admitted_input_only': raise ValueError('slot not admitted')
    b,rec=stage.make(stage.PUB,row['case_id'])
    if b is None or any(row.get(k)!=v for k,v in rec.items()) or h(b)!=row['capsule_sha256']: raise ValueError('original public case no longer admitted')
    files={'app/'+n:pinned(D/n,lock['predictor'][n]) for n in APP}
    files['one_case/input.json']=b
    dest.mkdir(mode=0o700,exist_ok=False)
    for dirname in ('app','one_case'): (dest/dirname).mkdir(mode=0o700)
    for name,v in files.items():
        with (dest/name).open('xb') as f: f.write(v)
        os.chmod(dest/name,0o400)
    actual={str(p.relative_to(dest)):h(p.read_bytes()) for p in dest.rglob('*') if p.is_file() and not p.is_symlink()}
    if actual!={n:h(v) for n,v in files.items()}: raise ValueError('unexpected file set or bytes')
    return {'slot':slot,'case_capsule_sha256':h(b),'files':sorted(actual),'case_count':1,'transport_performed':False,'model_calls':0}
def attest():
    out=[]
    for i in range(7):
        with tempfile.TemporaryDirectory() as t:
            dst=Path(t)/'envelope'
            r=write(i,dst)
            if set(r['files'])!={'app/infer_one.py','app/protocol.py','app/task.md','one_case/input.json'}: raise ValueError('not the worker-only surface')
            expected_keys={'book','question','known_by','decision_at','records','selected_evidence_limit'}
            body=fmt((dst/'one_case/input.json').read_bytes())
            if set(body)!=expected_keys or not all(set(r)=={'id','book','issuer','source','effective_at','recorded_at','text'} for r in body['records']): raise ValueError('case keys do not match')
            out.append(r)
    return {'scope':'Mac-local public wrapper was tested, not hardware/egress/host inaccessibility or safetensors contents','actual_separate_envelopes':len(out),'distinct_model_visible_case_hashes':len({r['case_capsule_sha256'] for r in out}),'worker_file_names':out[0]['files'],'capsule_sha256':[r['case_capsule_sha256'] for r in out],'predictor_freeze':FREEZE,'public_slot_index_pin':INDEX,'model_calls':0,'network_calls':0,'leases':0}
if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__);cli.add_argument('--slot',type=int);cli.add_argument('--output',type=Path);cli.add_argument('--attest',action='store_true');a=cli.parse_args()
    if a.attest and a.slot is None and a.output is None: print(json.dumps(attest(),sort_keys=True))
    elif not a.attest and a.slot is not None and a.output is not None: print(json.dumps(write(a.slot,a.output),sort_keys=True))
    else: cli.error('specify --attest or --slot N --output NEW_LOCAL_DIR')
