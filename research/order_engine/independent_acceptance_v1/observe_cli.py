"""Test-only independent observations of Python sqlite SQL and process/socket attempts.
Pass a local CLI and args after the output file. This is not a general sandbox, nor
does it detect all possible I/O mechanisms or prove what a real venue received.
"""
import json
from pathlib import Path
import subprocess
import runpy
import sqlite3
import sys

def main():
    output, entry, *args = sys.argv[1:]
    entry = Path(entry).resolve()
    original = sqlite3.connect
    traces, connects, processes, children = [], [], [], []
    run = subprocess.run
    def wrapped_run(cmd, *pargs, **kwargs):
        data = kwargs.get("input",b"")
        try: envelope = json.loads(data)
        except (ValueError,TypeError): envelope = None
        children.append({"command":[Path(x).name if "/" in str(x) else x for x in cmd],
                         "stdin_fixture_json":envelope})
        return run(cmd,*pargs,**kwargs)
    subprocess.run=wrapped_run
    def hook(name, args):
        if name in ("socket.connect","subprocess.Popen","os.system","os.posix_spawn"):
            processes.append(name)
    def connect(*a,**kw):
        db = original(*a,**kw)
        target = str(a[0] if a else kw["database"])
        connects.append({"database":target.split("/")[-1],"uri":kw.get("uri",False)})
        db.set_trace_callback(traces.append)
        return db
    sys.addaudithook(hook)
    sqlite3.connect=connect
    sys.path.insert(0,str(entry.parent)); sys.argv=[str(entry)]+args
    try:
        runpy.run_path(str(entry),run_name="__main__")
    finally:
        Path(output).write_text(json.dumps({"connections":connects,"statements":traces,"wrapped_process_or_socket_attempts":processes,"child_commands":children},
                              sort_keys=True,indent=2)+"\n")
if __name__=="__main__":
    main()
