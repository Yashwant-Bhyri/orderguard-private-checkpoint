"""Independent-process reproducibility runner, plus SQLite temporal cross-check."""
import hashlib, json, os, sqlite3, subprocess, sys, tempfile
from datetime import datetime,timezone
from pathlib import Path

HERE=Path(__file__).resolve().parent
def file_sha(f): return hashlib.sha256(f.read_bytes()).hexdigest()
def run(*argv):
    return subprocess.check_output([sys.executable,"-B",*map(str,argv)],cwd=HERE,text=True)
def check(cond,text):
    if not cond: raise RuntimeError(text)

def sql_cross_check(folder,corrected):
    """Independent implementation, no imports from either fixture module and no oracle.json reads."""
    rows=[json.loads(l) for l in (folder/"timeline.jsonl").read_text().splitlines()]
    with sqlite3.connect(":memory:") as db:
        db.execute("CREATE TABLE facts(t TEXT,b TEXT,r TEXT, s INTEGER, cut TEXT, lo TEXT, hi TEXT, amount INTEGER)")
        db.executemany("INSERT INTO facts VALUES (?,?,?,?,?,?,?,?)",[
            (r["tenant"],r["book"],r["source_id"],r["fixture_seq"],r["commit_at"],r["data"]["effective_from"],
             r["data"]["effective_until"],r["data"]["value"]) for r in rows if r["kind"]=="reference"])
        for ten,book,cut,expected in [
            ("T00","A","2027-02-18T12:00:00Z",25), ("T00","A","2027-02-20T12:00:00Z",25),
            ("T00","A","2027-02-20T12:00:01Z",15 if corrected else 25),("T00","B","2027-02-21T12:00:00Z",25),
            ("T01","A","2027-02-21T12:00:00Z",81), ("T01","B","2027-02-21T12:00:00Z",None)]:
            row=db.execute("""SELECT amount FROM facts WHERE (t,b,r)=(?,?,'REF-1') AND cut<=?
                          AND lo<=? AND ?<hi ORDER BY s DESC LIMIT 1""",
                           (ten,book,cut,"2027-02-16T12:00:00Z","2027-02-16T12:00:00Z")).fetchone()
            got=None if row is None else row[0]
            check(got==expected,f"independent SQL mismatch at {(ten,book,cut,got,expected)}")
    return 6

def reproduce():
    records=[];all_digests=set()
    with tempfile.TemporaryDirectory(dir=HERE) as td:
        root=Path(td)
        for suffix in "ABC":
            for corrected in (True,False):
                seed="og-memory-cert-v1/"+suffix;digests=[];artifact_counts=[];sql=[];n_groups=[]
                for attempt in range(2):
                    dest=root/f"{suffix}-{corrected}-{attempt}"
                    run("generate.py",dest,"--seed",seed,*([] if corrected else ["--twin"]))
                    m=json.loads((dest/"fixture-manifest.json").read_bytes())
                    digests.append({name:file_sha(dest/name) for name in ("timeline.jsonl","expected.json","fixture-manifest.json")})
                    outcome=json.loads(run("verify.py",dest))
                    check(outcome["timeline_sha256"]==digests[-1]["timeline.jsonl"],"verifier/artifact disagreement")
                    sql.append(sql_cross_check(dest,corrected));n_groups.append(outcome["assertion_groups"])
                    artifact_counts.append(m["rows"])
                check(digests[0]==digests[1] and n_groups[0]==n_groups[1] and artifact_counts[0]==artifact_counts[1],"replay mismatch")
                all_digests.add(digests[0]["timeline.jsonl"])
                records.append(dict(seed=seed,variant="correction" if corrected else "no-correction",rows_per_replay=artifact_counts[0],
                                    timeline_sha256=digests[0]["timeline.jsonl"],manifest_sha256=digests[0]["fixture-manifest.json"],
                                    expected_sha256=digests[0]["expected.json"],distinct_python_generations=2,exact_repeat=True,
                                    group_checks_per_replay=n_groups[0],independent_sql_checks_per_replay=sql[0]))
    check(len(all_digests)==6,"expected distinct inputs across the six variants")
    print(json.dumps({"status":"PASS: scoped fixture-only", "observed_at_utc":datetime.now(timezone.utc).isoformat(),
           "inputs":"synthetic nonsecret development scenarios only","independent_process_replays":12,"distinct_scenarios":6,
           "sampled_range":"D000 through D078; not the full 181-day operational trace", "python":sys.version.split()[0],
           "sqlite":sqlite3.sqlite_version,"network_or_gpu":False,
           "full_scale_capacity":"UNMEASURED", "product_implementation":"NOT_RUN", "cases":records},indent=2))

if __name__=="__main__": reproduce()
