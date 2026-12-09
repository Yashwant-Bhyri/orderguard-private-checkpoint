"""Behavioral controls, no financial state, database, SDK or request."""
from __future__ import annotations
import subprocess,sys,tempfile,time
from pathlib import Path
from barrier import arrive_and_wait,observe_and_release,setup

def main():
 with tempfile.TemporaryDirectory(prefix="og-rendezvous-control-") as d:
    base=Path(d);out={}
    for mode in ("normal","premature_exit","serialized"):
        bad=mode!="normal"
        p=base/mode;setup(p);procs={k:subprocess.Popen([sys.executable,'-B',__file__,str(p),k,mode if bad and k=='blue' else 'good']) for k in ('red','blue')}
        inspected=[]
        try:
            def inspect():
                assert not (p/'release.json').exists();inspected.append(True);return 'synthetic_marker_only'
            def check(fields):assert set(fields)=={'red','blue'} and all(v=={'kind':'no-economic-input'} for v in fields.values())
            try:r=observe_and_release(p,procs,inspect,check,timeout=0.7 if mode=="serialized" else 2)
            except (RuntimeError,TimeoutError):
                if not bad:raise
                assert not (p/'release.json').exists() and not inspected;out[mode]='refused; no release'
            else:
                assert not bad and r['both_replied_to_post_arrival_challenge'] and inspected==[True]
                assert all(v.wait(timeout=2)==0 for v in procs.values());out['positive']='both acknowledged while blocked; released'
        finally:
            for v in procs.values():
                if v.poll() is None:v.kill()
                v.wait()
    print(out)
if __name__=='__main__':
 if len(sys.argv)>1:
    if sys.argv[3]=='serialized':
        # Deliberately serial bug: second worker waits for release before entering.
        while not (Path(sys.argv[1])/'release.json').exists():time.sleep(.01)
    if sys.argv[3]!='premature_exit':arrive_and_wait(Path(sys.argv[1]),sys.argv[2],{'kind':'no-economic-input'})
 else:main()
