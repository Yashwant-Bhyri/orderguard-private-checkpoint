"""Offline enrollment only: public source fixture -> scope-A reader inputs, global envelope commitments."""
import base64,hashlib,json
from pathlib import Path
HERE=Path(__file__).resolve().parent
SOURCE_FILE=HERE.parent/"w1_shadow_memory_evolution/frozen/occurrences.json"
SOURCE="shadow-memory-evolution/occurrences-v1"
CLOCK="journal-global-ingress-seq"
SCOPE="global-envelope-index-for-book-A"
SOURCE_PIN="3165c1f6f9c97827ddf7649f93c09e648fad547a23ef25a70599595512b8b780"
def H(data):return hashlib.sha256(data).hexdigest()
def line(d):return (json.dumps(d,sort_keys=True,ensure_ascii=True,separators=(",",":"))+"\n").encode()
def setup_inputs():
    raw=SOURCE_FILE.read_bytes()
    if H(raw)!=SOURCE_PIN:raise ValueError("wrong existing source fixture")
    es=[];payload={}
    for r in json.loads(raw)[:8]:
        n=r["seq"]
        if n!=len(es)+1:raise ValueError("physical source gap")
        if r["book"]!="A":
            # B's classification and uncommitted payload never reach the semantic reader.
            env={"seq":n,"audience":"outside_selected_book","opaque_commitment":H(line(r))}
        else:
            env={k:r[k] for k in ("seq","book","id","ref","role","kind","sha256")};env["audience"]="selected_book"
            data=base64.b64decode(r["raw"],validate=True)
            if H(data)!=r["sha256"]:raise ValueError("source byte commitment mismatch")
            payload[str(n)]=r["raw"]
        es.append(line(env))
    return es,payload
if __name__=="__main__":
    import sys
    dst=Path(sys.argv[1]);dst.mkdir(exist_ok=False)
    es,payload=setup_inputs()
    for cut in (6,7,8):
        (dst/f"envelopes-{cut}.jsonl").write_bytes(b"".join(es[:cut]))
    # The collector's incomplete capture omits a record after the last assured cutoff.
    (dst/"envelopes-short.jsonl").write_bytes(b"".join(es[:6]))
    (dst/"envelopes-interior-gap.jsonl").write_bytes(b"".join(es[:6]+es[7:8]))
    for cut in (6,7):
        (dst/f"book-a-bytes-{cut}.json").write_bytes(line({k:v for k,v in payload.items() if int(k)<=cut}))
    for cut in (6,7,8):
        m={"format":"og.source-frontier.envelopes.v1","source":SOURCE,"clock_id":CLOCK,"envelope_scope":SCOPE,"first_seq":1,
           "through_seq":cut,"cutoff_label":f"journal ingress {cut}","rows":[dict(seq=i+1,sha256=H(b)) for i,b in enumerate(es[:cut])]}
        (dst/f"frontier-{cut}.json").write_bytes(line(m))
