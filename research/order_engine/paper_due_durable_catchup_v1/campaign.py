"""Owner-only single capture on private local files. No notifications or native ledger mutations."""
import argparse, hashlib, json, os, shutil, signal, sqlite3, subprocess, sys, tempfile, time, uuid
from pathlib import Path
D=Path(__file__).resolve().parent
from runner import SCOPE, BEFORE
T0="2030-02-02T16:00:00Z"; DUE_PLUS="2030-02-04T10:00:00Z"; T_ACK="2030-02-04T10:05:00Z"; T_FINAL="2030-02-05T09:00:00Z"
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def state(p):
    with sqlite3.connect(p.resolve().as_uri()+"?mode=ro&immutable=1",uri=True) as db:
        hist=[dict(zip(("seq","kind","occurrence_id","observed_at","recorded_at"),t)) for t in db.execute("SELECT seq,kind,occurrence_id,observed_at_utc,recorded_at_utc FROM history ORDER BY seq")]
        count=db.execute("SELECT count(*),count(ack_seq) FROM attention").fetchone()
    return {"file_sha256":sha(p),"history":hist,"occurrence_count":count[0],"ack_count":count[1]}
def run(artifact=None):
    with tempfile.TemporaryDirectory(prefix="og-attention-private-") as private:
        home=Path(private);f=home/"accountability.json";src=D.parent/"paper_due_after_receiver_gap_v1/before.accountability.json"
        shutil.copyfile(src,f);assert sha(f)==BEFORE
        incarnation=str(uuid.uuid4())
        (home/"installation.json").write_text(json.dumps({"scope":SCOPE,"incarnation":incarnation},sort_keys=True))
        env={k:os.environ[k] for k in ("PATH","TMPDIR") if k in os.environ};env["PYTHONDONTWRITEBYTECODE"]="1"
        clock=home/"fixture-clock-utc";db=home/"attention.sqlite";cuts={};runs={}
        def set_time(t):clock.write_text(t+"\n")
        def argv(op,scope=SCOPE,inc=incarnation,oid=None):return [sys.executable,"-B",str(D/"runner.py"),op,str(home),scope,inc]+([oid] if oid else [])
        def cmd(name,op,fail=False,**opts):
            proc=subprocess.run(argv(op,**opts),stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env=env,timeout=12)
            assert proc.returncode==(2 if fail else 0),(proc.returncode,proc.stderr,proc.stdout)
            v=json.loads(proc.stdout);assert v["ok"]== (not fail)
            runs[name]=v;return v
        def cut(name):
            cuts[name]=state(db)
            if artifact:shutil.copyfile(db,artifact/(name+".sqlite"))
        set_time(T0);cmd("provision","init")
        # Real process initialized, made one pre-due scan and is still alive waiting for its next tick.
        live=subprocess.Popen(argv("watch"),env=env,stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True)
        try:
            runs["live_before_due"]=json.loads(live.stdout.readline())
            assert runs["live_before_due"]["state"]=="not_due" and runs["live_before_due"]["pid"]==live.pid and live.poll() is None
            cut("before_shutdown")
            os.kill(live.pid,signal.SIGKILL)
            rc=live.wait(timeout=12);assert rc==-signal.SIGKILL
        finally:
            if live.poll() is None:live.kill();live.wait()
            live.stdin.close();live.stdout.close();live.stderr.close()
        start_gap=time.monotonic_ns()
        set_time("2030-02-03T09:00:01Z");time.sleep(.14);set_time(DUE_PLUS)
        # Only this test controller changes the synthetic clock. The process that would do review work is gone.
        assert live.returncode==-signal.SIGKILL
        cut("while_down");assert cuts["while_down"]==cuts["before_shutdown"] and cuts["while_down"]["occurrence_count"]==0
        stopped_ns=time.monotonic_ns()-start_gap
        recovered=cmd("first_restart","startup");pending=recovered["pending_ids"];assert recovered["new_occurrences"]==1 and len(pending)==1
        oid=pending[0];cut("caught_unacked")
        assert cmd("wrong_scope_ack","ack",scope="unrelated-paper-owner",oid=oid,fail=True)["reason"]=="scope_or_incarnation_mismatch"
        assert cmd("wrong_generation_ack","ack",inc=str(uuid.uuid4()),oid=oid,fail=True)["reason"]=="scope_or_incarnation_mismatch"
        assert cmd("wrong_occurrence_ack","ack",oid="0"*64,fail=True)["reason"]=="no_matching_pending_occurrence"
        assert state(db)==cuts["caught_unacked"]
        restart=cmd("restart_before_ack","startup");assert restart["pending_ids"]==[oid] and restart["new_occurrences"]==0
        set_time(T_ACK);ack=cmd("first_local_ack","ack",oid=oid);assert ack["new_ack"]
        cut("after_ack")
        assert not cmd("repeat_same_ack","ack",oid=oid)["new_ack"] and state(db)==cuts["after_ack"]
        set_time(T_FINAL);last=cmd("restart_after_ack","startup");assert last["state"]=="already_acknowledged" and last["pending_ids"]==[] and not last["new_occurrences"]
        cut("final_restart");assert [h["kind"] for h in cuts["final_restart"]["history"]]==["enrolled","identified","acknowledged"]
        assert sha(f)==BEFORE
        if artifact:
            shutil.copyfile(f,artifact/"accountability.json");shutil.copyfile(home/"installation.json",artifact/"installation.json")
        return {"schema":"og.paper-attention-catchup-capture/1","scope":SCOPE,"incarnation":incarnation,"source_sha256":BEFORE,
            "terminated_and_reaped_worker":{"pid":live.pid,"method":"SIGKILL","wait_returncode":rc,
            "measured_real_runner_absence_ns_before_restart":stopped_ns,
            "synthetic_clock_updates_while_no_runner":["2030-02-03T09:00:01Z",DUE_PLUS]},
            "runs":runs,"cuts":cuts,"source_remote_read_or_venue":False,"notification_sent_or_business_duty_closed":False}
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--retain-new",type=Path);p.add_argument("--json",action="store_true");a=p.parse_args()
    if a.retain_new:
        a.retain_new.mkdir(mode=0o700,parents=False,exist_ok=False)
    result=run(a.retain_new)
    if a.retain_new:(a.retain_new/"capture.json").write_text(json.dumps(result,indent=2,sort_keys=True)+"\n")
    if a.json:print(json.dumps(result,indent=2,sort_keys=True))
    else:
        print("The paper timer was killed before the review was due. Nothing was queued while it was down.")
        print("The first fresh startup after the deadline found one open review. Another startup before acknowledgement offered exactly the same review, not a second one.")
        print("After local acknowledgement, a further fresh startup offered none. Wrong scope, generation and occurrence could not acknowledge it. The business duty stayed open; no owner notification or order was sent.")
