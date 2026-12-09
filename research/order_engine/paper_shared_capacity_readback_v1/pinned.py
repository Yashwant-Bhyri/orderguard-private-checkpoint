"""Read-only primitives, no enrollment minting, no ledger constructor or writer."""
from contextlib import contextmanager
import hashlib,json,re,sqlite3
from pathlib import Path

class Unknown(ValueError):pass
def need(ok,reason):
    if not ok:raise Unknown(reason)
def sha(b):return hashlib.sha256(b).hexdigest()
def bounded(path,max_size=32*1024*1024):
    p=Path(path);need(p.is_file() and not p.is_symlink() and 0<p.stat().st_size<=max_size,'closed_source_unavailable')
    return p.read_bytes()
def checked(path,digest,max_size):
    need(type(digest) is str and bool(re.fullmatch('[a-f0-9]{64}',digest)),'independently_pinned_source_required')
    b=bounded(path,max_size);need(sha(b)==digest,'source_cut_digest_mismatch');return b
def obj(b):
    def unique(pairs):
        v={}
        for k,x in pairs:
            need(k not in v,'duplicate_source_field');v[k]=x
        return v
    return json.loads(b,object_pairs_hook=unique,parse_constant=lambda _:(_ for _ in ()).throw(Unknown('non_finite_source_field')))
@contextmanager
def closed_sqlite(path,digest):
    p=Path(path)
    def verify():
        need(not any(Path(str(p)+s).exists() for s in ('-wal','-shm','-journal')),'source_is_not_a_closed_checkpoint')
        checked(p,digest,32*1024*1024)
    verify()
    db=sqlite3.connect(p.resolve().as_uri()+'?mode=ro&immutable=1',uri=True,isolation_level=None)
    db.row_factory=sqlite3.Row
    try:
        db.execute('PRAGMA trusted_schema=OFF');db.execute('PRAGMA query_only=ON')
        need([r[0] for r in db.execute('PRAGMA integrity_check(2)')]==['ok'],'owner_sqlite_integrity_unverified')
        db.execute('BEGIN')
        yield db
    finally:db.close()
    verify()
def unknown(reason):return {'schema':'og.separate-mandate-shared-capacity-read/1','status':'unknown','reason':reason,
    'shared_effects':None,'disjoint_control':None,'available_capital':None,'may_resubmit':False,'external_outcome':None}
