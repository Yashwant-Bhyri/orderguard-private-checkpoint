"""Verify a bounded offline evidence bundle. Data reads are rooted, never shell-executed."""
import argparse
import hashlib
import json
import os
import re
import stat
import sys

SCHEMA="og-evidence-manifest/1"
ROLES={"run","runner","environment","input","gold","offers","outcomes","effects","tests"}
CHUNK=65536
FILE_LIMIT=8*1024*1024
BUNDLE_LIMIT=24*1024*1024
PHASES={"queue","read","decision","commit"}
HEX=re.compile(r"[0-9a-f]{64}")
NAME=re.compile(r"[A-Za-z0-9_][A-Za-z0-9_.-]{0,99}")
class Invalid(Exception): pass

def need(ok,code):
    if not ok: raise Invalid(code)
def text(x):
    return isinstance(x,str) and 0<len(x)<=512
def nat(x):
    return type(x) is int and 0<=x<=2**63-1
def ident(x):
    return isinstance(x,str) and NAME.fullmatch(x) is not None
def h(raw):
    return hashlib.sha256(raw).hexdigest()
def parse(raw):
    def pairs(items):
        d={}
        for k,v in items:
            need(k not in d,"duplicate_json_key");d[k]=v
        return d
    def nonfinite(_): raise Invalid("nonfinite")
    try: return json.loads(raw.decode("utf-8"),object_pairs_hook=pairs,parse_constant=nonfinite)
    except (ValueError,UnicodeError,RecursionError):raise Invalid("invalid_json")
def shape(x,keys,code):
    need(isinstance(x,dict) and set(x)==set(keys),code)
def table(raw,key):
    out={}
    for ln in raw.splitlines():
        if not ln.strip():continue
        r=parse(ln)
        need(isinstance(r,dict) and ident(r.get(key)),"bad_row_identity")
        i=r[key];need(i not in out,"duplicate_row_identity");out[i]=r
    return out

class Root:
    """POSIX: descend via directory handles; final open never follows links or blocks on a FIFO."""
    def __init__(self,path):
        self.fd=os.open(path,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW)
        self.total=0
    def read(self,relative):
        need(isinstance(relative,str) and 0<len(relative)<=512,"bad_relative_path")
        parts=relative.split("/");need(all(ident(x) for x in parts),"bad_relative_path")
        base=os.dup(self.fd)
        try:
            for part in parts[:-1]:
                new=os.open(part,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW,dir_fd=base);os.close(base);base=new
            fd=os.open(parts[-1],os.O_RDONLY|os.O_NOFOLLOW|os.O_NONBLOCK,dir_fd=base)
            with os.fdopen(fd,"rb") as f:
                st=os.fstat(fd)
                need(stat.S_ISREG(st.st_mode) and st.st_nlink==1,"not_single_regular_file")
                need(st.st_size<=FILE_LIMIT and self.total+st.st_size<=BUNDLE_LIMIT,"bundle_size_limit")
                data=f.read(min(FILE_LIMIT,BUNDLE_LIMIT-self.total)+1)
                need(len(data)==st.st_size,"file_changed_or_oversize");self.total+=len(data);return data
        finally:os.close(base)
    def close(self):os.close(self.fd)

def check(root,manifest,policy,policy_sha):
    reader=Root(root)
    try:return _check(reader,manifest,policy,policy_sha)
    finally:reader.close()

