"""Author-owned synthetic smoke of the new boundary. Not a pickup or closed-suite replay."""
import hashlib
import json
import os
from pathlib import Path
import secrets
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
WIRE = lambda x: json.dumps(x, sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
SHA = lambda b: hashlib.sha256(b).hexdigest()
SCOPE = {"tenant": "fictional-binder", "book": "stockroom", "generation": "g7"}
REVIEW = "binding-review"
LEAF = "stitch-spacing"


def require(ok):
    if not ok:
        raise RuntimeError("author recipient smoke failed")


def build():
    sources = {}
    def packet(seq, n, action):
        cut = {"scope": SCOPE, "committed_seq": seq, "head_sha256": SHA(str(seq).encode()), "effective_tick": 25}
        rows = []
        for step, key, kind, quote in ((seq-1, LEAF, "revision", f"spacing {n} mm"),(seq, REVIEW, "decision", action)):
            body = "Échantillon / " + quote + " — reference only."
            offset = len("Échantillon / ".encode())
            ident = f"binder-{step}"
            sources[ident] = body
            rows.append({"arrival_id":ident,"producer":"binder","seq":step,"claim_key":key,"kind":kind,
                         "source_sha256":SHA(body.encode()),"quote":quote,"span_sha256":SHA(quote.encode()),
                         "start":offset,"end":offset+len(quote.encode())})
        p = {"schema":"orderguard.decision-memory.route/v1","status":"RESOLVED","authorizes_action":False,
             "cut":cut,"roots":[REVIEW],"required":rows,"optional":[],"optional_truncated":False}
        return {**p, "receipt_sha256":SHA(WIRE(p))}
    old = packet(4,19,"inspect old binding")
    new = packet(6,14,"inspect current binding")
    job = {"job_id":"fictional-stitching-review","notice_id":SHA(b"synthetic binding notice"),"job_status":"pending",
           "authorizes_action":False}
    positive = {**job,"status":"VERIFIED_PICKUP","historical_completion":{"status":"historical","receipt":old},
                "current_proof":new,"current_cut":new["cut"],"changed_source":new["required"][0]}
    gap = {**job,"status":"CURRENT_EVIDENCE_UNAVAILABLE","message":"current evidence unavailable"}
    receiver = {"schema":"og.system-one-pickup-receive.enrollment/v1","scope":SCOPE,"producer":"binder",
                "review":REVIEW,"dependency":LEAF,"job_id":job["job_id"],"notice_id":job["notice_id"],
                "current_cut":new["cut"],"historical_cut":old["cut"],"current_receipt_sha256":new["receipt_sha256"],
                "historical_receipt_sha256":old["receipt_sha256"]}
    return sources, positive, gap, receiver


def main():
    sources, positive, gap, recv = build()
    # Not an isolation attestation for other platforms. Also support plain POSIX smoke without the macOS sandbox.
    isolation = (["/usr/bin/sandbox-exec", "-p", "(version 1)(allow default)(deny network*)(deny file-write*)"]
                 if sys.platform == "darwin" else [])
    cli = [*isolation, sys.executable, "-I", "-B", str(HERE/"recipient.py")]
    base = {"scope":SCOPE,"review":REVIEW,"job_id":recv["job_id"],"notice_id":recv["notice_id"],"job_status":"pending",
            "authorizes_action":False,"evidence_only":True}
    deny = WIRE({"status":"WITHHELD_UNVERIFIED","authorizes_action":False})
    result = {}
    with tempfile.TemporaryDirectory() as tmp:
        folder=Path(tmp)
        def file(name,val):
            raw=WIRE(val)
            target=folder/(name+".json")
            target.write_bytes(raw)
            return target,SHA(raw)
        for name, payload in (("current",positive),("unavailable",gap)):
            verified=name=="current"
            frame=WIRE(payload)+b"\n"
            receiver_path,receiver_pin=file(name+"-up",{**recv,"wire_sha256":SHA(frame),"source_text":sources if verified else {}})
            # These two fixtures, including expected display and binding, are built independently before upstream execution.
            expected_view=WIRE({**base,"schema":"og.system-one-pickup-view/v1",**payload,
                                **({"source_byte_ranges_independently_checked":True} if verified else {})})
            run_id=secrets.token_hex(16)
            required=positive["current_proof"]["required"] if verified else []
            current_cut=positive["current_cut"] if verified else None
            e={"schema":"og.system-one-recipient.enrollment/v1","wire_sha256":SHA(expected_view),"run_id":run_id,
               "job_id":recv["job_id"],"notice_id":recv["notice_id"],"review":REVIEW,"scope":SCOPE,
               "status":payload["status"],"required":required,"current_cut":current_cut,
               "source_text":{r["arrival_id"]:sources[r["arrival_id"]] for r in required}}
            link,pin=file(name+"-recipient",e)
            display=WIRE({**base,"schema":"og.system-one-recipient.display/v1","status":payload["status"],
                          **({"current_cut":current_cut,"required":required} if verified else {"message":gap["message"]})})
            up=subprocess.run([*isolation,sys.executable,"-B","-m","research.system_one_pickup_receive.receive",
                              "--enrollment",str(receiver_path),"--enrollment-sha256",receiver_pin],input=frame,
                              cwd=ROOT,capture_output=True,timeout=10,check=True)
            require(up.stdout==expected_view and not up.stderr)
            def downstream(content, bound, bound_pin, run, expected):
                # Both synthetic payloads fit in a local pipe before drain; review with concurrent drains for larger inputs.
                tr,tw=os.pipe();br,bw=os.pipe()
                try:
                    proc=subprocess.run(cli+["--enrollment",str(bound),"--enrollment-sha256",bound_pin,"--run-id",run,
                        "--trace-fd",str(tw),"--accepted-ingress-fd",str(bw)],input=content,capture_output=True,
                        timeout=12,pass_fds=(tw,bw),check=False)
                finally:
                    os.close(tw);os.close(bw)
                with os.fdopen(tr,"rb") as stream: trace=json.loads(stream.read())
                with os.fdopen(br,"rb") as stream: raw=stream.read()
                require(trace=={"run_id":run,"bytes_read":len(content),"input_sha256":SHA(content)}
                        and proc.stdout==expected and not proc.stderr)
                require(proc.returncode==(2 if expected==deny else 0) and raw==(b"" if expected==deny else content))
            downstream(up.stdout,link,pin,run_id,display)
            if verified:
                downstream(up.stdout+b"\n",link,pin,run_id,deny)
                downstream(up.stdout,link,pin,"different-"+run_id,deny)
                other,other_pin=file("foreign-job",{**e,"job_id":"other-pending-job"})
                downstream(up.stdout,other,other_pin,run_id,deny)
            result[name]={"input_bytes":len(up.stdout),"display_bytes":len(display),"exit":0,
                          "actual_received_bytes_equal_upstream_and_oracle":True}
    return {"schema":"og.recipient.author-smoke/v1","verified":result,
            "generic_denials":["added-LF","wrong-invocation","same-wire-pin-wrong-job"],
            "kernel_no_network_or_write":bool(isolation),"pickup_rerun":False}


if __name__ == "__main__":
    print(json.dumps(main(),sort_keys=True,indent=2))
