"""Generate/check ONLY held-in development row bytes from the preexisting paper nursery observations."""
import ast,hashlib,json,re,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent; ROOT=HERE.parents[2]; SRC=HERE.parent/"c08_source_corrob_read"
C16=HERE.parent/"c16_eval_trace_export/export.py"; TRAIN=ROOT/"research/system_one/s1train/train_lora.py"
FILE="dev_only.messages.jsonl"; ROOT_ID="c08.paper.nursery.room-r2.opening-survey"; CUTS=("2025-02-06T09:20:00Z","2025-02-06T09:30:00Z")
PINS={C16:"501ce84dfd6d612b17a4b6b0ce718fc0ce8aba03c8ca00fe24a90116ad0af9ea",TRAIN:"29f49bc013dd1da33bde28e4d8a31b56f6fe88c38b332b2e43ea328f963443bc",
      SRC/"nursery.json":"fe19ea1516ece946c8650afdaccf81e20ff03166daed9266743cf4222a318061"}
def h(b):return hashlib.sha256(b).hexdigest()
def canon(o):return json.dumps(o,separators=(',',':'),sort_keys=True,ensure_ascii=False)
def pinned(p):
    b=p.read_bytes()
    if h(b)!=PINS[p]:raise ValueError(f"source changed: {p.name}")
    return b
def fragment(src,functions,ns):
    tree=ast.parse(pinned(src)); nodes=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in functions]
    if len(nodes)!=len(functions):raise ValueError("source contract changed")
    exec(compile(ast.Module(body=nodes,type_ignores=[]),str(src),"exec"),ns);return ns
def c16():return fragment(C16,{"sha","canon","evidence_fingerprint","screen"},dict(hashlib=hashlib,json=json,re=re))
def create():
    registry=json.loads(pinned(SRC/"nursery.json")); refs={r["id"]:r for r in registry["records"]}; contract=c16(); lines=[]; manifest=[]
    for i,cut in enumerate(CUTS):
        recs=[]
        for rid in ("brief","display","manual","camera"):
            r=refs[rid]
            if r["known_at"]>cut:continue
            body=(SRC/"source"/(rid+".txt")).read_bytes()
            if h(body)!=r["body_sha256"]:raise ValueError("source body changed")
            recs.append({"id":rid,"source":r["outlet"],"received_at":r["known_at"],"scope":r["scope"],
                         "text":body.decode(),"parents":r["parents"]})
        query=registry["claim"]
        facts={"as_known_at":cut,"claim":query,"primary_registry":registry["primary_registry"],"evidence":recs}
        # The answer is recomputed from cited primary typed fields and the independent collector registry;
        # no stored observations, model traces, labels or scorer files read.
        linked={parent for rr in recs for parent in rr["parents"]}; mechanisms=set(); relevant=[]
        for r in recs:
            enroll=registry["primary_registry"].get(r["source"])
            if r["id"] not in linked or not enroll or r["parents"] or r["scope"]!=query["scope"]:continue
            typed=json.loads(r["text"].splitlines()[-1])
            if typed==query and enroll["metric"]==query["metric"] and enroll["scope"]==query["scope"] and enroll["family"] not in mechanisms:
                mechanisms.add(enroll["family"]);relevant.append(r["id"])
        ans={"status":"corroborated_in_registry" if len(mechanisms)>=2 else "not_established","matching_primary_ids":sorted(relevant)}
        ru={"messages":[{"role":"system","content":"Assess corroboration as of the stated cutoff. Require two separately enrolled relevant primary methods with matching typed observations. Rewrites are not primaries. One source or a missing original means not_established, never false. Reply as JSON with status and matching_primary_ids; no explanation."},
                        {"role":"user","content":"Do two enrolled measurements corroborate this observation?\n"+canon(facts)},
                        {"role":"assistant","content":canon(ans)}]}
        serial=canon(ru);lines.append(serial)
        manifest.append({"case_id":f"nursery-dev-{i+1}","root_id":ROOT_ID,"split":"dev_only","as_known_at":cut,
            "source_refs":[{"path":str((SRC/"source"/(r["id"]+".txt")).relative_to(ROOT)),"sha256":refs[r["id"]]["body_sha256"],"known_at":r["received_at"]} for r in recs],
            "packet":{"evidence_content_sha256":contract["evidence_fingerprint"](facts),"resolved_full_packet_sha256":h(canon(facts).encode()),"native_packet_sha256":h(serial.encode())},
            "answer_sha256":h(canon(ans).encode())})
    return ("\n".join(lines)+"\n").encode(),{"schema":"og.dev-only-sft-pair/v1","root":ROOT_ID,"split":"dev_only","exposure":"previously published diagnostics; never holdout","label_convention":"two distinct enrolled matching primary methods: corroborated_in_registry; otherwise not_established, not false; no authority/truth label",
        "registry_file":str((SRC/"nursery.json").relative_to(ROOT)),"registry_sha256":PINS[SRC/"nursery.json"],"rows":manifest}
def holdout_screen(candidate,known):
    if candidate.get("root_id")==ROOT_ID:return "REJECT_KNOWN_DEVELOPMENT_ROOT"
    return c16()["screen"]({k:v for k,v in candidate.items() if k!="root_id"},known)["decision"]
if __name__=="__main__":
    b,m=create(); sys.stdout.buffer.write(b if sys.argv[1:]==["--jsonl"] else (json.dumps(m,indent=2,sort_keys=True)+"\n").encode())
