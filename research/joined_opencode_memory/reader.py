"""One fresh native MCP response from stdin to #14's existing operator transcript."""
from hashlib import sha256
from pathlib import Path
import json
import os
import sys
import tempfile

HERE = Path(__file__).resolve().parent
CONTRACT = HERE.parent / "joined_evidence_contract"
sys.path[:0] = [str(CONTRACT),str(CONTRACT / "operator_review")]
from memory_export import export_memory_spans, canonical_bytes
from system_one_read import parse, need
from transcript import render, STAGES, ROLE, SCOPE


def receive(root, phase, ticket, raw):
    need(phase in ("prior","lag","corrected") and len(raw)<=131072)
    meta = parse((root / "ticket.json").read_bytes())
    need((phase,ticket)==(meta["phase"],meta["ticket"]))
    sources = meta["sources"]
    observed = parse(raw)
    packet = canonical_bytes(export_memory_spans(observed,pin=meta["pin"],
                       source_bytes={k:v.encode() for k,v in sources.items()}))
    prior_names = [s[0] for s in STAGES]
    with tempfile.TemporaryDirectory(dir=root) as tmp:
        stage=Path(tmp)
        for name in prior_names[:prior_names.index(phase)]:
            for suffix in (".packet",".sources"):
                (stage/(name+suffix)).write_bytes((root/(name+suffix)).read_bytes())
        (stage/(phase+".packet")).write_bytes(packet)
        (stage/(phase+".sources")).write_bytes(canonical_bytes(sources))
        view=render(stage,ROLE,SCOPE,46,3,5,phase)
        need(view["authorizes_action"] is False and view["evidence_only"] and view["owner_intent"]=="not_established")
        last=view["observations"][-1]
        labels=[s["quote"] for s in last["evidence"]] if last["evidence"] is not None else []
        text=" | ".join(labels) if labels else last["status"]
        receipt={"phase":phase,"ticket":ticket,"input_sha256":sha256(raw).hexdigest(),
                 "view":view,"display":text,"packet_sha256":sha256(packet).hexdigest()}
        need(not any((root/(phase+s)).exists() for s in (".receipt",".packet",".sources")))
        for suffix in (".packet",".sources"):
            os.replace(stage/(phase+suffix),root/(phase+suffix))
        with (root/(phase+".receipt")).open("xb") as f:f.write(canonical_bytes(receipt))
        return text


if __name__=="__main__":
    sys.stdout.write(receive(Path(sys.argv[1]),sys.argv[2],sys.argv[3],sys.stdin.buffer.read(131073)))
