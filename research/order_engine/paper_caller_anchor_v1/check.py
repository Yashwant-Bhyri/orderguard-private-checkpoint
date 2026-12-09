"""Genuine subprocess exits/race/restart. Writable files confined to one fresh temporary directory."""
from pathlib import Path
from tempfile import TemporaryDirectory
import hashlib
import json
import shutil
import sqlite3
import subprocess
import sys

HERE=Path(__file__).resolve().parent
CLI=[sys.executable,"-B",str(HERE/"cli.py")]
def run(*a):
    r=subprocess.run([*CLI,*map(str,a)],capture_output=True,check=True)
    return json.loads(r.stdout)

def go(root):
    file=root/"attempt.sqlite"; config=root/"operator.json"
    ticket=run("provision",file);config.write_text(json.dumps(ticket))
    pristine=root/"before-claim.sqlite"; shutil.copyfile(file,pristine)
    def recovery(path=file,enroll=config):return run("recover",path,"--enrollment",enroll)
    def unknown(read,reason):
        assert read["caller"]["reason"]==reason and read["caller"]["anchor"] is read["local_record"] is None
        assert read["native_read_count"]==0 and not read["may_resend"] and read["original_ack"] is None
    unknown(recovery(),"no_anchored_attempt_at_this_read")
    unknown(recovery(root/"missing.sqlite"),"caller_store_unavailable")
    assert not (root/"missing.sqlite").exists()
    crash=subprocess.run([*CLI,"capture-crash",str(file),"--enrollment",str(config)],capture_output=True)
    assert crash.returncode==73 and not crash.stdout
    from_hash=hashlib.sha256(file.read_bytes()).hexdigest()
    positive=recovery(); anchor=positive["caller"]["anchor"]
    assert positive["source_read"]=="matching_paper_record_at_pinned_cut" and positive["native_read_count"]==1
    assert anchor["action"]==dict(symbol="SYN",side="buy",quantity=40,limit_price=10.0) and anchor["enrollment"]==ticket
    assert positive["local_record"]["native_status"]=="held" and positive["local_record"]["order_residual_reserved_cents"]==40000
    assert positive["local_record"]["caused_by_this_capture"]=="not_established"
    assert all(positive[k] is None for k in ("venue_outcome","original_ack","remaining_working_units"))
    assert not positive["may_resend"]
    assert hashlib.sha256(file.read_bytes()).hexdigest()==from_hash

    replay=run("capture",file,"--enrollment",config)
    assert replay["caller_capture"]=="already_anchored_reconcile_only" and replay["sdk_type"]=="OutcomeUnconfirmed"
    conflict=run("capture",file,"--enrollment",config,"--capture-units","39")
    assert conflict["caller_capture"]=="original_key_or_material_conflict"
    assert hashlib.sha256(file.read_bytes()).hexdigest()==from_hash and recovery()==positive
    unknown(recovery(pristine),"no_anchored_attempt_at_this_read")
    rotated=root/"other_generation.json"
    rotated.write_text(json.dumps({**ticket,"receiver_epoch":"fictional/new-epoch"}))
    unknown(recovery(enroll=rotated),"caller_scope_or_generation_mismatch")
    unknown(recovery(enroll=root/"absent-issuer.json"),"caller_enrollment_required")
    corrupt=root/"tampered.sqlite";shutil.copyfile(file,corrupt)
    d=sqlite3.connect(corrupt)
    line,=d.execute("SELECT anchor FROM attempt").fetchone();alter=json.loads(line);alter["action"]["quantity"]=39
    ln=json.dumps(alter,sort_keys=True,separators=(",",":"))
    d.execute("UPDATE attempt SET anchor=?,digest=?",(ln,hashlib.sha256(ln.encode()).hexdigest()));d.commit();d.close()
    unknown(recovery(corrupt),"original_key_or_material_conflict")

    # Competing real interpreters start with one pristine, separate disposable store.
    racedb=root/"race.sqlite"; racecfg=root/"race.json";racecfg.write_text(json.dumps(run("provision",racedb)))
    args=[*CLI,"capture",str(racedb),"--enrollment",str(racecfg)]
    procs=[subprocess.Popen(args,stdout=subprocess.PIPE,stderr=subprocess.PIPE) for _ in range(2)]
    results=[json.loads(p.communicate(timeout=15)[0]) for p in procs]
    assert all(p.returncode==0 for p in procs)
    assert sorted(x["caller_capture"] for x in results)==["already_anchored_reconcile_only","new_anchor_committed"]
    assert all(x["sdk_type"]=="OutcomeUnconfirmed" and not x["may_resend"] for x in results)
    d=sqlite3.connect(racedb.as_uri()+"?mode=ro",uri=True)
    assert d.execute("SELECT count(*) FROM attempt").fetchone()==(1,); d.close()
    return {"new_interpreter_after_hard_exit":True,"recovery_reconstructed_40_from_caller_anchor":True,
            "source_in_separate_closed_fixture":"held","saved_during_recovery":False,
            "competing_interpreters":2,"persisted_anchor_rows_after_contention":1,
            "missing_stale_conflicting_controls_withheld_native_read":True,"transport_calls":0}

if __name__=="__main__":
    with TemporaryDirectory(prefix="og-paper-restart-") as td:print(json.dumps(go(Path(td)),indent=2))
