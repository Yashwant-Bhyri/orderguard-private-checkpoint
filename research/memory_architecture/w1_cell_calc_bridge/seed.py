"""Original fictional production-planning source, no live owner/account or real purchases."""
from pathlib import Path
import hashlib,json,sys
D=Path(__file__).resolve().parent;sys.path.insert(0,str(D.parents[2]/"python"))
from orderguard_memory import Memory
def build(legacy=False):
    m=Memory()
    if legacy:m.db.execute("DROP TABLE cell_sources_v1")  # earlier schema on disposable in-memory fixture only
    m.apply([{"op":"add_table","table":"runs","key":["job"],"columns":[{"name":"job","type":"text"},{"name":"copies","type":"number"},{"name":"cents_per_copy","type":"number"},{"name":"window","type":"text"}]}])
    inp=[("brief/A","Alpha","copies",120,"120 copies","planner"),("quote/A-initial","Alpha","cents_per_copy",125,"125 US cents per copy","print-shop"),
         ("brief/B","Beta","copies",120,"120 copies","planner"),("quote/B","Beta","cents_per_copy",125,"125 US cents per copy","print-shop"),
         ("calendar/A-first","Alpha","window","May","May","desk"),("quote/A-renewed","Alpha","cents_per_copy",125,"125 US cents per copy","print-shop"),
         ("calendar/A-later","Alpha","window","June","June","desk"),("quote/A-correction","Alpha","cents_per_copy",160,"160 US cents per copy","print-shop")]
    role={}
    for n,(sid,j,col,v,q,issuer) in enumerate(inp,1):
        m.add(sid,f"2027-03-{n:02d}T00:00:00Z","paper",issuer,"Fictional planning archive",f"Café {j}: {q}.")
        m.file(sid,"runs",{"job":{"value":j,"quote":j},col:{"value":v,"quote":q}})
        role[sid]=issuer
    assert m.verify(); raw=m.db.serialize();m.db.close()
    return raw,role
if __name__=="__main__":
    out=D/"fixture";pin={"scope":"fictional/print-lab/job-planning","images":{}}
    for n,old in (("tracked",False),("legacy",True)):
        raw,roles=build(old);t=out/(n+".sqlite")
        if t.exists():raise SystemExit("refuse to overwrite fixture")
        t.write_bytes(raw);pin["images"][n]=hashlib.sha256(raw).hexdigest()
    pin["roles"]=roles;(out/"enrollment.json").write_text(json.dumps(pin,indent=2)+"\n")
