"""Describe checkpoint health from one frozen native-paper drill; never resume or mutate."""
import argparse
import hashlib
import json
from pathlib import Path

INPUT = Path(__file__).resolve().parent.parent / "w1_native_restore_pair/observed"
RESULT_PIN = "fc6e0f4ee998ec09d6e523d3eb1e30208980f0a33b78d37e699998cb50151e74"
CHECKPOINT_PIN = "324c3482d3724fdc75bf1d70fd66350c95d70a889247219aeed33b8809cc65a2"
CLOCK = "fictional-custody-monotonic-seconds:boot-A"
MAX_AGE = 900  # exercise policy, inclusive; not a production SLO
# Relative readings; no wall-clock metadata exists in the input. None means absent, not zero.
CASES = {"as-recorded":(None,None,None,None), "within-policy":(CLOCK,100,CLOCK,160),
         "aged":(CLOCK,100,CLOCK,1900), "clock-skew":(CLOCK,100,CLOCK,98),
         "different-clock":(CLOCK,100,"fictional-custody-monotonic-seconds:boot-B",160)}

def read(rel,pin):
    raw=(INPUT/rel).read_bytes()
    if hashlib.sha256(raw).hexdigest()!=pin: raise ValueError("input outside the enrolled paper drill: "+str(rel))
    return json.loads(raw)

def classify_age(observed_clock,observed_at,now_clock,now):
    if None in (observed_clock,observed_at,now_clock,now):
        return "NO_COMPARABLE_TIME_OBSERVATIONS",None
    if observed_clock!=CLOCK or now_clock!=CLOCK:
        return "UNCOVERED_OR_DIFFERENT_CLOCK",None
    if type(observed_at) is not int or type(now) is not int or min(observed_at,now)<0 or now<observed_at:
        return "INVALID_OR_SKEWED_READINGS",None
    age=now-observed_at
    return ("WITHIN_DEMO_AGE_BUDGET" if age<=MAX_AGE else "OVER_DEMO_AGE_BUDGET"),age

def assess(backup,scenario):
    r=read("result.json",RESULT_PIN); c=read("custody/acknowledged-frontier.json",CHECKPOINT_PIN)
    b=r[backup]; scope=c["scope"]; target=c["heads"][-1]; actual=b["verify"]["head"]
    if not (r["checkpoint_sha256"]==CHECKPOINT_PIN and c["kind"]=="parent-captured local native paper-return and verified head only"
            and b["scope"]==r["binding"]==scope==b["expected_scope"] and b["expected_head"]==r["captured"]["advance"]["head"]==target
            and r["captured"]["advance"]["reply"]=={"revoked":True,"seq":target["seq"]}):
        raise ValueError("receipt, local acknowledgement and scope do not bind to the same checkpoint")
    if b["verify"]["ok"] is not True or b["verify"]["problems"]:
        raise ValueError("unexpected integrity result; no aligned health interpretation")
    if actual==target and b["result"]=="MATCHES_PINNED_FRONTIER" and b["coveredPin"]:
        alignment="MATCHES_ACKNOWLEDGED_CUT_ONLY"
    elif actual in c["heads"][:-1] and actual["seq"]<target["seq"] and b["result"]=="INTACT_BUT_STALE" and not b["coveredPin"]:
        alignment="BEHIND_KNOWN_ACKNOWLEDGED_CUT"
    else:
        raise ValueError("unexpected unverified chain relation")
    oc,ot,nc,nt=CASES[scenario]
    state,age=classify_age(oc,ot,nc,nt)
    if alignment=="BEHIND_KNOWN_ACKNOWLEDGED_CUT":
        action="Keep dependent writes paused. Obtain a backup containing the acknowledged revocation, then compare it with an independently retained current checkpoint."
    elif state=="OVER_DEMO_AGE_BUDGET":
        action="This backup matches its checkpoint, but the checkpoint is too old under the example policy. Obtain a newer independently retained checkpoint for this same scope and compare before deciding whether to resume."
    elif state!="WITHIN_DEMO_AGE_BUDGET":
        action="Obtain a separately retained checkpoint with comparable custody-clock evidence before deciding whether to resume. Do not use the backup's file time or its event number as a clock."
    else:
        action="The example age policy is satisfied, not the recovery gate. Confirm independently recoverable acknowledgment coverage for this scope before deciding whether to resume."
    return {"scope":scope,"native_integrity":"PASSED_IN_RECORDED_NATIVE_REOPENS","snapshot_sha256":b["snapshot_sha256"],
            "restored_head":actual,"required_acknowledged_head":target,"alignment":alignment,
            "acknowledged_fact":"local paper writer returned revoked at native event 2",
            "checkpoint_sha256":CHECKPOINT_PIN,"checkpoint_custody":"retained separately from these backup files, by the test parent in the same local trust domain",
            "external_or_authenticated_independent_coverage":"NOT_ESTABLISHED","recorded_checkpoint_time":"NOT_REPRESENTED",
            "age_basis":"NO_TIMESTAMP_IN_ORIGINAL_EVIDENCE" if scenario=="as-recorded" else "SYNTHETIC_AGING_EXAMPLE_ONLY",
            "coverage_of_age_clock":"elapsed time since the assumed custody observation of this exact checkpoint, not event time, file time or delivery",
            "age_policy":{"clock_id":CLOCK,"maximum_elapsed_seconds_inclusive":MAX_AGE,"use":"illustrative escalation rule only"},
            "observed_clock":oc,"assumed_observed_at_seconds":ot,"inspection_clock":nc,"assumed_inspection_at_seconds":nt,
            "age_status":state,"elapsed_seconds":age,"events_since_checkpoint":"UNKNOWN",
            "resume_authorized":False,"operator_action":action}

