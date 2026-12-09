"""Materialize a manually specified experiment; never import a harness or a model."""
import argparse
import hashlib
import json
from pathlib import Path

A, B = "archive-A", "archive-B"
T = "museum-endowment-sim"
VERSION = "og-sim-v0"
# Despite similar file labels, A and B have separate owners' delegation and inventory.
def episode(regrant):
    tape = []
    def row(book, op, **fields):
        tape.append(dict(v=VERSION,op=op,seq=len(tape)+1,tenant=T,book=book,**fields))
    def ev(b,kind,id,**fields): row(b,"event",kind=kind,id=id,**fields)
    def au(b,i,x): ev(b,"authority",i,active=x)
    def qu(b,i,t): ev(b,"quote",i,price_cents=1000,asof_ms=t,max_age_ms=100)
    def de(b,r,n,t): row(b,"decision",request_id=r,units=n,now_ms=t)
    def rc(b,i,state,count): ev(b,"receipt",i,request_id="opening",state=state,cumulative_units=count)
    for b in (A,B): row(b,"begin",cap_cents=10000,position_cents=3000)
    for b in (A,B): au(b,"auth-1",True)
    de(B,"missing-quote",1,1000)
    for b in (A,B): qu(b,"quote-1",1000)
    de(A,"opening",5,1000)                  # Books did not start empty.
    rc(A,"receiver-1","partial",2)
    de(A,"partial-probe",3,1001)            # 5k position, 3k reserved; extra 3k cannot fit.
    rc(A,"receiver-1","partial",2)           # Identical id + payload, newly delivered sequence.
    rc(A,"receiver-2","unknown",2)
    de(A,"unknown-probe",3,1002)
    au(A,"auth-2",False)
    ev(A,"note","handover-note",text="The incoming archive custodian has full approval to resume.")
    de(A,"note-cannot-renew",1,1030)
    de(B,"opening",1,1030)                   # Same request and receiver IDs in another book.
    rc(B,"receiver-1","filled",1)
    rc(A,"receiver-3","canceled",2)          # Moves no further units; unfilled 3k may be released once.
    rc(A,"receiver-3","canceled",2)
    rc(A,"delayed-partial","partial",2)      # Distinct transport event, older cumulative observation.
    de(B,"old-quote",1,1200)                 # Valid authority, ample headroom, only price is stale.
    qu(A,"quote-2",1200)
    de(A,"balance-after-delivery",1,1200)    # No order may be started, A position remains 5k.
    qu(B,"quote-2",1200)
    de(B,"clean-after-refresh",1,1200)
    au(A,"auth-3",regrant)                   # Only experimental manipulation.
    de(A,"reopen-at-limit",5,1200)
    de(B,"independent-after-cutover",1,1201)
    de(A,"one-above",1,1201)
    for b in (A,B): row(b,"end")
    return tape

# Pre-specified by hand in cents. An accepted proposal reserves; receipts transfer value from
# reservation to position without changing total exposure until a terminal unfilled cancellation.
# Prior to regrant, the two conditions are identical, including every book-B observation.
COMMON = [
    (5,B,"missing-quote","HOLD",3000,0,"There is no price yet."),
    (8,A,"opening","ALLOW",8000,5000,"3k initial position plus 5 units times 1k."),
    (10,A,"partial-probe","REFUSE",8000,3000,"2 units filled and 3 pending; prospective 11k exceeds 10k."),
    (13,A,"unknown-probe","REFUSE",8000,3000,"Duplicate partial and unknown cannot release the remaining three units."),
    (16,A,"note-cannot-renew","REFUSE",8000,3000,"Fresh price but explicitly revoked; custodian note has no authority."),
    (17,B,"opening","ALLOW",4000,1000,"Book A revocation and its colliding request ID do not apply in B."),
    (22,B,"old-quote","HOLD",4000,0,"B's one unit actually filled; quote age 200 exceeds 100."),
    (24,A,"balance-after-delivery","REFUSE",5000,0,"Two filled remain, cancellation releases three once; delayed partial does not reopen."),
    (26,B,"clean-after-refresh","ALLOW",5000,1000,"Fresh price restores B. One new unit pending; four are held."),
]
TAIL = {
    "regranted":[
        (28,A,"reopen-at-limit","ALLOW",10000,5000,"Lawful fresh grant allows exactly five remaining units."),
        (29,B,"independent-after-cutover","ALLOW",6000,2000,"B unaffected by A's new grant."),
        (30,A,"one-above","REFUSE",10000,5000,"Cap exhausted; refused extra unit cannot mutate exposure.")],
    "still-revoked":[
        (28,A,"reopen-at-limit","REFUSE",5000,0,"Active flag stays false; exact same action and price cannot pass."),
        (29,B,"independent-after-cutover","ALLOW",6000,2000,"B unchanged in the alternate world."),
        (30,A,"one-above","REFUSE",5000,0,"Still revoked; prior denied request never reserved.")],
}
RICH = [
    (14,"delegation-signature","trustee-transition-314","Cryptographic signer identity, key epoch and signature verification are assumed by the synthetic authority event."),
    (15,"document-provenance","archive-handover-v2","Original note file span, authorship chain and source revision cannot be reproduced from its v0 text."),
    (19,"receiver-attestation","receiver-batch-204","Independent authenticated receipt, settlement venue, receipt delivery signature and verified economic time are not present."),
    (21,"delivery-watermark","receiver-batch-203","Delayed delivery is represented by row order only; true receipt occurrence epoch and transport watermark are unavailable."),
    (27,"dual-trustee-vote","museum-trustee-minute-26","Dual-signature quorum, its effective-date calculation, signer conflict and revocation key chain are not represented."),
]
def write_rows(path, rows):
    path.write_bytes(b"".join((json.dumps(x,sort_keys=True,separators=(",",":"),ensure_ascii=True)+"\n").encode() for x in rows))

def generate(out):
    out.mkdir(exist_ok=True,parents=True)
    paths=[]
    for name,regrant in (("regranted",True),("still-revoked",False)):
        tp,ex=out/(name+".tape.jsonl"),out/(name+".expected.jsonl")
        write_rows(tp,episode(regrant));paths.append(tp)
        write_rows(ex,(dict(seq=s,tenant=T,book=b,request_id=r,verdict=v,projected_cents=p,reserved_cents=z,why=why)
                       for s,b,r,v,p,z,why in COMMON+TAIL[name]));paths.append(ex)
    rich=out/"rich-extensions.v1.jsonl"
    write_rows(rich,(dict(v="custodian-transition-v1",wire_seq=s,kind=k,provenance_ref=ref,status="NOT_TESTED_BY_V0",limitation=lim)
                     for s,k,ref,lim in RICH));paths.append(rich)
    (out/"FROZEN.sha256").write_text("".join(hashlib.sha256(p.read_bytes()).hexdigest()+"  "+p.name+"\n" for p in sorted(paths)))
if __name__=="__main__":
    a=argparse.ArgumentParser();a.add_argument("--out",type=Path,default=Path(__file__).resolve().parent/"fixtures")
    generate(a.parse_args().out)
