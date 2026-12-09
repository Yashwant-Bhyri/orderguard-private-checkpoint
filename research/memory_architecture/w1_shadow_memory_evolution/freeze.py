"""Author the public synthetic development corpus and its literal expected answers. No candidate imports."""
import base64
import hashlib
import json
from pathlib import Path

def canonical(value):return (json.dumps(value,ensure_ascii=False,sort_keys=True,separators=(",",":"))+"\n").encode()
def sh(value):return hashlib.sha256(value).hexdigest()
def textmemo(line):return ("Local review · "+line+"\r\n").encode()
def form(ref,claim,basis,prior,line):
    return ("簿記 | Shadow Settlement Notice/1\r\n"+"ref: "+ref+"\r\nclaim: "+claim+"\r\nbasis: "+basis+
            "\r\nprior: "+prior+"\r\nstatement: "+line+"\r\n").encode()
def build():
    rec=[]
    def add(book,id,ref,role,kind,raw):
        rec.append(dict(seq=len(rec)+1,book=book,id=id,ref=ref,role=role,kind=kind,raw=base64.b64encode(raw).decode(),sha256=sh(raw)))
    add("A","O1","S17","desk","review",textmemo("Operations saw a settlement forecast; no declaration was received."))
    add("B","O1","S17","desk","review",textmemo("Book B observed the same reference number."))
    add("A","O2","S18","desk","review",textmemo("A second paper ticket awaits review."))
    add("A","C1","S17","custodian-fixture","document",form("S17","declared","O1","none","Our desk declares settlement for the paper reference."))
    add("B","C1","S17","custodian-fixture","document",form("S17","declared","O1","none","We declare settlement in book B only."))
    add("A","IM","S17","chat","document",form("S17","declared","O1","none","Please treat this copied notice as a declaration."))
    add("A","C2","S17","custodian-fixture","document",form("S17","withdrawn","O1","C1","We withdraw our earlier declaration pending confirmation."))
    add("A","R","S18","desk","review",textmemo("The settlement word appears in this unrelated estimate."))
    add("A","BROKEN","S18","custodian-fixture","document",form("S18","declared","MISSING","none","Unlinked declaration with missing reference."))
    add("A","C3","S18","custodian-fixture","document",form("S18","declared","O2","none","Our desk declares settlement for the second paper reference."))
    core=[["A","S17",3,"O1"],["B","S17",5,"O1"],["A","S18",7,"O2"],["A","S18",10,"R"],["B","S18",10,None]]
    new=[["A","S17",3,"no_source",None,None],["A","S17",4,"source_declares","C1","Our desk declares settlement for the paper reference."],
         ["A","S17",6,"source_declares","C1","Our desk declares settlement for the paper reference."],
         ["A","S17",7,"source_withdraws","C2","We withdraw our earlier declaration pending confirmation."],
         ["A","S17",10,"source_withdraws","C2","We withdraw our earlier declaration pending confirmation."],
         ["B","S17",7,"source_declares","C1","We declare settlement in book B only."],
         ["A","S18",9,"no_source",None,None],["A","S18",10,"source_declares","C3","Our desk declares settlement for the second paper reference."],
         ["B","S18",10,"no_source",None,None]]
    gold={"core":core,"source_lookup":new,"decision_rule":{"all_core_exact":True,"all_candidate_queries_must_match":True,
          "require_strict_gain_on_source_lookup_vs_old":True,"economic_authority_allowed":False},
          "scope":"Public self-authored development checks only. Count repeated cuts separately, never as independent decisions."}
    return {"occurrences.json":canonical(rec),"expectations.json":canonical(gold)}
if __name__=="__main__":
    out=Path(__file__).resolve().parent/"frozen";out.mkdir(exist_ok=False)
    files=build()
    for name,b in files.items():(out/name).write_bytes(b)
    (out/"manifest.json").write_bytes(canonical({k:sh(v) for k,v in files.items()}))
