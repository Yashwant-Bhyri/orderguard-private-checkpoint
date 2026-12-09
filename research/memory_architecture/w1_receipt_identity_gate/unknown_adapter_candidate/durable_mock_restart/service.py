"""Independent local paper receiver process. Stdlib SQLite only; no external transport."""
import hashlib,json,sqlite3,sys
from pathlib import Path
def canon(x):return json.dumps(x,sort_keys=True,separators=(',',':'))
def sha(x):return hashlib.sha256(canon(x).encode()).hexdigest()
def invoke(path,op,arg):
    if op=='init':
        c=sqlite3.connect(path)
        with c:
            c.executescript('CREATE TABLE meta(id TEXT,mode TEXT); CREATE TABLE calls(n INTEGER PRIMARY KEY,k TEXT,digest TEXT); CREATE TABLE effects(n INTEGER PRIMARY KEY,k TEXT,body TEXT); CREATE TABLE bindings(k TEXT PRIMARY KEY,digest TEXT,effect_n INTEGER REFERENCES effects(n));')
            c.execute('INSERT INTO meta VALUES (?,?)',(arg['id'],arg['mode']))
        c.close();return {'initialized':True}
    if not Path(path).is_file(): raise RuntimeError('unavailable receiver')
    c=sqlite3.connect(path); c.execute('PRAGMA foreign_keys=ON')
    try:
        sid,mode=c.execute('SELECT id,mode FROM meta').fetchone()
        contract={'id':sid,'mode':mode,'protocol':'fixture-v1','impl':hashlib.sha256(Path(__file__).read_bytes()).hexdigest()}
        if op=='inspect':
            r=c.execute('SELECT b.digest,b.effect_n,e.k,e.body FROM bindings b JOIN effects e ON e.n=b.effect_n WHERE b.k=?',(arg['key'],)).fetchone()
            return {'contract':contract,'prior':None if r is None else {'digest':r[0],'effect':r[1],'stored_digest':sha(json.loads(r[3])),'effect_key':r[2]}}
        if op!='submit':raise ValueError(op)
        # Both registration and the economic effect share a local transaction in strong mode.
        body=arg['request'];k=body['key'];d=sha(body);lost=arg['lose_ack']
        c.execute('BEGIN IMMEDIATE')
        c.execute('INSERT INTO calls(k,digest) VALUES (?,?)',(k,d))
        existing=c.execute('SELECT digest,effect_n FROM bindings WHERE k=?',(k,)).fetchone()
        if mode=='strong' and existing is not None:
            if existing[0]!=d:raise ValueError('Idempotency conflict')
            n=existing[1];replay=True
        else:
            n=c.execute('INSERT INTO effects(k,body) VALUES (?,?)',(k,canon(body))).lastrowid;replay=False
            if mode=='strong':c.execute('INSERT INTO bindings VALUES (?,?,?)',(k,d,n))
        c.commit()
        if lost: return {'outcome':'unknown'} # simulated lost ACK: no effect/result content is returned
        return {'outcome':'ack','id':sid,'key':k,'digest':d,'effect':n,'replay':replay}
    finally:c.close()
if __name__=='__main__':print(canon(invoke(sys.argv[1],sys.argv[2],json.loads(sys.argv[3]))))
