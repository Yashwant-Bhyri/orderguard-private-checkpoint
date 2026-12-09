"""Run the actual offline harness twice, require both exits and audit its emitted trace."""
import argparse
import hashlib
import json
from pathlib import Path
import sqlite3
import subprocess
import sys
from tempfile import TemporaryDirectory
from packet_gate import packet_audit
from trace_gate import audit, parse_file

HERE=Path(__file__).resolve().parent
HARNESS=HERE.parent/"w1_integrated_harness"/"harness.py"

def sha(p):
    h=hashlib.sha256()
    with p.open("rb") as f:
        for part in iter(lambda:f.read(65536),b""): h.update(part)
    return h.hexdigest()

def run(tape, timeout=60):
    with TemporaryDirectory(prefix="og-trace-fixture-") as tmp:
        runs=[]
        for run_id in range(2):
            p=Path(tmp)/str(run_id)
            archive=Path(tmp)/(str(run_id)+"-archive")
            with p.open("wb") as f:
                try:
                    r=subprocess.run([sys.executable,"-B",str(HARNESS),str(tape),"--artifacts",str(archive)],
                                     stdout=f,stderr=subprocess.DEVNULL,timeout=timeout,check=False)
                    state=r.returncode
                except subprocess.TimeoutExpired: state="timeout"
            report=audit(parse_file(tape),parse_file(p))
            try: packets=packet_audit(parse_file(p),archive/"proof.sqlite")
            except (sqlite3.Error,ValueError,TypeError,KeyError,AttributeError):
                packets={"pass":False,"errors":{"missing_or_invalid_synthetic_archive":1}}
            report["captured_evidence"]=packets
            if not packets["pass"]: report["pass"]=False; report["scoped_replay_sha256"]=None
            runs.append((state,report))
        exits=[x[0] for x in runs]
        report=runs[0][1]
        trace_ok=all(x[1]["pass"] for x in runs)
        digest=runs[1][1]["scoped_replay_sha256"]
        equal=trace_ok and report["scoped_replay_sha256"]==digest
        report.update({"candidate_exit_codes":exits,
                       "pass":equal and exits==[0,0],
                       "repeat":{"digest_equal_and_traces_valid":equal,"second_trace_valid":runs[1][1]["pass"],
                                 "second_errors":runs[1][1]["errors"],"second_sha256":digest},
                       "tape_sha256":sha(tape),"harness_entrypoint_sha256":sha(HARNESS),
                       "python_version":sys.version.split()[0]})
        return report

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("tape",type=Path)
    args=p.parse_args()
    try: result=run(args.tape)
    except (OSError,UnicodeError,ValueError,RecursionError): result={"pass":False,"errors":{"unreadable_or_invalid_json":1}}
    print(json.dumps(result,sort_keys=True,indent=2)); sys.exit(0 if result["pass"] else 1)
