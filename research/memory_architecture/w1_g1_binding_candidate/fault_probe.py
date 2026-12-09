"""Independent process/SQLite failure-injection checks for isolated scalar local prototype; no candidate import."""
import hashlib,json,sqlite3,subprocess,sys,tempfile,time
from pathlib import Path
HERE=Path(__file__).resolve().parent
with tempfile.TemporaryDirectory() as d:
    db=Path(d)/"fixture.sqlite"
    cmd=[sys.executable,"-B",str(HERE/"candidate.py"),str(db)]
    s={"tenant":"T","book":"A"}
    def call(role,q,code=0):
        p=subprocess.run(cmd+[role],input=json.dumps({**s,**q})+"\n",capture_output=True,text=True,timeout=5)
        assert p.returncode==code,(p.stderr,p.stdout);return json.loads(p.stdout)
    def counts():
        x=sqlite3.connect(str(db))
        try:return [x.execute("SELECT count(*) FROM "+t).fetchone()[0] for t in ("decisions","reservations")]+list(x.execute("SELECT pending_gen,reserved_cents FROM scopes").fetchone())
        finally:x.close()
    call("admin",dict(op="init",incarnation="i",cap_cents=1000,position_cents=0,now_ms=3))
    call("admin",dict(op="authority",active=True));call("admin",dict(op="quote",price_cents=100,asof_ms=2,max_age_ms=10))
    req={"request_id":"U","units":4,"expected":call("read",{})["vector"],"evidence_ref":None}
    result=[]
    def trigger(sql):
        c=sqlite3.connect(str(db)); c.execute(sql); c.commit(); c.close()
    # The candidate writes receipt first, then amount row, then aggregate. Faults test the
    # gaps on a throwaway schema only. They model SQL errors, not power loss or fsync damage.
    for step,table,action in [("after-decision","reservations","INSERT"),("after-reservation","scopes","UPDATE")]:
        trigger("CREATE TRIGGER local_fault BEFORE "+action+" ON "+table+" BEGIN SELECT RAISE(ABORT,'injected');END")
        x=call("admit",req,2);snap=counts()
        assert x["status"]=="error" and snap==[0,0,0,0],(x,snap)
        trigger("DROP TRIGGER local_fault");result.append({"fault":step,"committed_counts":snap})
    # Consumer forgets a response. Keep stdin open to keep the process alive. Do not read stdout.
    child=subprocess.Popen(cmd+["admit"],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True)
    child.stdin.write(json.dumps({**s,**req})+"\n");child.stdin.flush()
    until=time.monotonic()+5
    while counts()!=[1,1,1,400] and time.monotonic()<until:time.sleep(.005)
    assert counts()==[1,1,1,400]
    child.kill();child.wait(timeout=3);child.stdout.close();child.stdin.close();child.stderr.close()
    # Fresh process + changed external condition must return the committed historical receipt, not permission.
    call("admin",dict(op="authority",active=False))
    x=call("admit",req)
    assert x["status"]=="replayed" and x["verdict"]=="ALLOW" and x["new_reservation"] is False and x["state"]["active"] is False
    assert x["receipt"]["checked_active"] is True and counts()==[1,1,1,400]
    result.append({"fault":"consumer never read committed response; producer killed; authority now inactive",
                   "historical_verdict":x["verdict"],"new_reservation":x["new_reservation"],"committed_counts":counts()})
    print(json.dumps({"scope":"local SQL-error rollback and lost-consumer-response; not native service or power-loss certification",
                      "candidate_sha256":hashlib.sha256((HERE/"candidate.py").read_bytes()).hexdigest(),"pass":True,"checks":result},indent=2))
