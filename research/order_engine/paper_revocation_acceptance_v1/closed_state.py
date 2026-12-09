"""Narrow independent reader for flat, *closed* synthetic receiver fixture files only."""
from __future__ import annotations
import hashlib,json,sqlite3
from pathlib import Path
def closed_state(path:Path,fixture_root:Path,expected_sha:str|None=None)->dict:
    path=Path(path);root=Path(fixture_root).resolve(strict=True)
    if path.is_symlink() or not path.is_file() or path.resolve()!=path or root not in path.parents:
        raise ValueError("not a regular file inside the declared isolated fixture")
    if any(Path(str(path)+s).exists() for s in ("-wal","-shm","-journal")):raise ValueError("not closed")
    def digest():return hashlib.sha256(path.read_bytes()).hexdigest()
    initial=digest()
    if expected_sha and initial!=expected_sha:raise ValueError("physical digest mismatch")
    with sqlite3.connect(path.as_uri()+"?mode=ro&immutable=1",uri=True) as db:
        db.execute("PRAGMA query_only=ON");db.execute("PRAGMA trusted_schema=OFF")
        def fields(table):return {r[1] for r in db.execute("PRAGMA table_info("+table+")")}
        if not {"seq","type","order_id","payload","prev_hash","hash"}<=fields("events") or not {"client_order_id","order_id","status","quantity","notional_cents","fill_price","symbol","side","limit_price"}<=fields("orders"):raise ValueError("unrecognized native schema")
        db.row_factory=sqlite3.Row
        mid=db.execute("SELECT v FROM meta WHERE k='mandate_id'").fetchone()
        if not mid or not mid["v"]:raise ValueError("mandate not represented")
        revoke=db.execute("SELECT v FROM meta WHERE k='revoked_seq'").fetchone()
        events=[dict(r) for r in db.execute("SELECT seq,type,order_id,payload,hash FROM events ORDER BY seq")]
        orders=[dict(r) for r in db.execute("SELECT client_order_id,order_id,status,quantity,notional_cents,fill_price,symbol,side,limit_price FROM orders ORDER BY seq")]
        if any(r['type']=='revoked' and json.loads(r['payload']).get('mandateId')!=mid['v'] for r in events):raise ValueError("revocation belongs to different mandate")
        for r in events: del r['payload']
    if digest()!=initial:raise ValueError("file changed during independent read")
    return {"sha256":initial,"mandate_id":mid["v"],"revocation_seq":int(revoke[0]) if revoke else None,"events":events,"orders":orders}
