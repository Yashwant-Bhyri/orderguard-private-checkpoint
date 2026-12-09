"""Run: from worktree root: .venv/bin/python -B research/memory_architecture/w1_review_lifecycle_sim/run.py
Offline deterministic evidence-review simulation only: no native execution, broker, trade, provider or credentials.
"""
import copy, hashlib, json, pathlib, sys
HERE=pathlib.Path(__file__).resolve().parent
ROOT=HERE.parents[2]
sys.path.insert(0,str(ROOT/"python"))
from orderguard_memory.evidence_bundle import CatalogPin,ClaimRequest,read_evidence_bundle,MAX_SNAPSHOT

DB=HERE.parent/"w1_memory_evidence_bundle/observed/native-memory.sqlite"
PIN=CatalogPin(snapshot_sha256="3e8ff4685185d0877fa07789092a7f54de811ec46b990735017e31d67b9297a9",
               scope="fictional/tenant-A/book-A", catalog_id="manifest/fictional/preview-v1",
               catalog_sha256="fd2854f5c7d6588186fdf6b2c6a2e1aea947db6964cf0ec55cf2ab8e34c70ff9")
VALID_TICK=85 # Both the sensor reading and the unrelated indicator apply at this same valid time.
def fingerprint(proofs):
    return hashlib.sha256(json.dumps(proofs,ensure_ascii=False,sort_keys=True,separators=(",",":")).encode()).hexdigest()

def lookup(raw,key,cut):
    r=read_evidence_bundle(raw,PIN,(ClaimRequest(key),),valid_at=VALID_TICK,known_cut=cut)
    assert r["authorizes_action"] is False and r["native_bitemporal_coverage"]=="NOT_REPRESENTED"
    return r

class Desk:
    """Ephemeral, inspectable review state; never serves cached proofs as current at a later cut."""
    def __init__(self,raw):
        self.raw=raw
        self.questions={
            "A":{"question":"Which sensor reading supports the brief at effective tick 85?","key":"brief"},
            "B":{"question":"What does the independent indicator say at effective tick 85?","key":"future"},
        }
        self.work=[]
        self.history=[]
        for q in self.questions.values():q.update(watch={q["key"]},state="unreviewed",active=None,last_review_cut=None)
    def inspect(self,name,cut):
        q=self.questions[name];r=lookup(self.raw,q["key"],cut)
        q["last_review_cut"]=cut
        if r["preview_evidence_ready"]:
            ps=r["proofs"]
            q["watch"]={p["key"] for p in ps}|{q["key"]}
            q["active"]={"proof_id":fingerprint(ps),"at_known_cut":cut,
                         "values":[[p["key"],p["revision"],p["quote"]] for p in ps]}
            q["state"]="supported_at_last_review_cut"
        else:
            assert r["proofs"]==[]
            # A historical link remains subscribed for follow-up, not operative.
            q["active"]=None;q["state"]="open_awaiting_evidence"
        self.history.append({"case":name,"known_cut":cut,"status":r["status"],"unresolved_key":r.get("unresolved_key"),"active_at_review":copy.deepcopy(q["active"])})
    def event(self,cut,changed,label):
        # Trusted, explicit fixture notifications; no claim to infer omitted, indirect
        # or untracked inputs. A deliberate empty tick tests the no-repair-notice branch.
        names=[name for name,q in self.questions.items() if q["watch"] & set(changed)]
        for name in names:self.inspect(name,cut)
        self.work.append({"known_cut":cut,"event":label,"changed_keys":changed,"reviewed":names,
            "state":{n:{"status":q["state"],"last_review_cut":q["last_review_cut"]} for n,q in self.questions.items()}})
    def copy(self):
        alt=Desk(self.raw)
        alt.questions=copy.deepcopy(self.questions);alt.history=copy.deepcopy(self.history);alt.work=copy.deepcopy(self.work)
        return alt

def main():
    with DB.open("rb") as f: raw=f.read(MAX_SNAPSHOT+1)
    if hashlib.sha256(raw).hexdigest()!=PIN.snapshot_sha256:raise ValueError("frozen specimen changed")
    desk=Desk(raw)
    desk.event(14,["brief","future"],"initial reviews")
    first=copy.deepcopy(desk.history)
    assert first[0]["active_at_review"]["values"]==[["probe","v1","900"],["brief","b1","用核定读数"]]
    assert first[1]["active_at_review"]["values"]==[["future","f1","启用"]]
    desk.event(15,["probe"],"corrected sensor reading is known; brief not yet repaired")
    assert desk.work[-1]["reviewed"]==["A"] and desk.history[-1]["status"]=="SUPERSEDED"
    assert desk.questions["A"]["active"] is None and desk.history[-1]["unresolved_key"]=="probe"
    assert desk.questions["B"]["active"]==first[1]["active_at_review"] and desk.questions["B"]["last_review_cut"]==14

    # Matched branches: same underlying catalog at 16, same state at 15,
    # only difference is delivery of the brief-repair notification.
    missing=desk.copy()
    missing.event(16,[],"no repair notification delivered")
    assert missing.work[-1]["reviewed"]==[] and missing.questions["A"]["state"]=="open_awaiting_evidence"
    assert missing.questions["A"]["last_review_cut"]==15 and missing.questions["A"]["active"] is None
    desk.event(16,["brief"],"brief amended to cite the corrected revision")
    assert desk.work[-1]["reviewed"]==["A"] and desk.questions["A"]["active"]["values"]==[["probe","v2","450"],["brief","b2","用更正读数"]]
    assert desk.history[:2]==first and desk.questions["B"]["last_review_cut"]==14
    # Out-of-band check: control did not hide a change in B. Do not increment review count
    # or imply the actual desk had checked B again when it did not.
    independent=[lookup(raw,"future",cut) for cut in (15,16)]
    assert all(r["preview_evidence_ready"] and fingerprint(r["proofs"])==first[1]["active_at_review"]["proof_id"] for r in independent)
    assert all(row["case"]=="A" for row in desk.history[2:])
    print(json.dumps({"scope":"synthetic paper review only","valid_tick":VALID_TICK,"native_coverage":"NOT_REPRESENTED","authorizes_action":False,
        "main_events":desk.work,"immutable_review_observations":desk.history,
        "missing_repair_control":missing.work[-1],
        "unrelated_independent_control":{"case":"B","rechecked_outside_desk_at":[15,16],"same_proof_as_at_14":True,"desk_last_review_cut":14},
        "limits":"Only supplied change notices and declared, previously observed dependencies are modeled. No native event feed, polling/recovery guarantee, scope-completeness claim or current authorization. No repair notice leaves the affected question open until revalidated."},ensure_ascii=False,sort_keys=True,indent=2))
if __name__=="__main__":main()
