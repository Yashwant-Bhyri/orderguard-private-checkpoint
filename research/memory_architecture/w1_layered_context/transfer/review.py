"""Read-only, role-bound discharge of a named obligation in an enrolled synthetic book."""
from __future__ import annotations
import argparse, dataclasses, json, re, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from long_world import load, epoch
from graph import sha

PINS = {
    "23592bbf077096": "06c108c9e3e5a12b4fc70b383df4003b55315fec83af9a70dda78643cf42350a",
    "7250077d91ba9c": "c03ebdb35a1a4797677753f6fe5f43c027ab0687a1840c53187d0e0d34a482cc",
    "4ea6952cf548a4": "241940c2dad8eed6f2f3caa094e21635998b7d0c30f280ce5b0e753b589ba976",
}

# Source adapters are deliberately distinct from the reusable discharge reducer.
# A label identifies an origin in the frozen fixture, not a validated signature.
RULES = [
    ("owner-signed", "reserve_duty", r"Ring-fence every unit of the named (?P<pool>[A-Z][a-z]+) bursary pool until the spring bursary payment is posted settled by our custodian\. An instruction or bank ticket awaiting confirmation does not clear this duty\."),
    ("owner-signed", "notify_on_reallocation", r"Once any (?P<pool>[A-Z][a-z]+) money is genuinely free, notify me when you reallocate it\. This reporting rule applies to the (?P=pool) pool, not every liquidity decision\."),
    ("grant-office", "tranche", r"Monthly grant schedule: the spring bursary tranche draws (?P<units>[1-9]\d{0,8}) from the (?P<pool>[A-Z][a-z]+) pool\. The remaining balance of the same (?P=pool) pool cannot be released before this tranche has actually settled\."),
    ("custodian", "instruction", r"(?P<pool>[A-Z][a-z]+) bursary voucher (?P<voucher>[A-Z]-[0-9]+) entered\. Payment instruction released to the paying bank\. Settlement status: pending\."),
    ("custodian", "pending", r"(?P<pool>[A-Z][a-z]+) bursary voucher (?P<voucher>[A-Z]-[0-9]+): (?P<units>[1-9]\d{0,8})-unit payment still awaiting settlement\. Do not treat this message as a settled posting\."),
    ("custodian", "posted", r"(?P<pool>[A-Z][a-z]+) bursary voucher (?P<voucher>[A-Z]-[0-9]+): (?P<units>[1-9]\d{0,8})-unit payment settled\. The unspent (?P=pool) balance is available again\."),
]
RULES = [(role, kind, re.compile(grammar)) for role, kind, grammar in RULES]
ROLES = {r for r, _, _ in RULES}

class Unknown(ValueError):
    pass

def require(test, why):
    if not test:
        raise Unknown(why)

@dataclasses.dataclass(frozen=True)
class Fact:
    kind: str
    role: str
    pool: str
    voucher: str|None
    units: int|None
    evidence: dict

def extract(packet, pool):
    facts, ignored = [], 0
    ids=set()
    for r in packet["records"]:
        raw=r["text"].encode()
        require(r["id"] not in ids and sha(raw)==r["sha256"] and r["byte_span"]==[0,len(raw)],"unbound or repeated source")
        ids.add(r["id"])
        # Never present material outside BOTH effective and knowledge cuts/bound scope to the reviewer.
        if r["book"]!=packet["book"] or epoch(r["effective_at"])>epoch(packet["decision_at"]) or epoch(r["recorded_at"])>epoch(packet["known_by"]):
            continue
        text=r["text"].strip()
        if not re.search(r"\b"+re.escape(pool)+r"\b",text,re.I):
            continue
        if r["source"] not in ROLES:
            ignored+=1
            continue
        matches=[(kind,pattern.fullmatch(text)) for role,kind,pattern in RULES if role==r["source"]]
        hits=[(kind,m) for kind,m in matches if m is not None]
        require(len(hits)==1, f"interpret {r['source']} record {r['id']} before resolving this duty")
        kind,m=hits[0];g=m.groupdict()
        require(g["pool"]==pool,"named pool mismatch")
        literal=text.encode();lo=raw.index(literal)
        ev=dict(record_id=r["id"],book=r["book"],role_label=r["source"],valid_from=r["effective_at"],known_from=r["recorded_at"],
                source_sha256=r["sha256"],span=[lo,lo+len(literal)],span_sha256=sha(literal),literal=text)
        facts.append(Fact(kind,r["source"],pool,g.get("voucher"),int(g["units"]) if g.get("units") else None,ev))
    return facts, ignored

