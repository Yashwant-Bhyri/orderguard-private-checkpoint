"""Accept packaging and fail-closed routing of the public historical reader; no ranking or model tests."""
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

ROOT=Path(__file__).resolve().parents[3]
FIX=ROOT/"research/memory_architecture/w1_historical_evidence_read/fixture"
POLICY="82d6467a54233ca7fb62c7e3e4f6bbd66d057e42679d824bf924f21dd904ee30"
DATA="b0a8804b78627c177f1cf12dccbd3187c16070a20f400645e01f475797c07398"
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def req(v,msg):
    if not v:raise AssertionError(msg)
def main():
    uv=shutil.which("uv");req(uv,"cached uv build required; never fetch")
    py=(ROOT/".venv/bin/python").resolve()
    deps=next((ROOT/".venv/lib").glob("python*/site-packages"))
    with tempfile.TemporaryDirectory() as temp:
        t=Path(temp).resolve(); pkg=t/"wheel"; data=t/"closed"; work=t/"blank-cwd"; home=t/"no-live-home"
        for d in (pkg,data,work,home):d.mkdir()
        # Explicitly build the real configured distribution, but deny network and edits to the checkout.
        b=subprocess.run(["/usr/bin/sandbox-exec","-p",f'(version 1)(allow default)(deny network*)(deny file-write* (subpath "{ROOT}"))',
            uv,"build","--offline","--wheel","--out-dir",str(pkg),str(ROOT)],cwd=work,text=True,capture_output=True,timeout=45,
            env={"HOME":os.environ["HOME"],"PATH":os.environ["PATH"],"UV_NO_CONFIG":"1"})
        req(b.returncode==0,b.stderr[-450:]); wh=next(pkg.glob("*.whl"))
        with zipfile.ZipFile(wh) as z:
            members=set(z.namelist());key="orderguard_trade/historical_read.py"
            req(key in members,"public module missing from wheel")
            req(not any(n.startswith("research/") for n in members),"wheel accidentally contains research tree")
            module_sha=hashlib.sha256(z.read(key)).hexdigest()
            doc="orderguard_trade/HISTORICAL_READ.md"
            req(doc in members and b"OG_HISTORY_POLICY_SHA256" in z.read(doc),"operator enrollment guide absent from wheel")
        policy=data/"enrollment.json";image=data/"archive.sqlite"
        shutil.copyfile(FIX/"caller-pin.json",policy);shutil.copyfile(FIX/"backfill.sqlite",image)
        req((sha(policy),sha(image))==(POLICY,DATA),"original supplied artifact not enrolled")
        # -P -S and the two explicit PYTHONPATH entries exclude CWD, .pth/editable hooks and user site.
        # Also deny checkout reads except existing third-party dependency directory; network/writes denied.
        guard=f'(version 1)(allow default)(deny network*)(deny file-write*)(deny file-read-data (subpath "{ROOT}"))(allow file-read-data (subpath "{deps}"))'
        python=["/usr/bin/sandbox-exec","-p",guard,str(py),"-P","-S","-B"]
        env=dict(PYTHONPATH=os.pathsep.join((str(wh),str(deps))),HOME=str(home),OG_HISTORY_POLICY_FILE=str(policy),
                 OG_HISTORY_POLICY_SHA256=POLICY,OG_HISTORY_CLOSED_EXPORT=str(image),OG_HISTORY_EXPORT_SHA256=DATA)
        isolated=subprocess.run(python+["-c","import importlib.util as u;import orderguard_trade.historical_read as m;print(m.__file__);print(u.find_spec('research'))"],env=env,cwd=work,capture_output=True,text=True,timeout=12)
        req(isolated.returncode==0,isolated.stderr); req(isolated.stdout.splitlines()==[str(wh)+"/"+key,"None"],"not importing real wheel in isolation")
        def run(scope="A",seq="25",instant="2026-03-02T00:00:00Z",op=("--query","covenant reserve"),patch=None):
            e=env.copy()
            for k,v in (patch or {}).items():
                if v is None:e.pop(k,None)
                else:e[k]=v
            x=subprocess.run(python+["-m","orderguard_trade.historical_read","--scope",scope,"--known-through",seq,
                 "--seen-through",instant,*op],cwd=work,env=e,capture_output=True,text=True,timeout=12)
            req(x.returncode in (0,2),"module error: "+x.stderr[-600:]);d=json.loads(x.stdout)
            req(d.get("may_act") is False,"read grants authority")
            req("FOREIGN_OWNER_NOTE" not in x.stdout and "OLD_DATELINE_NEW_COMMIT" not in x.stdout,"foreign/latest fallback visible")
            if x.returncode==2:req(d["status"]=="unavailable" and d["items"]==[] and d["owner_context"]==[],"failed route disclosed fallback evidence")
            else:
                req(d["model_ran"] is False and d["establishes_original_decision"] is False,"reconstruction implies real decision")
                req("PERMITTED_OWNER_A_NOTE" in json.dumps(d["owner_context"]),"enrolled owner preamble not visible")
            return {"code":x.returncode,"status":d["status"],"reason":d.get("reason"),"item_count":len(d["items"]),
                    "has_owner_context":bool(d["owner_context"]),"may_act":d["may_act"],"establishes_original_decision":d.get("establishes_original_decision"),
                    "rendered_prompt_sha256":d.get("rendered_prompt_sha256")}
        rr={"authorized":run(),"open_foreign_id":run(op=("--open-id","owner-B")),
            "missing_policy":run(patch={"OG_HISTORY_POLICY_FILE":None}),"bad_policy_digest":run(patch={"OG_HISTORY_POLICY_SHA256":"f"*64}),
            "same_pin_later_requested_seq":run(seq="26"),"same_pin_later_seen_instant":run(instant="2026-03-03T00:00:00Z"),
            "wrong_book":run(scope="B"),"missing_closed_export":run(patch={"OG_HISTORY_CLOSED_EXPORT":str(data/"missing.sqlite")}),
            "bad_closed_export_digest":run(patch={"OG_HISTORY_EXPORT_SHA256":"f"*64})}
        req(rr["authorized"]["status"]=="reported_evidence" and rr["authorized"]["item_count"]>0,"positive route failed")
        req(rr["open_foreign_id"]["status"]=="no_matching_visible_evidence" and rr["open_foreign_id"]["item_count"]==0,"foreign source escaped scope")
        req(all(r["code"]==2 for k,r in rr.items() if k not in ("authorized","open_foreign_id")),"did not fail closed")
        req((sha(policy),sha(image))==(POLICY,DATA),"export or checkpoint changed")
        return {"schema":"og.historical-public-wheel-acceptance/1","wheel":wh.name,"module_sha256":module_sha,
            "distribution_guide":doc,"imported_from_wheel":True,"research_package_importable":False,"ordinary_runtime_package_roots":["built wheel","third-party site-packages; no site/.pth initialization"],
            "network_and_file_writes_denied_to_reader":True,"request_outputs":rr}
if __name__=="__main__":print(json.dumps(main(),indent=2))
