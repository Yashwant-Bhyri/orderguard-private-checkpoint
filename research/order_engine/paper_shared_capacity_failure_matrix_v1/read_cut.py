"""Independent, scoped read over actual installed R5 rows. Does not create, reopen writable or infer cuts across DBs."""
import hashlib
import json
from pathlib import Path
import sqlite3

def bind(*parts):
    return hashlib.sha256(json.dumps(parts,separators=(',',':')).encode()).hexdigest()

def cut(path: Path, child_id: str):
    db=sqlite3.connect(path.resolve(strict=True).as_uri()+'?mode=ro',uri=True)
    try:
        db.execute('PRAGMA query_only=ON');db.execute('PRAGMA trusted_schema=OFF');db.execute('BEGIN')
        meta=db.execute('SELECT enrollment_hash,signer_hash FROM cap_identity').fetchall()
        if len(meta)!=1:raise ValueError('cannot bind one enrollment')
        row=db.execute('SELECT p.owner_id,p.account_id,p.pool_id,p.epoch,p.day,p.currency,p.budget_key,c.caller_id '
                       'FROM cap_pool p JOIN cap_child c ON c.pool_id=p.pool_id WHERE c.mandate_id=?',(child_id,)).fetchall()
        if len(row)!=1:raise ValueError('missing/ambiguous enrolled child')
        owner,account,pool,epoch,day,unit,bkey,caller=row[0]
        child=db.execute('SELECT count(*),coalesce(sum(o.budget_notional_minor),0) FROM paper_orders o '
                         'JOIN cap_request r ON o.idempotency_key=r.original_id '
                         'WHERE r.mandate_id=? AND o.budget_key=? AND o.budget_currency=? AND o.cancelled=0',(child_id,bkey,unit)).fetchone()
        parent=db.execute('SELECT coalesce(sum(budget_notional_minor),0) FROM paper_orders '
                          'WHERE budget_key=? AND budget_currency=? AND cancelled=0',(bkey,unit)).fetchone()[0]
        if any(type(v) is not int or v<0 for v in (child[0],child[1],parent)):raise ValueError('unsupported non-integer charge')
        return {'pool_binding':bind(meta,owner,account,pool,epoch,day,unit), 'mandate_binding':bind(meta,child_id,caller),
                'owner_binding':bind(meta,owner),'orders':child[0],'parent_cents':parent,'child_cents':child[1]}
    finally:db.close()
