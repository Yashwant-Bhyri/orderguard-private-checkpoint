"""G1a read-only evidence of distinct native domains. No cross-domain write."""
import argparse,hashlib,json,os,shutil,sqlite3,subprocess,sys,tempfile
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
p=argparse.ArgumentParser()
p.add_argument("--artifacts",type=Path,help="MUST be absent; preserve synthetic DBs and all results")
args=p.parse_args()
tmp=None
if args.artifacts:
    out=args.artifacts.resolve();out.mkdir(mode=0o700,parents=True,exist_ok=False)
else:
    tmp=tempfile.TemporaryDirectory();out=Path(tmp.name)
env={"PATH":os.environ["PATH"],"HOME":str(out),"TMPDIR":str(out),"PYTHONDONTWRITEBYTECODE":"1","TSX_DISABLE_CACHE":"1",
     "NODE_PATH":str(ROOT.parent/"orderguard"/"node_modules")}
node=shutil.which("node"); py=sys.executable
rows={}
def run(k,cmd):
    p=subprocess.run(cmd,text=True,capture_output=True,env=env,cwd=HERE,timeout=20)
    if p.returncode: raise RuntimeError(k+": "+p.stderr)
    row=json.loads(p.stdout);rows[k]=row
    return row
def mem(op): return run("memory_"+op,[py,"-B",str(HERE/"memory_probe.py"),str(out/"memory.sqlite"),op])
def native(op,file="paper.sqlite"): return run("native_"+op,[node,str(HERE/"native_probe.cjs"),str(out/file),op])
m1=mem("seed")
r1=native("seed")
r2=native("observe")
assert r1["verify"]["head"]==r2["verify"]["head"]
m2=mem("correct");m3=mem("reopen")
assert m1["log_head"]!=m2["log_head"]==m3["log_head"]
assert m1["current"]["dollars"]==1000 and m3["current"]["dollars"]==400
assert m3["as_of"]==m1["current"] and m3["original_document_sha256"]==m1["original_document_sha256"]
# Fresh process observes original held order at same ledger head after independent correction.
r3=run("native_after_memory_correction",[node,str(HERE/"native_probe.cjs"),str(out/"paper.sqlite"),"observe"])
assert r1["verify"]["head"]==r3["verify"]["head"] and r1["orders"]==r3["orders"]
rbad=native("wrong");r4=native("revoke");r5=native("reopen");r6=native("disjoint","paper-b.sqlite")
assert r4["verify"]["head"]==r5["verify"]["head"] and r4["usedUsd"]==r5["usedUsd"]==0
assert r3["usedUsd"]==600 and r6["usedUsd"]==400
assert len({r["pid"] for r in rows.values()})==len(rows)
def cols(file,table):
    # Every child owning this file already closed it. No concurrent writer or uncheckpointed WAL.
    wal=out/(file+"-wal")
    assert not wal.exists() or wal.stat().st_size==0
    db=sqlite3.connect((out/file).as_uri()+"?mode=ro&immutable=1",uri=True)
    try: return [x[1] for x in db.execute("pragma table_info("+table+")")]
    finally: db.close()
sources=["python/orderguard_memory/store.py","receiver/core/receiver-core.ts","receiver/core/ledger-verify.ts","receiver/core/valuation.ts"]
result={"protocol":"g1a-domain-feasibility/1","scope":"separate synthetic fixture controls; no provider or real orders",
        "outcome":"independent_physical_domains_pass__joint_admission_blocked",
        "observations":rows,"native_order_columns":cols("paper.sqlite","orders"),
        "native_event_columns":cols("paper.sqlite","events"),"memory_log_columns":cols("memory.sqlite","log"),
        "code_sha256":{str(f):hashlib.sha256((ROOT/f).read_bytes()).hexdigest() for f in sources},
        "own_sha256":{f:hashlib.sha256((HERE/f).read_bytes()).hexdigest() for f in ("PROTOCOL.md","memory_probe.py","native_probe.cjs","run.py")}}
(out/"result.json").write_text(json.dumps(result,indent=2)+"\n")
print(json.dumps(result,indent=2))
if tmp: tmp.cleanup()
