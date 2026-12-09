"""Compare new/old native CLIs; isolate turns by exact deterministic prefix subtraction."""
import hashlib,json,subprocess,sys
from pathlib import Path
H=Path(__file__).resolve().parent
L=H.parent.parent/'lead'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def need(c,v):
    if not c:raise ValueError(v)
def main():
    pins=json.loads((H/'source-pins.json').read_text())
    for rel,expected in pins.items():need(sha(L/rel)==expected,rel)
    Q='388fbab109abaf8f7747ee3464ccabdad9cb4e37cfe543946fe2d05ec0a23603'
    C='d67ade38b13a40eaa611df20787ea377caeff00150650b747362be8945c72da3'
    need(sha(H/'cases.json')==Q and sha(H/'CRITERIA.md')==C,'preacceptance inputs changed')
    ds=json.loads((H/'cases.json').read_text())['dialogues']
    out={}
    for tag in ('missing_evidence','temporal'):
        f=L/('paper_intent_router_'+tag+'_v1')/'router.py'; turns={}
        for d in ds:
            aud={'same_private':'same_private_requester','other_or_unverified':'other_or_unverified'}[d['audience']]
            qs=[]; priorout=[]; prev={'open_attempts':[],'successful_path_reads':[]}
            for i,q,_ in d['turns']:
                qs.append(q)
                sub=subprocess.run([sys.executable,'-I','-B',str(H/'observe.py'),str(f),'--profile',d['profile'],'--audience',aud,*qs],capture_output=True,text=True,timeout=15)
                need(sub.returncode==0,sub.stderr[-2500:])
                rs=json.loads(sub.stdout);need(len(rs)==len(qs) and rs[:-1]==priorout,'prefix answers changed')
                evs=json.loads(sub.stderr.split('SCOPE_COUNTS ')[-1]);de={}
                for k,ls in evs.items():
                    need(ls[:len(prev[k])]==prev[k],'observed prefix changed')
                    de[k]=ls[len(prev[k]):]
                turns[i]={'native':rs[-1],**de}
                priorout=rs;prev=evs
        out[tag]=turns
    return {'schema':'og.independent-temporal-router.readback/1','wire_observer':'Python audit event + successful Path.read_bytes over six named real handbacks only; exact dialogue prefix differences. Registry/source-code loads excluded. Not a system-wide trace.','cases_sha256':Q,'criteria_sha256':C,'source_pins':pins,'outputs':out}
if __name__=='__main__':print(json.dumps(main(),indent=2,sort_keys=True,ensure_ascii=False))