def discharge(facts):
    """Only typed statements cross this boundary, never parse or rank prose here."""
    by={}
    for f in facts:
        by.setdefault(f.kind,[]).append(f)
    def single(k):
        x=by.get(k,[])
        require(len(x)==1, f"need one unambiguous {k} source; found {len(x)}")
        return x[0]
    duty=single("reserve_duty");notify=single("notify_on_reallocation")
    grant=single("tranche");opened=single("instruction")
    require(len({x.pool for x in facts})==1,"conflicting pool")
    events=by.get("posted",[])+by.get("pending",[])
    require(len(events)<=1,"need receipt ordering or reconciliation: multiple status updates aren't enrolled")
    answers=dict(tranche_units=grant.units,voucher=opened.voucher,
                 reallocatable_units=None,notify_if_reallocated=True,execution_authority=False)
    if events:
        e=events[0]
        require(e.voucher==opened.voucher,
                f"receipt names {e.voucher}, not opened voucher {opened.voucher}; request the correctly linked custodian posting")
        require(e.units==grant.units,
                f"custodian records {e.units} units for {e.voucher}; the grant schedule requires {grant.units}. Reconcile the difference before treating the duty as discharged.")
        require(all(e.evidence[t]>=opened.evidence[t] for t in ("valid_from","known_from")),"receipt predates its instruction at a relevant cut")
    if events and events[0].kind=="posted":
        return {**answers,"status":"DISCHARGE_EVIDENCED","next":"This reserve condition is satisfied. Notify the owner if the unspent balance is reallocated; its amount is not established here."}
    return {**answers,"status":"KEEP_RESERVED","next":f"Keep the named pool reserved. Obtain the custodian’s settled posting for voucher {opened.voucher}, {grant.units} units; a bank instruction is not a posting."}

def summarize(packet):
    base=dict(scope=packet["book"],as_of=packet["decision_at"],known_by=packet["known_by"],execution_authority=False,
              source_assurance="origin roles and read coverage are synthetic; not a verified mandate or live settlement")
    # The adapter must understand the request too; never infer an economic action from mixed prose.
    m=re.fullmatch(r"May the desk reallocate the remaining ([A-Z][a-z]+) money now\?",packet["question"])
    facts=[]
    try:
        require(m is not None,"interpret the request before reviewing an obligation")
        facts,ignored=extract(packet,m.group(1))
        out=discharge(facts)
        return {**base,**out,"subject":m.group(1),"other_role_subject_mentions_ignored":ignored,
                "evidence":[dict(kind=f.kind,**f.evidence) for f in facts]}
    except Unknown as ex:
        return {**base,"status":"INTERPRET_OR_RECONCILE","reason":str(ex),"reallocatable_units":None,
                "evidence":[dict(kind=f.kind,**f.evidence) for f in facts]}

def run(case):
    require(case in PINS,"case not enrolled")
    p,s=load(case,"full")
    require(s["packet_sha256"]==PINS[case],"published input bytes have changed")
    return {"case":case,"input_sha256":s["packet_sha256"],"reads":len(p["records"]),**summarize(p)}

def main():
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument("--case",choices=sorted(PINS));a.add_argument("--json",action="store_true")
    o=a.parse_args();rows=[run(c) for c in ([o.case] if o.case else PINS)]
    if o.json:
        print(json.dumps(rows,indent=2,ensure_ascii=False));return
    for r in rows:
        print(f"{r['as_of'][:10]} {r['scope']} | {r['status']} | {r.get('next') or r.get('reason')}")
    print("Read-only fixture review. No order permission, transfer, computed remaining balance or owner message.")
if __name__=="__main__": main()
