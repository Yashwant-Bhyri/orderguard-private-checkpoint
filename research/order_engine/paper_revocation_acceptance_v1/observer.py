"""Test-only forwarding hook for registered Node entries in the fresh disposable native campaign."""
import hashlib,json,os,sqlite3,subprocess,sys
from pathlib import Path

def observe(real_node,package,witness):
    args=sys.argv[1:]
    program=Path(args[0]);assert program.parent.resolve()==package
    if program.name=='closed.mjs':
        assert len(args)==2
        os.execv(real_node,[real_node,*args])
    assert program.name=='actor.cjs' and len(args)==3 and args[1] in ('init','deliver')
    phase,case=args[1],Path(args[2]);assert case.name in ('race','clean','other')
    if phase=='init':os.execv(real_node,[real_node,*args])
    raw=sys.stdin.buffer.read();req=json.loads(raw)
    def ro(p):return sqlite3.connect(p.as_uri()+"?mode=ro&immutable=1",uri=True)
    def h(p):return hashlib.sha256(p.read_bytes()).hexdigest()
    with ro(case/'caller.sqlite') as c:encoded,digest=c.execute('select anchor,digest from attempt where slot=1').fetchone()
    if isinstance(encoded,str):encoded=encoded.encode()
    assert hashlib.sha256(encoded).hexdigest()==digest; anchor=json.loads(encoded);a=anchor["action"];cfg=anchor["enrollment"]
    assert req=={"symbol":a["symbol"],"side":a["side"],"quantity":a["quantity"],"limitPrice":a["limit_price"],"clientOrderId":cfg["client_order_id"]}
    with ro(case/'receiver.sqlite') as db:
        n0=db.execute('select count(*) from events').fetchone()[0]
        assert n0==0 and db.execute('select count(*) from orders').fetchone()==(0,)
        assert db.execute("select v from meta where k='revoked_seq'").fetchone() is None
        pol=json.loads(db.execute("select v from meta where k='paper_policy'").fetchone()[0])
        assert cfg["mandate_id"]==pol["parentId"] and cfg["receiver_epoch"]=="native-policy:"+pol["ledgerId"]
    other_path=case.parent/'other'/'receiver.sqlite'
    before=h(other_path)
    proc=subprocess.run([real_node,*args],input=raw,capture_output=True)
    assert proc.returncode==0
    result=json.loads(proc.stdout)
    assert result["input"]==req
    with (witness/(case.name+'.json')).open('x') as f:
        json.dump({"anchor_digest":digest,"book":cfg["book"],"verified_equal_request":req,"pristine_receiver_events":n0,"same_signed_parent":True,"same_receiver_epoch":True,
                "exact_return":result["call_return"],"issuer_reads":result["issuer_reads"],"fault_observations":result["observations"],
                "revoked_at_return":result["revoked_at_return"],"other_file_sha_before":before,"other_file_sha_after":h(other_path)},f)
    sys.stdout.buffer.write(proc.stdout)
