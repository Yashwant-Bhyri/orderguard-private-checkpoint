"""Write a tiny explicitly fictional evidence packet to a new directory. No shell or network."""
import argparse
import json
import os
from pathlib import Path
from check import h, SCHEMA

def b(obj):
    return (json.dumps(obj,sort_keys=True,separators=(",",":"),allow_nan=False)+"\n").encode()
def lines(rows):return b"".join(b(x) for x in rows)
def fixture():
    run="demo-fixture-r1"
    ids=["p1","p2","p3","p4","p5"]
    no={"state":"missing","start":None,"end":None,"elapsed":None}
    skip={**no,"state":"skipped"}
    seen=lambda a,z:{"state":"measured","start":a,"end":z,"elapsed":z-a}
    d=[("ALLOW",seen(10,10),seen(10,13)),("HOLD",no,seen(20,22)),("ALLOW",skip,seen(30,31))]
    raw={
        "runner":b"Fictional receipt recipe r1. No candidate executed. Values and times are authored fixtures.\n",
        "input":lines([{"op_id":i,"kind":"paper-proposal","fixture":True} for i in ids]),
        "gold":b({"revision":"written-demo-1","origin":"hand-authored fixture; not an external oracle","expected_pending":"p4"}),
        "environment":b({"producer":"hand-authored demonstration","runtime":"no candidate process","storage":"flat files",
                         "cache_state":"not applicable","dependency_lock":"no candidate dependencies","platform":"not applicable"}),
        "offers":lines([{"run_id":run,"op_id":i,"offered_tick":10*n} for n,i in enumerate(ids[:4],1)]),
        "outcomes":lines([{"run_id":run,"op_id":i,"disposition":x,"phases":{"queue":q,"decision":t}}
                          for i,(x,q,t) in zip(ids,d)]),
        "effects":lines([{"run_id":run,"op_id":"p1","kind":"reserve","commit_id":"c1"}]),
        "tests":lines([{"run_id":run,"test_id":"format-control","status":"pass"},{"run_id":run,"test_id":"native-check","status":"skip"}])
    }
    paths={k:k+(".txt" if k=="runner" else ".json" if k in ("gold","environment") else ".jsonl") for k in raw}
    paths["run"]="run.json"
    step={"run_id":run,"boundary":"fixture_only","recipe":"hand-authored receipt recipe r1; no command was run",
          "model":"none","clock":"synthetic_ticks","seed":"hand-v1","process_exits":[],
          **{k+"_sha256":h(raw[k]) for k in ("runner","input","gold")},
          "observed_sha256":{k:h(raw[k]) for k in ("offers","outcomes","effects","tests")}}
    raw["run"]=b(step)
    policy={"schema":"og-evidence-policy/1","boundary":"fixture_only","phases":["queue","decision"],
            "pins":{k:h(raw[k]) for k in ("runner","input","gold","environment","run")}}
    manifest={"schema":SCHEMA,"run_id":run,"boundary":"fixture_only","artifacts":
              {k:{"path":paths[k],"sha256":h(data)} for k,data in raw.items()},
              "counts":{"planned":5,"offered":4,"decided":3,"unresolved":1,"allow_labels":2,"hold_labels":1,
                        "refuse_labels":0,"committed_economic_effects":1,"test_cases":2,"tests_pass":1,"tests_fail":0,"tests_skip":1},
              "timing":{"queue":{"measured":1,"missing":1,"skipped":1,"min_ticks":0,"max_ticks":0},
                        "decision":{"measured":3,"missing":0,"skipped":0,"min_ticks":1,"max_ticks":3}}}
    files={paths[k]:v for k,v in raw.items()};files.update({"manifest.json":b(manifest),"policy.json":b(policy)})
    return files,h(files["policy.json"])

def fresh(root):
    root=Path(root);root.mkdir(mode=0o700,exist_ok=False)
    fd=os.open(root,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW)
    try:
        files,pin=fixture()
        for name,raw in files.items():
            out=os.open(name,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,mode=0o600,dir_fd=fd)
            with os.fdopen(out,"wb") as f:f.write(raw)
        return pin
    finally:os.close(fd)

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--new-root",required=True)
    print(fresh(p.parse_args().new_root))
