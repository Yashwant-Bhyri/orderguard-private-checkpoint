"""One local authoritative fixture store. No external connections, credentials or trading."""
import argparse,contextlib,hashlib,json,sqlite3,sys
from pathlib import Path
MAX=2**62-1
SCHEMA="""
CREATE TABLE IF NOT EXISTS scopes(
 tenant TEXT NOT NULL, book TEXT NOT NULL, incarnation TEXT NOT NULL,
 cap_cents INTEGER NOT NULL, position_cents INTEGER NOT NULL, reserved_cents INTEGER NOT NULL DEFAULT 0,
 now_ms INTEGER NOT NULL, active INTEGER NOT NULL DEFAULT 0, authority_gen INTEGER NOT NULL DEFAULT 1,
 pending_gen INTEGER NOT NULL DEFAULT 0, quote_gen INTEGER NOT NULL DEFAULT 0,
 price_cents INTEGER, asof_ms INTEGER, max_age_ms INTEGER, quote_sha256 TEXT,
 PRIMARY KEY(tenant,book), CHECK(active IN(0,1)), CHECK(reserved_cents>=0 AND position_cents>=0 AND reserved_cents<=cap_cents-position_cents));
CREATE TABLE IF NOT EXISTS decisions(tenant TEXT NOT NULL, book TEXT NOT NULL, request_id TEXT NOT NULL,
 request_sha256 TEXT NOT NULL, verdict TEXT NOT NULL, reason TEXT NOT NULL, receipt_json TEXT NOT NULL,
 PRIMARY KEY(tenant,book,request_id), FOREIGN KEY(tenant,book) REFERENCES scopes(tenant,book));
CREATE TABLE IF NOT EXISTS reservations(tenant TEXT NOT NULL, book TEXT NOT NULL, request_id TEXT NOT NULL,
 units INTEGER NOT NULL, price_cents INTEGER NOT NULL, cents INTEGER NOT NULL, pending_gen INTEGER NOT NULL,
 PRIMARY KEY(tenant,book,request_id), UNIQUE(tenant,book,pending_gen),
 FOREIGN KEY(tenant,book,request_id) REFERENCES decisions(tenant,book,request_id));
"""
class Bad(ValueError):pass
def need(cond,why):
    if not cond: raise Bad(why)
def canonical(x):return json.dumps(x,sort_keys=True,ensure_ascii=True,separators=(",",":"),allow_nan=False)
def digest(x):return hashlib.sha256(canonical(x).encode()).hexdigest()
def ident(x):return type(x) is str and bool(x.strip()) and len(x)<=256
def num(x):return type(x) is int and 0<=x<=MAX
def shape(x,cols):
    need(type(x) is dict and set(x)==set(cols),"missing_or_extra_fields")
def objpairs(pairs):
    out={}
    for k,v in pairs:
        need(k not in out,"duplicate_key")
        out[k]=v
    return out
def parse(line):return json.loads(line,object_pairs_hook=objpairs,parse_constant=lambda _: (_ for _ in ()).throw(Bad("bad_number")))
def connect(path,role):
    # Only trusted admin bootstraps a new database. Other callers cannot target an empty path and create authorities.
    if role=="admin":
        db=sqlite3.connect(path,timeout=10,isolation_level=None)
        db.execute("PRAGMA journal_mode=WAL");db.executescript(SCHEMA)
    else:
        db=sqlite3.connect(Path(path).resolve().as_uri()+("?mode=ro" if role=="read" else "?mode=rw"),uri=True,timeout=10,isolation_level=None)
    db.execute("PRAGMA foreign_keys=ON");db.execute("PRAGMA synchronous=FULL")
    db.row_factory=sqlite3.Row
    return db
@contextlib.contextmanager
def transaction(db):
    db.execute("BEGIN IMMEDIATE")
    try:
        yield
        db.commit()
    except BaseException:
        db.rollback();raise
def get(db,t,b):
    return db.execute("SELECT * FROM scopes WHERE tenant=? AND book=?",(t,b)).fetchone()
def vector(r):return {k:r[k] for k in ("incarnation","authority_gen","pending_gen","quote_sha256")}
def state(r):
    return {**{k:r[k] for k in ("tenant","book","cap_cents","position_cents","reserved_cents","now_ms","price_cents","asof_ms","max_age_ms")},
            "active":bool(r["active"]),"projected_cents":r["position_cents"]+r["reserved_cents"],"vector":vector(r)}
def read(db,q):
    shape(q,("tenant","book")); r=get(db,q["tenant"],q["book"])
    return {"status":"unavailable","reason":"unknown_scope"} if not r else {"status":"ok",**state(r)}
