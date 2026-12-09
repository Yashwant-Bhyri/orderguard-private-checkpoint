"""Offline authored paper fixture. Does not touch any operational store."""
from pathlib import Path
import json,hashlib,sys
D=Path(__file__).resolve().parent;sys.path.insert(0,str(D.parents[2]/"python"))
from orderguard_memory.store import Memory
from orderguard_guard.accountability import Ledger
S="fictional/foundation/book/generation-3"
def build(target):
    target.mkdir(exist_ok=True)
    if any(target.iterdir()):raise SystemExit("fresh empty directory required")
    mem=Memory(target/"sources.sqlite");ledger=Ledger(); registry={}; n=0
    def source(sid,role,x):
        nonlocal n
        n+=1
        raw=json.dumps(dict(x,scope=S,currency="USD",payee="fictional-archive"),sort_keys=True,separators=(",",":"))
        mem.add(sid,f"2026-05-{n:02d}T00:00:00Z","paper_source",role,sid,raw)
        registry[sid]=role
    for key,due,payment in (("storage",6000,"T17"),("scanning",4000,"T17"),("mail",2500,"T04")):
        sid=f"terms/{key}";it=ledger.add("obligation",f"Reconcile the fictional {key} invoice","2026-04-28",due="2026-05-01",source=sid)
        source(sid,"terms",dict(duty=it["id"],due_cents=due,candidate_payment=payment))
    main=dict(payment="T17",amount_cents=10000,final=True)
    source("bank/statement","bank",main)
    source("bank/advice-copy","bank",main)
    source("bank/independent","bank",dict(payment="T04",amount_cents=2500,final=True))
    ind=[dict(effect="line-mail",duty="B3",cents=2500)]
    split=[dict(effect="line-storage",duty="B1",cents=6000),dict(effect="line-scan",duty="B2",cents=4000)]
    source("remit/mail","allocation",dict(payment="T04",lines=ind))
    source("desk/reconstruction","desk_note",dict(payment="T17",lines=split))
    source("remit/T17","allocation",dict(payment="T17",lines=split))
    source("bank/disputed-amount","bank",dict(main,amount_cents=9000))
    assert mem.verify();mem.db.close();(target/"obligations.json").write_text(ledger.dumps())
    pin=dict(scope=S,allowed=registry,pins={name:hashlib.sha256((target/name).read_bytes()).hexdigest() for name in ("sources.sqlite","obligations.json")})
    (target/"enrollment.json").write_text(json.dumps(pin,indent=2)+"\n")
if __name__=="__main__":build(Path(sys.argv[1]))
