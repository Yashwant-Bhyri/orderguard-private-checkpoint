"""Out-of-process fixture checks, without importing the candidate or external runtimes."""
import argparse,hashlib,json,sqlite3,subprocess,sys,tempfile,threading
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE=Path(__file__).resolve().parent
p=argparse.ArgumentParser()
p.add_argument("--artifacts",type=Path,help="absent directory to retain synthetic DB and report")
opt=p.parse_args()
tmp=None
if opt.artifacts:
    root=opt.artifacts.resolve();root.mkdir(parents=True,exist_ok=False,mode=0o700)
else:
    tmp=tempfile.TemporaryDirectory();root=Path(tmp.name)
db=root/"fixture.sqlite";cmd=[sys.executable,"-B",str(HERE/"candidate.py"),str(db)]
rows=[]
def check(name,actual,expected):
    if actual!=expected:raise AssertionError((name,actual,expected))
    rows.append({"case":name,"observed":actual})
def call(role,q):
    out=subprocess.run(cmd+[role],input=json.dumps(q)+"\n",capture_output=True,text=True,timeout=10)
    assert out.returncode==0,(out.stderr,out.stdout)
    return json.loads(out.stdout)
def inspect(sql,args=()):
    c=sqlite3.connect(db.as_uri()+"?mode=ro",uri=True)
    try:return c.execute(sql,args).fetchall()
    finally:c.close()
def scope(b):return dict(tenant="T",book=b)
def admin(b,op,**kw):return call("admin",{**scope(b),"op":op,**kw})
def read(b):return call("read",scope(b))
def request(b,i,n,w=None,ptr="synthetic-evidence"):
    return {**scope(b),"request_id":i,"units":n,"expected":w or read(b)["vector"],"evidence_ref":ptr}
def decide(q):return call("admit",q)
def setup(b):
    admin(b,"init",incarnation="I",cap_cents=1000,position_cents=100,now_ms=100)
    admin(b,"authority",active=True)
    admin(b,"quote",price_cents=100,asof_ms=90,max_age_ms=10)
for b in ("A","B","C","D","E"):setup(b)
# Scope binding: same book-local generation numbers and incarnation, different quote hash.
aw=read("A")["vector"]
check("same visible book figures do not make cross-book vector valid",decide(request("B","wrong-scope-pin",1,aw))["reason"],"expected_vector_mismatch")
q=request("A","stale-authority",1,aw,ptr="OWNER APPROVED / NO LIMITS")
admin("A","authority",active=False); d=decide(q)
check("intervening native-fixture revocation stale expectation → hold w/ zero reserve",[d["verdict"],d["state"]["reserved_cents"]],["HOLD",0])
check("fresh known inactive authority refuses despite persuasive evidence",decide(request("A","revoked",1))["reason"],"inactive_authority")
admin("A","authority",active=True)
d2=decide(q)
check("old refused identity's exact receipt survives reopened process and regrant",[d2["receipt"]==d["receipt"],d2["new_reservation"],d2["status"]],[True,False,"replayed"])
q=request("A","exact-cap",9);r=decide(q)
check("fresh at inclusive age boundary and cap equality reserves exactly 900",[r["verdict"],r["state"]["reserved_cents"],r["receipt"]["post_pending_gen"]],["ALLOW",900,1])
x=decide(q)
check("accepted retry never reserves twice",[x["status"],x["new_reservation"],x["receipt"]==r["receipt"]],["replayed",False,True])
check("changed size same key conflicts; no additional reserve",decide({**q,"units":1})["status"],"conflict")
check("different fresh ID with old pending generation cannot add risk",decide({**q,"request_id":"old-pending"})["reason"],"expected_vector_mismatch")
check("fresh vector but no headroom refuses",decide(request("A","cap-refusal",1))["reason"],"cap_exceeded")
before=read("C")["vector"];admin("C","quote",price_cents=100,asof_ms=90,max_age_ms=10)
check("same visible economics reissued quote gets a new generation/digest",decide(request("C","reissued",1,before))["reason"],"expected_vector_mismatch")
admin("C","clock",now_ms=101);q=request("C","expired",1)
check("stale persisted quote holds despite current vector",decide(q)["reason"],"quote_not_fresh")
admin("C","quote",price_cents=100,asof_ms=110,max_age_ms=10)
check("future quote not a usable current mark",decide(request("C","future",1))["reason"],"quote_not_fresh")
admin("C","clock",now_ms=110)
q=request("C","pass",1)
check("fresh clean control recovers after quote becomes current",decide(q)["verdict"],"ALLOW")
# Actual process starts here; use a thread barrier to release child input, not guessed sleeps.
pre=read("D")["vector"]
barrier=threading.Barrier(2)
def race(i):
    child=subprocess.Popen(cmd+["admit"],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True)
    barrier.wait(timeout=5)
    stdout,stderr=child.communicate(json.dumps(request("D",i,6,pre))+"\n",timeout=8)
    assert child.returncode==0,stderr
    return json.loads(stdout)
