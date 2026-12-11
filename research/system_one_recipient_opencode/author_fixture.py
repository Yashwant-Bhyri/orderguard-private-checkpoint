"""Make new synthetic prebound System One *views*, not receiver/producer output captured from old suites."""
import hashlib,json
from pathlib import Path
S={"tenant":"fictional-stationer","book":"trace-pads","generation":"y2"}
H=lambda b:hashlib.sha256(b).hexdigest()
def wire(x):return json.dumps(x,sort_keys=True,ensure_ascii=False,separators=(",",":")).encode()
def make(root):
    root.mkdir(exist_ok=True)
    def packet(n,tag,seq,action):
        cut={"scope":S,"committed_seq":seq,"head_sha256":H(tag.encode()),"effective_tick":13}
        rows=[]; src={}
        for i,key,kind,quote in [(seq-1,"pad-count","revision",f"{n} pads"),(seq,"trace-pad-review","decision",action)]:
            aid="row-"+str(i); b="Papier / "+quote+" — archive"
            rows.append(dict(seq=i,claim_key=key,source_sha256=H(b.encode()),start=9,end=9+len(quote.encode()),
                quote=quote,span_sha256=H(quote.encode()),arrival_id=aid,producer="stationer",kind=kind))
            src[aid]=b
        p=dict(schema="orderguard.decision-memory.route/v1",status="RESOLVED",authorizes_action=False,cut=cut,roots=["trace-pad-review"],
               required=rows,optional=[],optional_truncated=False)
        return {**p,"receipt_sha256":H(wire(p))},src
    old,_=packet(16,"old",4,"old plan");cur,sources=packet(12,"new",6,"mark trial pads")
    base=dict(schema="og.system-one-pickup-view/v1",scope=S,review="trace-pad-review",job_id="test-pad-job",
              notice_id=H(b"fixture pad notice"),job_status="pending",evidence_only=True,authorizes_action=False)
    yes={**base,"status":"VERIFIED_PICKUP","historical_completion":{"status":"historical","receipt":old},
         "current_cut":cur["cut"],"current_proof":cur,"changed_source":cur["required"][0],
         "source_byte_ranges_independently_checked":True}
    no={**base,"status":"CURRENT_EVIDENCE_UNAVAILABLE","message":"current evidence unavailable"}
    paths={}
    for name,view in (("verified",yes),("unavailable",no)):
        raw=wire(view); p=root/(name+".view");p.write_bytes(raw)
        paths[name]=(p,raw)
    def inputs(name,run):
        path,raw=paths[name];v=yes if name=="verified" else no
        en={"schema":"og.system-one-recipient.enrollment/v1","run_id":run,"wire_sha256":H(raw),"scope":S,
            "job_id":v["job_id"],"notice_id":v["notice_id"],"review":v["review"],"status":v["status"],
            "current_cut":v.get("current_cut"),"required":cur["required"] if name=="verified" else [],
            "source_text":sources if name=="verified" else {}}
        f=root/(run+".enroll");b=wire(en);f.write_bytes(b);return path,H(raw),f,H(b)
    return inputs
