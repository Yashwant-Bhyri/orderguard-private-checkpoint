"""Read-only lookup consumer. No dependency on mock submit; no receiver handle or remote DB passed."""
import json,hashlib,sqlite3,sys,os
from pathlib import Path
def canon(x):return json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False).encode()
def sha(x):return hashlib.sha256(canon(x)).hexdigest()
def process(local,delivered):
    c=sqlite3.connect(local);c.row_factory=sqlite3.Row
    try:
        with c:
            # In this controlled fixture statement contents are validated against a separately enrolled byte digest.
            # This is not evidence of real-world receiver authorization.
            row=c.execute("SELECT * FROM jobs WHERE book='A'").fetchone()
            o=json.loads(row['body'])
            pin=c.execute('SELECT * FROM lookup_pin').fetchone()
            raw=Path(delivered).read_bytes(); d=hashlib.sha256(raw).hexdigest()
            decision='untrusted_snapshot'; ref=None
            if d==pin['digest']:
                view=json.loads(raw); rc=view.get('receipt')
                if view.get('version')!=1 or view.get('source')!=o['receiver']:decision='source_mismatch'
                elif view.get('query')!=pin['challenge']:decision='lookup_mismatch'
                elif view.get('source_cut')!=pin['cut']:decision='stale_or_wrong_cut'
                elif view.get('result')!='found' or not isinstance(rc,dict) or rc.get('effect_status')!='applied_final':
                    decision='no_correlated_final_receipt'
                elif any(rc.get(k)!=o[k] for k in ('tenant','book','receiver','incarnation','reservation','generation','client_key')) or rc.get('command_sha256')!=row['req_digest'] or row['req_digest']!=sha(o):
                    decision='order_link_mismatch'
                elif (type(rc.get('filled')) is not int or rc['filled']!=o['quantity'] or type(rc.get('notional_cents')) is not int
                      or rc['notional_cents']!=o['quantity']*o['price_cents'] or rc.get('currency')!='USD' or type(rc.get('fees_cents')) is not int
                      or rc['fees_cents']!=0 or not isinstance(rc.get('effect_ref'),str) or not rc['effect_ref'].startswith(o['receiver']+'/') or not rc['effect_ref'][len(o['receiver'])+1:].isdigit()):
                    decision='effect_mismatch'
                else:
                    decision='confirmed_exact_local_receipt';ref=rc['effect_ref']
                    if row['state']=='unresolved':
                        c.execute('INSERT INTO confirmations (book,receipt_sha,ref) VALUES (?,?,?)',('A',sha(rc),ref))
                        c.execute("UPDATE jobs SET state='confirmed' WHERE book='A' AND state='unresolved'")
            c.execute('INSERT INTO observations (digest,decision) VALUES (?,?)',(d,decision))
        return {'pid':os.getpid(),'decision':decision,'ref':ref}
    finally:c.close()
if __name__=='__main__':print(json.dumps(process(*sys.argv[1:])))