def admin(db,q):
    t,b=q["tenant"],q["book"];op=q.get("op")
    defs={"init":("incarnation","cap_cents","position_cents","now_ms"),"authority":("active",),
          "clock":("now_ms",),"quote":("price_cents","asof_ms","max_age_ms")}
    need(type(op) is str and op in defs,"unknown_admin_operation");shape(q,("tenant","book","op",*defs[op]))
    with transaction(db):
        r=get(db,t,b)
        if op=="init":
            need(not r,"scope_already_exists")
            need(ident(q["incarnation"]) and all(num(q[k]) for k in ("cap_cents","position_cents","now_ms")) and q["position_cents"]<=q["cap_cents"],"bad_initial_scope")
            db.execute("INSERT INTO scopes(tenant,book,incarnation,cap_cents,position_cents,now_ms) VALUES(?,?,?,?,?,?)",
                       (t,b,q["incarnation"],q["cap_cents"],q["position_cents"],q["now_ms"]))
        else:
            need(r is not None,"unknown_scope")
            if op=="authority":
                need(type(q["active"]) is bool and r["authority_gen"]<MAX,"invalid_authority_transition")
                db.execute("UPDATE scopes SET active=?,authority_gen=authority_gen+1 WHERE tenant=? AND book=?",(int(q["active"]),t,b))
            elif op=="clock":
                need(num(q["now_ms"]) and q["now_ms"]>=r["now_ms"],"clock_not_monotonic")
                db.execute("UPDATE scopes SET now_ms=? WHERE tenant=? AND book=?",(q["now_ms"],t,b))
            else:
                need(all(num(q[k]) for k in defs[op]) and q["price_cents"]>0 and r["quote_gen"]<MAX,"bad_quote")
                g=r["quote_gen"]+1
                h=digest(["local-fixture-quote/1",t,b,r["incarnation"],g,q["price_cents"],q["asof_ms"],q["max_age_ms"]])
                db.execute("UPDATE scopes SET quote_gen=?,price_cents=?,asof_ms=?,max_age_ms=?,quote_sha256=? WHERE tenant=? AND book=?",
                           (g,q["price_cents"],q["asof_ms"],q["max_age_ms"],h,t,b))
        return {"status":"ok",**state(get(db,t,b))}
def admit(db,q):
    shape(q,("tenant","book","request_id","units","expected","evidence_ref"))
    t,b,i=q["tenant"],q["book"],q["request_id"]
    w=q["expected"]
    shape(w,("incarnation","authority_gen","pending_gen","quote_sha256"))
    h=w["quote_sha256"]
    need(ident(w["incarnation"]) and num(w["authority_gen"]) and num(w["pending_gen"]) and
         (h is None or type(h) is str and len(h)==64 and all(c in "0123456789abcdef" for c in h)),"invalid_vector")
    need(ident(i) and num(q["units"]) and q["units"]>0 and (q["evidence_ref"] is None or ident(q["evidence_ref"])),"invalid_request")
    fingerprint=digest(["g1-request/1",q])
    with transaction(db):
        r=get(db,t,b)
        if not r:return {"status":"unavailable","reason":"unknown_scope","verdict":"HOLD","new_reservation":False,"state":None,"receipt":None}
        old=db.execute("SELECT * FROM decisions WHERE tenant=? AND book=? AND request_id=?",(t,b,i)).fetchone()
        if old:
            if fingerprint!=old["request_sha256"]:
                return {"status":"conflict","verdict":"HOLD","reason":"request_id_payload_conflict","new_reservation":False,"receipt":None,"state":state(r)}
            return {"status":"replayed","verdict":old["verdict"],"reason":"historical_result_not_new_permission",
                    "new_reservation":False,"receipt":json.loads(old["receipt_json"]),"state":state(r)}
        current=vector(r);cents=None
        if w!=current:verdict,reason="HOLD","expected_vector_mismatch"
        elif not r["active"]:verdict,reason="REFUSE","inactive_authority"
        elif r["price_cents"] is None:verdict,reason="HOLD","missing_quote"
        elif not 0<=r["now_ms"]-r["asof_ms"]<=r["max_age_ms"]:verdict,reason="HOLD","quote_not_fresh"
        else:
            cents=q["units"]*r["price_cents"]
            if cents>r["cap_cents"]-r["reserved_cents"]-r["position_cents"]:verdict,reason="REFUSE","cap_exceeded"
            elif current["pending_gen"]>=MAX:verdict,reason="HOLD","generation_exhausted"
            else:verdict,reason="ALLOW","within_cap_reserved"
        receipt={"format":"g1-local-receipt/1","request_id":i,"request_sha256":fingerprint,"tenant":t,"book":b,
                 "expected":w,"checked":current,"checked_now_ms":r["now_ms"],"checked_active":bool(r["active"]),
                 "pre_position_cents":r["position_cents"],"pre_reserved_cents":r["reserved_cents"],"cap_cents":r["cap_cents"],
                 "units":q["units"],"cost_cents":cents,"evidence_ref":q["evidence_ref"],"evidence_is_authority":False,
                 "verdict":verdict,"reason":reason,"post_pending_gen":current["pending_gen"]+int(verdict=="ALLOW")}
        receipt["receipt_sha256"]=digest(["g1-local-receipt/1",receipt])
        db.execute("INSERT INTO decisions VALUES(?,?,?,?,?,?,?)",(t,b,i,fingerprint,verdict,reason,canonical(receipt)))
        if verdict=="ALLOW":
            db.execute("INSERT INTO reservations VALUES(?,?,?,?,?,?,?)",(t,b,i,q["units"],r["price_cents"],cents,receipt["post_pending_gen"]))
            db.execute("UPDATE scopes SET reserved_cents=reserved_cents+?,pending_gen=pending_gen+1 WHERE tenant=? AND book=?",(cents,t,b))
        return {"status":"decided","verdict":verdict,"reason":reason,"new_reservation":verdict=="ALLOW","receipt":receipt,"state":state(get(db,t,b))}
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("database");p.add_argument("role",choices=("admin","read","admit"));args=p.parse_args()
    db=connect(args.database,args.role);code=0
    try:
        for n,line in enumerate(sys.stdin,1):
            if not line.strip():continue
            try:
                q=parse(line);need(type(q) is dict and ident(q.get("tenant")) and ident(q.get("book")),"invalid_scope")
                reply={"admin":admin,"read":read,"admit":admit}[args.role](db,q)
            except (ValueError,TypeError,sqlite3.Error) as e:
                code=2;reply={"status":"error","line":n,"reason":str(e),"new_reservation":False}
            print(canonical(reply),flush=True)
    finally:db.close()
    return code
if __name__=="__main__":raise SystemExit(main())
