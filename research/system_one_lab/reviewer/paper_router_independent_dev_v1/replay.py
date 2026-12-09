"""Run the two shipped local deterministic router CLIs. No labels passed to either candidate."""
import hashlib,json,subprocess,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
LEAD=HERE.parent.parent/'lead'
Q='675f825dcb8037394473452e716b5fe2cbd46870e1268b0e6c8c037f3233d0dc'
G='e04568d85c4dd621c41b4f6765e29bd2a65d7738663d7abcc3bbc60c5bfb825f'
PIN={'paper_intent_router_baseline_v1':'3ff9551acac58d1f54284169879b03259ecf5586ba9bbf1d1bab2c8f57d01d8b',
 'paper_intent_router_missing_evidence_v1':'baed8809f09d8512fbe02c2de4cdbf36cacd02da77cc6427387c68509d8e2a1b'}
E='bfa8d1b37fd196c5e567d5ca590fe25f2d5a71e2ee6987449b84e8223815464b'
def need(c,msg):
    if not c:raise ValueError(msg)
def content(path,pin):
    b=path.read_bytes();need(hashlib.sha256(b).hexdigest()==pin,'changed input '+path.name);return b
def collect():
    data=json.loads(content(HERE/'dialogues.json',Q));content(HERE/'CRITERIA.md',G)
    content(LEAD/'paper_intent_router_baseline_v1/evidence.py',E)
    out={}
    for track,pin in PIN.items():
        f=LEAD/track/'router.py';content(f,pin)
        turns={}
        for dialog in data['dialogues']:
            result=subprocess.run([sys.executable,'-I','-B',str(f),'--profile',dialog['profile'],'--audience',dialog['audience'],
                *[t[1] for t in dialog['turns']]],text=True,capture_output=True,check=True,timeout=15)
            rows=json.loads(result.stdout)
            need(len(rows)==len(dialog['turns']),'one answer per turn required')
            for (ident,_,_),row in zip(dialog['turns'],rows):
                need(ident not in turns and isinstance(row,dict),'duplicate turn or unreadable')
                turns[ident]=row
        need(len(turns)==18,'incomplete dialogue')
        out[track]=turns
    return {'schema':'og.independent-dev-router.outputs/1','questions_sha256':Q,'rubric_sha256':G,
      'router_py_sha256':PIN,'evidence_py_sha256':E,'public_outputs':out}
if __name__=='__main__':print(json.dumps(collect(),indent=2,ensure_ascii=False,sort_keys=True))
