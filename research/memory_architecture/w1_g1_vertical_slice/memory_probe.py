"""Fresh-process, synthetic public Memory read/write probe; never emits an order command."""
import hashlib,json,os,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(ROOT/"python"))
from orderguard_memory import Memory

path,mode=sys.argv[1:]
m=Memory(path)
a="Unit A has a fixture ceiling of 1000 dollars."
b="Unit A has a fixture ceiling of 400 dollars."
schema={"op":"add_table","table":"fixture_limits","key":["unit"],"protected":True,
        "columns":[{"name":"unit","type":"text"},{"name":"ceiling","type":"number"}]}
def add(key,iso,body,cents):
    m.add(key,iso,"synthetic_observation","isolated fixture input","Synthetic limit",body)
    return m.file(key,"fixture_limits",{"unit":{"value":"Unit A","quote":"Unit A"},
                             "ceiling":{"value":cents,"quote":body}},trusted=True)
def read(asof=None):
    return m.query("SELECT row_id,source,ceiling FROM fixture_limits",as_of=asof)["rows"]
def declaration(row):
    return {"source":row[1],"dollars":row[2],"quote":m.why(row[0])["quotes"]["ceiling"],
            "kind":"read_only_report","grants_authority":False}
if mode=="seed":
    m.apply([schema],trusted=True)
    add("a","2026-03-01T09:00",a,1000)
    assert read()[0][1:]==["a",1000]
elif mode=="correct":
    assert read()[0][1:]==["a",1000]
    add("b","2026-03-02T09:00",b,400)
elif mode!="reopen": raise ValueError("bad mode")
assert m.verify()
orig=m.get("a")
assert orig["body"]==a
current=read()[0]; historic=read("2026-03-01T12:00")[0]
if mode!="seed":
    assert current[1:]==["b",400] and historic[1:]==["a",1000]
    assert m.get("b")["body"]==b
# Direct read is diagnostic only. The source hash is NOT an admission token.
n,h=m.db.execute("SELECT n,hash FROM log ORDER BY n DESC LIMIT 1").fetchone()
print(json.dumps({"phase":mode,"pid":os.getpid(),"chain_valid":m.verify(),"log_head":{"n":n,"hash":h},
                  "current":declaration(current),"as_of":declaration(historic),
                  "original_document_sha256":hashlib.sha256(orig["body"].encode()).hexdigest(),
                  "source_scope":"fixture-isolated file; not authenticated"}))
m.db.close()