def _check(reader,manifest,policy,pin):
    # Trust starts with an evaluator-supplied out-of-band policy fingerprint, NOT the manifest.
    need(manifest!=policy,"aliased_control_files")
    pb=reader.read(policy);need(isinstance(pin,str) and HEX.fullmatch(pin) and h(pb)==pin,"policy_pin_mismatch")
    p=parse(pb);shape(p,("schema","boundary","pins","phases"),"bad_policy")
    need(p["schema"]=="og-evidence-policy/1" and p["boundary"] in ("fixture_only","paper_cli"),"unapproved_boundary")
    need(isinstance(p["phases"],list) and len(set(p["phases"]))==len(p["phases"]) and
         bool(p["phases"]) and set(p["phases"])<=PHASES,"bad_phase_policy")
    shape(p["pins"],("runner","input","gold","environment","run"),"bad_policy_pins")
    need(all(isinstance(x,str) and HEX.fullmatch(x) for x in p["pins"].values()),"bad_policy_pins")
    mbytes=reader.read(manifest);m=parse(mbytes)
    shape(m,("schema","run_id","boundary","artifacts","counts","timing"),"bad_manifest")
    need(m["schema"]==SCHEMA and ident(m.get("run_id")),"unsupported_manifest")
    need(m["boundary"]==p["boundary"],"boundary_promotion_or_mismatch")
    shape(m["artifacts"],ROLES,"artifact_roles_missing_or_unknown")
    seen={manifest,policy};data={};hashes={}
    for role,decl in m["artifacts"].items():
        shape(decl,("path","sha256"),"bad_artifact_descriptor")
        path=decl["path"];need(isinstance(path,str) and path not in seen,"aliased_artifact_path");seen.add(path)
        raw=reader.read(path);dg=h(raw)
        need(dg==decl["sha256"],"artifact_digest_mismatch")
        if role in p["pins"]: need(dg==p["pins"][role],"evaluator_anchor_mismatch")
        hashes[role]=dg;data[role]=raw
    meta=parse(data["run"]);env=parse(data["environment"])
    shape(meta,("run_id","boundary","recipe","model","clock","seed","process_exits","runner_sha256","input_sha256","gold_sha256","observed_sha256"),"bad_run_provenance")
    need(meta["run_id"]==m["run_id"] and meta["boundary"]==p["boundary"],"provenance_boundary_mismatch")
    need(all(meta[k+"_sha256"]==hashes[k] for k in ("runner","input","gold")),"run_provenance_digest_mismatch")
    shape(meta["observed_sha256"],("offers","outcomes","effects","tests"),"missing_sealed_records")
    need(all(hashes[k]==v for k,v in meta["observed_sha256"].items()),"sealed_observation_mismatch")
    need(all(text(meta[k]) for k in ("recipe","seed","clock")) and meta["model"]=="none","missing_or_out_of_scope_provenance")
    need(isinstance(meta["process_exits"],list) and all(type(x) is int and x==0 for x in meta["process_exits"]),"failed_or_invalid_process")
    if p["boundary"]=="paper_cli":
        need(bool(meta["process_exits"]) and meta["clock"]!="synthetic_ticks","unwitnessed_paper_cli")
    shape(env,("producer","runtime","storage","cache_state","dependency_lock","platform"),"bad_environment")
    need(all(text(x) for x in env.values()),"missing_environment")
    plans=table(data["input"],"op_id");offers=table(data["offers"],"op_id")
    outcomes=table(data["outcomes"],"op_id");effects=table(data["effects"],"op_id");tests=table(data["tests"],"test_id")
    need(set(offers)<=set(plans) and set(outcomes)<=set(offers) and set(effects)<=set(outcomes),"unmatched_observation")
    need(set(tests).isdisjoint(plans),"test_identity_reused_as_work")
    need(all(shape_offer(o,m["run_id"]) for o in offers.values()),"missing_offer_stamp")
    phase_stats={key:{"measured":0,"missing":0,"skipped":0,"min_ticks":None,"max_ticks":None} for key in p["phases"]}
    for i,r in outcomes.items():
        need(r.get("run_id")==m["run_id"] and r.get("disposition") in ("ALLOW","HOLD","REFUSE"),"invalid_decision")
        ph=r.get("phases");need(isinstance(ph,dict) and set(ph)==set(phase_stats),"phase_not_explicit")
        for k,v in ph.items():
            shape(v,("state","start","end","elapsed"),"invalid_timing_shape")
            state=v["state"];s=phase_stats[k];need(state in ("measured","missing","skipped"),"invalid_timing_state");s[state]+=1
            lo,hi,dt=(v[k] for k in ("start","end","elapsed"))
            if state!="measured":
                need(lo is None and hi is None and dt is None,"missing_timing_imputed");continue
            need(nat(lo) and nat(hi) and nat(dt) and hi>=lo and hi-lo==dt,"measured_duration_without_matching_stamps")
            s["min_ticks"]=dt if s["min_ticks"] is None else min(s["min_ticks"],dt)
            s["max_ticks"]=dt if s["max_ticks"] is None else max(s["max_ticks"],dt)
    commits=set()
    for i,r in effects.items():
        need(r.get("run_id")==m["run_id"] and r.get("kind")=="reserve" and ident(r.get("commit_id"))
             and r["commit_id"] not in commits and outcomes[i]["disposition"]=="ALLOW","unmatched_or_duplicate_economic_commit")
        commits.add(r["commit_id"])
    need(all(r.get("run_id")==m["run_id"] and r.get("status") in ("pass","fail","skip") for r in tests.values()),"invalid_test_result")
    counts={"planned":len(plans),"offered":len(offers),"decided":len(outcomes),"unresolved":len(offers)-len(outcomes),
            "allow_labels":sum(r["disposition"]=="ALLOW" for r in outcomes.values()),
            "hold_labels":sum(r["disposition"]=="HOLD" for r in outcomes.values()),
            "refuse_labels":sum(r["disposition"]=="REFUSE" for r in outcomes.values()),
            "committed_economic_effects":len(commits),"test_cases":len(tests),
            **{"tests_"+k:sum(r["status"]==k for r in tests.values()) for k in ("pass","fail","skip")}}
    shape(m["counts"],counts,"count_fields_missing_or_unknown")
    need(all(nat(v) for v in m["counts"].values()) and counts==m["counts"],"claims_do_not_match_distinct_counts")
    need(json.dumps(m["timing"],sort_keys=True)==json.dumps(phase_stats,sort_keys=True),"timing_summary_false_precision")
    return {"integrity_pass":True,"schema":SCHEMA,"verified_boundary":p["boundary"],"manifest_sha256":h(mbytes),
            "policy_sha256":pin,"counts":counts,"phase_ticks":phase_stats,"clock":meta["clock"],
            "claim":"offline_record_integrity_only","native_integration_certified":False,"release_certified":False}

def shape_offer(o,run):
    return o.get("run_id")==run and nat(o.get("offered_tick"))
def safe_check(root,manifest,policy,pin):
    try:return check(root,manifest,policy,pin)
    except Invalid as e:return {"integrity_pass":False,"error":str(e)}
    except OSError:return {"integrity_pass":False,"error":"unavailable_or_disallowed_root_or_file"}
    except (TypeError,KeyError,RecursionError):return {"integrity_pass":False,"error":"invalid_record_type"}
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--root",required=True);p.add_argument("--manifest",default="manifest.json")
    p.add_argument("--policy",default="policy.json");p.add_argument("--policy-sha256",required=True)
    a=p.parse_args();r=safe_check(a.root,a.manifest,a.policy,a.policy_sha256)
    print(json.dumps(r,sort_keys=True,indent=2));return 0 if r["integrity_pass"] else 1
if __name__=="__main__":sys.exit(main())
