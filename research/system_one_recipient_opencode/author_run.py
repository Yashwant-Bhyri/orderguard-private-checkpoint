"""One synthetic transport run per mode; no previous producer or recipient suites."""
import json,secrets,tempfile
from pathlib import Path
from author_fixture import make,H
from run import run,REFUSAL,need

def main():
    summary={}
    with tempfile.TemporaryDirectory() as t:
        inputs=make(Path(t))
        for name,mode in [("verified","deliver"),("unavailable","deliver")]+[("verified",m) for m in
            ("missing","wrong-call","retained","ambiguous")]:
            rid=secrets.token_hex(16);a=inputs(name,rid)
            result=run(*a,rid,mode);s=result["stages"][-1];v=s["display"];child=s["recipient"]
            if mode=="deliver":
                need(child and child["exit"]==0 and v["job_status"]=="pending" and ((name=="verified"
                    and [r["quote"] for r in v["required"]]==["12 pads","mark trial pads"])
                    or (name=="unavailable" and v["message"]=="current evidence unavailable" and "required" not in v and "current_cut" not in v)),
                    "bad recipient decision")
            else:need(v==REFUSAL and child is None,"control delivered")
            summary[name if mode=="deliver" else mode]={"native_calls":result["native_calls"],
                "callbacks":sum(p["callbacks"] for p in result["stages"]),"child_started":child is not None,
                "child_exit":child["exit"] if child else None,"visible_status":v["status"],"input_bytes":s["callback_body_bytes"],
                "same_accepted_ingress":child["accepted_ingress_equal"] if child else None,
                "retained_visible":s["retained_results_visible"]}
            print(name,mode,summary[name if mode=="deliver" else mode],file=__import__('sys').stderr,flush=True)
    return summary

if __name__=="__main__":print(json.dumps(main(),sort_keys=True,indent=2))
