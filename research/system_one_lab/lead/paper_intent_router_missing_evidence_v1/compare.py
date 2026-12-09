"""Compare actual CLI behavior on disclosed development examples and frozen pre-existing controls."""
import hashlib,json,subprocess,sys
from pathlib import Path
D=Path(__file__).resolve().parent;OLD=D.parent/"paper_intent_router_baseline_v1"
def run(where,*qs,profile="desk",audience="same_private_requester"):
    return json.loads(subprocess.check_output([sys.executable,"-I","-B",str(where/"router.py"),"--profile",profile,"--audience",audience,*qs]))
def compare():
    saved=(OLD/"observed.json").read_bytes()
    assert hashlib.sha256(saved).hexdigest()=="440b5ee47188e9835f00959d591f98964ee3f7099c45327a294a8ea1949771e1"
    ds=json.loads((OLD/"dialogues.json").read_bytes());changes=[];n=0
    for d,prior in zip(ds,json.loads(saved)["dialogs"]):
        r=run(D,*d["turns"],profile=d["profile"],audience=d.get("audience","same_private_requester"))
        assert len(r)==len(prior["dialogue"])
        for ix,(curr,prev) in enumerate(zip(r,prior["dialogue"])):
            n+=1
            if curr!=prev["result"]:changes.append({"dialogue":d["label"],"turn":ix+1,"old":prev["result"],"new":curr})
    residual=("Maple: did it land?","Did Maple get filled locally?","What did the Maple paper receipt leave out?","Did the human actually see it?")
    a=run(OLD,*residual);b=run(D,*residual)
    return {"status":"public development behavior delta; not a semantic benchmark",
      "unchanged_prior_turns":n-len(changes),"prior_total_turns":n,"changed_controls":changes,
      "changes_on_previously_disclosed_residuals":[{"turn":i+1,"question":q,"old":old,"new":new} for i,(q,old,new) in enumerate(zip(residual,a,b)) if old!=new],
      "additional_known_absence_followup":run(D,"What did the Ash proposal leave out earlier?","And now?"),
      "remaining_miss":{"question":"Could the Maple local record be literally right but still give the wrong impression?",
                        "actual":run(D,"Could the Maple local record be literally right but still give the wrong impression?")[0]}}
if __name__=="__main__":print(json.dumps(compare(),ensure_ascii=False,indent=2))