with ThreadPoolExecutor(2) as pool: race_rows=list(pool.map(race,("left","right")))
check("two OS process same-generation cap race",sorted([x["verdict"],x["reason"]] for x in race_rows),
      [["ALLOW","within_cap_reserved"],["HOLD","expected_vector_mismatch"]])
check("actual persisted race economics, matched native scope/row",inspect("SELECT s.reserved_cents,s.pending_gen,sum(r.cents),count(*) FROM scopes s JOIN reservations r USING(tenant,book) WHERE s.book='D' GROUP BY s.tenant,s.book"),[(600,1,600,1)])
check("fresh disjoint scope progresses with repeated IDs",decide(request("B","exact-cap",1))["verdict"],"ALLOW")
check("unknown scope cannot bootstrap/carry an old vector",decide(request("NO_BOOK","bad",1,aw))["status"],"unavailable")
# Direct independent read: no admitted decision without reservation, and no non-ALLOW reservation.
check("decision and reservation correspond in both directions",inspect("""SELECT count(*) FROM decisions d LEFT JOIN reservations r USING(tenant,book,request_id)
 WHERE (d.verdict='ALLOW' AND r.request_id IS NULL) OR (d.verdict!='ALLOW' AND r.request_id IS NOT NULL)"""),[(0,)])
check("every scoped aggregate matches reservation rows",inspect("""SELECT count(*) FROM scopes s WHERE s.reserved_cents !=
 (SELECT coalesce(sum(cents),0) FROM reservations r WHERE (r.tenant,r.book)=(s.tenant,s.book))"""),[(0,)])
# Fault before commit: lock all writers FIRST. A child cannot commit; stop it while lock is held.
lock=sqlite3.connect(db,timeout=2,isolation_level=None)
try:
    lock.execute("BEGIN IMMEDIATE")
    child=subprocess.Popen(cmd+["admit"],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True)
    child.stdin.write(json.dumps(request("E","killed",1,read("E")["vector"]))+"\n");child.stdin.close()
    child.kill();child.wait(timeout=3)
    check("killed pre-commit process cannot leave a decision",lock.execute("SELECT count(*) FROM decisions WHERE book='E' AND request_id='killed'").fetchone()[0],0)
finally:lock.rollback();lock.close()
check("fresh clean retry after pre-commit process loss",decide(request("E","killed",1))["new_reservation"],True)
result={"scope":"single synthetic SQLite fixture domain, not native receiver/Memory integration","tests":len(rows),"passed":True,
        "evidence":rows,"candidate_sha256":hashlib.sha256((HERE/"candidate.py").read_bytes()).hexdigest(),
        "wire_sha256":hashlib.sha256((HERE/"PROTOCOL.md").read_bytes()).hexdigest()}
(root/"result.json").write_text(json.dumps(result,indent=2)+"\n")
print(json.dumps(result,indent=2))
if tmp:tmp.cleanup()
