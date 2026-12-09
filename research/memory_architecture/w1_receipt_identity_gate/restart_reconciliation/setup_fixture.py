"""Controlled fixture bootstrap and separate independent-book effect. Never used by reconciliation consumer."""
import hashlib,os,sys,json
from pathlib import Path
from mock import canon,sha,db,order,submit,lookup
def prepare(home,case):
    l=home/'caller.db';r=home/'receiver.db';c=db(l)
    with c:
        c.executescript('CREATE TABLE jobs(book TEXT PRIMARY KEY,body TEXT,req_digest TEXT,state TEXT,reserved_cents INTEGER); CREATE TABLE sends(book TEXT); CREATE TABLE lookup_pin(digest TEXT,challenge TEXT,cut INTEGER); CREATE TABLE confirmations(book TEXT PRIMARY KEY,receipt_sha TEXT,ref TEXT); CREATE TABLE observations(digest TEXT,decision TEXT);')
        for b in ('A','B'):
            o=order(b); c.execute('INSERT INTO jobs VALUES(?,?,?,?,?)',(b,canon(o).decode(),sha(o),'enrolled',2000))
        c.execute("UPDATE jobs SET state='unresolved' WHERE book='A'")
        c.execute("INSERT INTO sends VALUES('A')")
    submit(r,order('A')) # receiver commits; fixture discards acknowledgement
    v=lookup(r,case);raw=canon(v)
    with c:c.execute('INSERT INTO lookup_pin VALUES(?,?,?)',(hashlib.sha256(raw).hexdigest(),'review-A-1',101))
    if case=='source_bytes_modified_in_transit':v['receipt']['effect_ref']='mock-source-1/999'
    (home/'delivered.json').write_bytes(canon(v));c.close()
def clean_b(home):
    c=db(home/'caller.db')
    with c:
        assert c.execute("SELECT state FROM jobs WHERE book='B'").fetchone()[0]=='enrolled'
        c.execute("INSERT INTO sends VALUES('B')")
        submit(home/'receiver.db',order('B'));c.execute("UPDATE jobs SET state='confirmed' WHERE book='B'")
    c.close()
if __name__=='__main__':
    h=Path(sys.argv[1]);prepare(h,sys.argv[2]) if sys.argv[2]!='clean_B' else clean_b(h);print(json.dumps({'pid':os.getpid()}))
