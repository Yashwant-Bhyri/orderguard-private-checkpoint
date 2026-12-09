"""Check the audit's observable-state assertions against intentionally broken temp copies."""
import json, subprocess, sys, tempfile
from pathlib import Path
HERE=Path(__file__).resolve().parent
candidate=(HERE.parent/'paper_risk_retry_candidate'/'candidate.py').read_text()
results=[]
for op,line in [('reserve','            if result in'),('receipt','            row=self.db.execute("SELECT qty,cumulative,terminal')]:
    assert candidate.count(line)==1
    with tempfile.TemporaryDirectory() as tmp:
        base=Path(tmp); h=base/HERE.name; m=base/'paper_risk_retry_candidate';h.mkdir();m.mkdir()
        (h/'audit.py').write_bytes((HERE/'audit.py').read_bytes())
        split='            self.db.execute("COMMIT")\n            self.db.execute("BEGIN IMMEDIATE")\n'
        (m/'candidate.py').write_text(candidate.replace(line,split+line))
        test=subprocess.run([sys.executable,'-B','-c','import audit,sys; audit.run_crash(sys.argv[1],"delete",sys.argv[2],"pre")',str(base/'test.db'),op],cwd=h,text=True,capture_output=True,timeout=15)
        mark='AssertionError: before abrupt death, independent reader:'
        if test.returncode!=1 or mark not in test.stderr:
            raise RuntimeError('broken transaction was not detected by observer: '+test.stderr)
        results.append({'temporary_split_transaction':op,'result':'rejected','where':'independent reader observed prematurely committed first write while writer still paused'})
print(json.dumps(results,indent=2))
