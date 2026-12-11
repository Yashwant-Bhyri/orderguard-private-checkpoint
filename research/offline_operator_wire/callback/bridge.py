"""Instrument the unmodified recipient's actual byte reads and visible stdout in this one invocation."""
from concurrent.futures import ThreadPoolExecutor
import base64
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys

def read_pipe(fd,limit):
    with os.fdopen(fd,'rb') as stream:
        raw=stream.read(limit+1)
    if len(raw)>limit: raise ValueError("oversize witness")
    return raw

def main():
    cli, enrollment, pin, run, receipt, ticket = sys.argv[1:]
    raw=sys.stdin.buffer.read(65537)
    if not 0<len(raw)<=65536: raise ValueError("invalid transport size")
    tr,tw=os.pipe(); br,bw=os.pipe()
    with ThreadPoolExecutor(max_workers=2) as pool:
        trace=pool.submit(read_pipe,tr,1024); ingress=pool.submit(read_pipe,br,65536)
        try:
            with subprocess.Popen([sys.executable,"-I","-S","-B",cli,"--enrollment",enrollment,"--enrollment-sha256",pin,
                "--run-id",run,"--trace-fd",str(tw),"--accepted-ingress-fd",str(bw)],stdin=subprocess.PIPE,
                stdout=subprocess.PIPE,stderr=subprocess.PIPE,pass_fds=(tw,bw)) as p:
                try: stdout,stderr=p.communicate(raw,timeout=8)
                except subprocess.TimeoutExpired:
                    p.kill();p.communicate();raise
        finally:
            os.close(tw);os.close(bw)
        t=json.loads(trace.result()); accepted=ingress.result()
    if stderr or t!={"run_id":run,"input_sha256":hashlib.sha256(raw).hexdigest(),"bytes_read":len(raw)}:
        raise ValueError("missing portable recipient ingress witness")
    if not 0 < len(stdout) <= 65536: raise ValueError("invalid child stdout size")
    display=json.loads(stdout)
    if p.returncode==0:
        if accepted!=raw or display.get("schema")!="og.system-one-recipient.display/v1":
            raise ValueError("accepted bytes or display mismatch")
    elif not(p.returncode==2 and not accepted and display=={"status":"WITHHELD_UNVERIFIED","authorizes_action":False}):
        raise ValueError("invalid refusal")
    row={"run_id":run,"pid":p.pid,"ingress":t,"accepted_ingress_equal":accepted==raw,"exit":p.returncode,
         "stdout_sha256":hashlib.sha256(stdout).hexdigest(),"display":display,
         "ticket":ticket,"raw_stdout_b64":base64.b64encode(stdout).decode("ascii"),
         "stdout_bytes":len(stdout),"accepted_ingress_bytes":len(accepted)}
    with Path(receipt).open("x") as f:json.dump(row,f)
    sys.stdout.buffer.write(stdout)

if __name__=="__main__":main()
