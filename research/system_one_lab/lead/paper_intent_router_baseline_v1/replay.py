"""Replay public development dialogues. Produces behavior examples, never a correctness score."""
import json,subprocess,sys
from pathlib import Path
D=Path(__file__).resolve().parent
def replay():
    public=json.loads((D/"dialogues.json").read_bytes());observed=[]
    for d in public:
        actual=json.loads(subprocess.check_output([sys.executable,"-I","-B",str(D/"router.py"),"--profile",d["profile"],"--audience",d.get("audience","same_private_requester"),*d["turns"]]))
        observed.append({"scenario":d["label"],"dialogue":[{"question":q,"result":r} for q,r in zip(d["turns"],actual)]})
    return {"kind":"authored_development_transcript_not_an_evaluation","no_model_or_external_call":True,"dialogs":observed}
if __name__=="__main__":print(json.dumps(replay(),indent=2,ensure_ascii=False))