def plain(x):
    seq=x["restored_head"]["seq"]; target=x["required_acknowledged_head"]["seq"]
    rel="matches" if x["alignment"]=="MATCHES_ACKNOWLEDGED_CUT_ONLY" else "is behind"
    a=x["elapsed_seconds"]; state=x["age_status"]
    if a is None:
        time={"NO_COMPARABLE_TIME_OBSERVATIONS":"no timestamp was recorded for the checkpoint",
              "INVALID_OR_SKEWED_READINGS":"the simulated observation is later than inspection",
              "UNCOVERED_OR_DIFFERENT_CLOCK":"the simulated readings are from different or uncovered clocks"}[state]+". Age is unknown."
    else:
        time="in the synthetic clock example it is %d seconds old, %s the inclusive %d-second example limit."%(a,"within" if a<=MAX_AGE else "beyond",MAX_AGE)
    return ("The paper backup passed integrity verification. Its head %d %s the locally acknowledged revocation checkpoint at head %d.\n"
            "Checkpoint age: %s\n"
            "A local test parent retained the receipt; it is not externally attested. Later events are unknown.\n"
            "Next: %s"%(seq,rel,target,time,x["operator_action"]))

def check():
    recorded=assess("new","as-recorded"); aged=assess("new","aged"); young=assess("new","within-policy")
    assert recorded["elapsed_seconds"] is None
    assert aged["alignment"]==young["alignment"]==recorded["alignment"]=="MATCHES_ACKNOWLEDGED_CUT_ONLY"
    assert aged["snapshot_sha256"]==young["snapshot_sha256"] and aged["elapsed_seconds"]==1800
    assert aged["age_status"]=="OVER_DEMO_AGE_BUDGET" and young["age_status"]=="WITHIN_DEMO_AGE_BUDGET"
    assert classify_age(CLOCK,100,CLOCK,1000)==("WITHIN_DEMO_AGE_BUDGET",900)
    assert assess("new","clock-skew")["elapsed_seconds"] is None
    assert assess("new","different-clock")["elapsed_seconds"] is None
    assert assess("old","within-policy")["alignment"]=="BEHIND_KNOWN_ACKNOWLEDGED_CUT"
    assert all(x["resume_authorized"] is False and x["events_since_checkpoint"]=="UNKNOWN" for x in (recorded,aged,young))
    print("Paired age control passed: identical intact matching backup, different checkpoint age. Missing/skew/different clocks stay unknown; a young clock does not repair the stale backup.")

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--backup",choices=("old","new"),default="new")
    p.add_argument("--scenario",choices=CASES,default="as-recorded")
    p.add_argument("--json",action="store_true"); p.add_argument("--self-test",action="store_true")
    a=p.parse_args()
    if a.self_test: check()
    else:
        result=assess(a.backup,a.scenario)
        print(json.dumps(result,indent=2) if a.json else plain(result))
