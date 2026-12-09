"""Offline, synthetic, single-writer v0. No broker, network clients or model APIs."""
import argparse
import hashlib
import importlib.util
import json
import sqlite3
import sys
import time
from dataclasses import dataclass, field
from pathlib import Path

HERE = Path(__file__).resolve().parent
VERSION = "og-sim-v0"
LIMIT = 2**62-1
RECIPIENT = "paper-reviewer-stub/v0"
ROLE = "fixture-reviewer"


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, HERE.parent / path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


# Deliberate source-level imports of the existing prototypes, not reimplementations.
proof = load("og_w1_scoped_proof", "w1_proof_receipt/candidate.py")
risk = load("og_w1_paper_projection", "paper_risk_retry_candidate/candidate.py")


class Invalid(ValueError):
    pass


def need(ok, why):
    if not ok:
        raise Invalid(why)


def canon(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=True, allow_nan=False).encode("ascii")


def integer(value):
    return type(value) is int and 0 <= value <= LIMIT


def ident(value):
    return type(value) is str and bool(value.strip()) and len(value) <= 256


def no_dupes(pairs):
    result = {}
    for k,v in pairs:
        need(k not in result,"duplicate_json_key")
        result[k] = v
    return result


def parse(line):
    return json.loads(line, object_pairs_hook=no_dupes,
                      parse_constant=lambda _: (_ for _ in ()).throw(Invalid("nonfinite_number")))


def shape(row, required, optional=()):
    need(isinstance(row,dict),"not_object")
    required = set(required) | {"v","op","seq","tenant","book"}
    need(required <= set(row) <= required | set(optional),"missing_or_unknown_field")


def phase(trace, name, since, fact, **fields):
    now = time.perf_counter_ns()
    trace.append({"phase":name,"elapsed_ns":now-since,"result":fact,**fields})
    return now


def adapter(payload, mode):
    """Pure simulator stand-in. The only input besides mode is the exact received byte buffer."""
    packet = parse(payload)
    return {"receiver_sha256":hashlib.sha256(payload).hexdigest(),
            "kind":"abstain" if mode == "abstain" else "proposal",
            "request_id":packet["request_id"],"units":packet["requested_units"]}


@dataclass
class Book:
    scope: dict
    key: str
    cap: int
    closed: bool = False
    frozen: bool = False
    kinds: set = field(default_factory=set)
    events: dict = field(default_factory=dict)
    decisions: dict = field(default_factory=dict)
    orders: dict = field(default_factory=dict)


class Harness:
    def __init__(self, proofs=":memory:", ledger=":memory:", adapter_fn=adapter):
        self.store = proof.Store(proofs)
        self.paper = risk.Paper(ledger)
        self.adapter = adapter_fn
        self.seq = 0
        self.books = {}

    def close(self):
        self.store.db.close()
        self.paper.db.close()

    def freeze(self, b):
        self.paper.freeze(b.key)
        b.frozen = True

    def snapshot(self, b):
        position,reserved,_ = self.paper.snapshot(b.key)
        return {"cap_cents":b.cap,"position_cents":position,"reserved_cents":reserved,
                "projected_cents":position+reserved}

    def apply(self, r):
        need(isinstance(r,dict) and r.get("v")==VERSION,"bad_version_or_row")
        need(integer(r.get("seq")) and r["seq"]==self.seq+1,"sequence_not_contiguous")
        need(ident(r.get("tenant")) and ident(r.get("book")),"bad_scope")
        op = r.get("op")
        base = {k:r[k] for k in ("v","op","seq","tenant","book")}
        key = (r["tenant"],r["book"])
        b = self.books.get(key)
        if op == "begin":
            shape(r,["cap_cents","position_cents"])
            need(b is None,"duplicate_begin")
            need(integer(r["cap_cents"]) and integer(r["position_cents"]) and r["position_cents"]<=r["cap_cents"],"bad_limits")
            b = Book({"tenant":key[0],"book":key[1],"role":ROLE},canon(key).decode(),r["cap_cents"])
            self.paper.book(b.key,r["position_cents"],b.cap)
            self.books[key]=b
            out = {"status":"ok","reason":"scope_opened"}
        elif op == "decision":
            shape(r,["request_id","units","now_ms"],["read_cut","adapter"])
            need(ident(r["request_id"]) and integer(r["units"]) and r["units"]>0 and integer(r["now_ms"]),"bad_decision")
            need(integer(r.get("read_cut",r["seq"]-1)) and r.get("adapter","propose") in ("propose","abstain"),"bad_cut_or_adapter")
            if not b or b.closed:
                out={"status":"blocked","reason":"scope_not_open","verdict":"HOLD","packet_sha256":None,
                     "evidence_ids":[],"proposed_cents":None,"phases":[]}
            else:
                out = self.decide(b,r)
            out["request_id"] = r["request_id"]
        elif op in ("event","end"):
            need(b is not None and not b.closed,"scope_not_open")
            if op == "end":
                shape(r,[])
                b.closed = True
                out={"status":"ok","reason":"scope_closed"}
            else:
                out=self.event(b,r)
        else:
            raise Invalid("unknown_op")
        self.seq=r["seq"]
        if b:
            base.update(self.snapshot(b))
        else:
            base.update(dict.fromkeys(("cap_cents","position_cents","reserved_cents","projected_cents")))
        return {**base,**out}

    def event(self,b,r):
        kind=r.get("kind")
        extra={"authority":["active"],"quote":["price_cents","asof_ms","max_age_ms"],"note":["text"],
               "receipt":["request_id","state","cumulative_units"]}
        need(type(kind) is str and kind in extra,"unknown_event_kind")
        shape(r,["id","kind",*extra[kind]])
        need(ident(r["id"]),"bad_event_id")
        if kind=="authority":
            need(type(r["active"]) is bool,"bad_authority")
        if kind=="quote":
            need(all(integer(r[k]) for k in extra[kind]),"bad_quote")
        if kind=="note":
            need(type(r["text"]) is str,"bad_note")
        if kind=="receipt":
            need(ident(r["request_id"]) and r["state"] in ("partial","filled","canceled","unknown") and integer(r["cumulative_units"]),"bad_receipt")
        fields={k:r[k] for k in ["id","kind",*extra[kind]]}
        digest=hashlib.sha256(canon(fields)).digest()
        old=b.events.get(r["id"])
        if old is not None:
            if old==digest:
                return {"status":"replayed","reason":"duplicate_event"}
            self.freeze(b)
            return {"status":"blocked","reason":"conflicting_event_id"}
        b.events[r["id"]]=digest
        raw=canon({**fields,"seq":r["seq"]})
        self.store.apply(dict(op="source",scope=b.scope,occ=r["id"],revision="1",published=r["seq"],
                              observed=r["seq"],body_b64=proof.enc(raw)))
        if kind in ("quote","authority"):
            self.store.apply(dict(op="put",scope=b.scope,entity="fixture",field=kind,occ=r["id"],revision="1",
                                  start=0,end=len(raw),value_b64=proof.enc(raw),effective=r["seq"]))
            b.kinds.add(kind)
        if kind!="receipt":
            return {"status":"ok","reason":kind+"_recorded"}
        request=r["request_id"]
        if request not in b.orders:
            self.freeze(b)
            return {"status":"blocked","reason":"unknown_paper_order"}
        price=b.orders[request]
        if r["state"]=="unknown":
            # An unverified fill hint is not a fill and not authority to release.
            return {"status":"ok","reason":"unverified_no_release"}
        cents=r["cumulative_units"]*price
        if cents>LIMIT:
            self.freeze(b)
            return {"status":"blocked","reason":"invalid_receipt_overflow"}
        result=self.paper.observe(b.key,request,r["id"],r["state"].upper(),cents,fixture_authority=True)
        if result in ("UNKNOWN_ORDER","CONFLICT","RECONCILE"):
            self.freeze(b)
            return {"status":"blocked","reason":"reconciliation_required"}
        return {"status":"ok","reason":"paper_"+result.lower()}

    def decide(self,b,r):
        request=r["request_id"]
        units=r["units"]
        mode=r.get("adapter","propose")
        cut=r.get("read_cut",r["seq"]-1)
        # Same request may be retried later. It never grants a second dispatch.
        # explicit cut and timestamp belong to the original observation; conflict
        # detection keys on action identity (scope implied), size and adapter mode.
        identity=(units,mode)
        prev=b.decisions.get(request)
        if prev:
            if prev[0]==identity:
                return {**prev[1],"status":"replayed","reason":"historical_label_not_new_admission",
                        "phases":[],"replay_of_seq":prev[2]}
            self.freeze(b)
            return {"status":"blocked","verdict":"HOLD","reason":"conflicting_request_id","packet_sha256":None,
                    "evidence_ids":[],"proposed_cents":None,"phases":[]}

        trace=[]
        t=time.perf_counter_ns()
        snap=self.snapshot(b)
        t=phase(trace,"paper_snapshot",t,"single_book_projection",**snap)
        fields={}
        leaves={}
        digest=None
        proposed=None
        packet_name="decision:"+str(r["seq"])
        def finish(verdict,reason):
            phase(trace,"hard_gate",t,reason,verdict=verdict)
            out={"status":"decided","verdict":verdict,"reason":reason,"packet_sha256":digest,
                 "evidence_ids":[fields[k]["id"] for k in sorted(fields)],"proposed_cents":proposed,
                 "phases":trace,"packet_id":packet_name if digest else None,"read_cut":cut}
            b.decisions[request]=(identity,out,r["seq"])
            return out

        if cut!=r["seq"]-1:
            return finish("HOLD","noncurrent_read_cut")
        proof_cut=self.store.head()
        for k in ("authority","quote"):
            if k not in b.kinds:
                continue
            rd=self.store.apply(dict(op="read",scope=b.scope,entity="fixture",fields=[k],valid_at=cut,cut=proof_cut))
            leaf=rd["cells"][k]
            # Verify candidate's opaque leaf against its immutable scoped source.
            origin=self.store.apply(dict(op="origin",scope=b.scope,entity="fixture",field=k,commit=leaf["commit"],
                        **{x:leaf[x] for x in ("occ","revision","start","end","source_digest","value_b64")}))
            record=parse(proof.dec(origin["value_b64"]))
            need(record["seq"]<=cut and record["id"]==origin["occ"] and record["kind"]==k,"scope_or_cut_mismatch")
            fields[k]=record
            leaves[k]={x:origin[x] for x in ("occ","revision","start","end","source_digest","commit")}
        t=phase(trace,"read_context",t,"scoped_quote_spans_verified",wire_cut=cut,proof_cut=proof_cut,leaf_count=len(fields))
        packet=canon({"version":"og-paper-packet-v0","scope":b.scope,"recipient":RECIPIENT,"request_id":request,
                      "requested_units":units,"now_ms":r["now_ms"],"read_cut":cut,"proof_cut":proof_cut,
                      "facts":fields,"proof":leaves,"paper":snap})
        cap=self.store.apply(dict(op="capture",scope=b.scope,packet=packet_name,boundary="model_request",
                                  recipient=RECIPIENT,cut=proof_cut,body_b64=proof.enc(packet)))
        env=self.store.apply(dict(op="packet",scope=b.scope,packet=packet_name,boundary="model_request",
                                  recipient=RECIPIENT,digest=cap["digest"]))
        digest=env["digest"]
        received=proof.dec(env["body_b64"])
        t=phase(trace,"capture",t,"exact_packet_archived",receiver=RECIPIENT,bytes=len(received),sha256=digest)
        try:
            response=self.adapter(received,mode)
            response_ok=(type(response) is dict and set(response)=={"receiver_sha256","kind","request_id","units"}
                         and response["receiver_sha256"]==digest and response["request_id"]==request
                         and type(response["units"]) is int and response["units"]==units
                         and response["kind"] in ("proposal","abstain"))
        except Exception:
            response_ok=False
        if not response_ok:
            return finish("HOLD","invalid_model_response")
        t=phase(trace,"model_stub",t,response["kind"],receiver_sha256=response["receiver_sha256"])
        if response["kind"]=="abstain":
            return finish("HOLD","adapter_abstained")
        if b.frozen:
            return finish("HOLD","scope_frozen")
        if "authority" not in fields:
            return finish("HOLD","no_authority")
        if not fields["authority"]["active"]:
            return finish("REFUSE","inactive_authority")
        if "quote" not in fields:
            return finish("HOLD","no_quote")
        q=fields["quote"]
        price=q["price_cents"]
        if not price or not 0<=r["now_ms"]-q["asof_ms"]<=q["max_age_ms"]:
            return finish("HOLD","invalid_or_stale_quote")
        cost=units*price
        proposed=snap["projected_cents"]+cost
        if proposed>b.cap:
            return finish("REFUSE","cap_exceeded")
        # Existing candidate's transactional cap check is the economic gate.
        result=self.paper.attempt(b.key,request,cost)
        if result!="ALLOW":
            return finish("HOLD","paper_candidate_did_not_admit")
        b.orders[request]=price
        return finish("ALLOW","within_cap_reserved")


def cli():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("tape",nargs="?",help="UTF-8 JSONL file (default stdin)")
    ap.add_argument("--artifacts",type=Path,help="NEW directory to retain synthetic proof/ledger SQLite databases; otherwise in memory")
    args=ap.parse_args()
    db=[":memory:",":memory:"]
    if args.artifacts:
        args.artifacts.mkdir(parents=True,exist_ok=False)
        db=[str(args.artifacts/n) for n in ("proof.sqlite","paper.sqlite")]
    engine=Harness(*db)
    src=open(args.tape,encoding="utf-8") if args.tape else sys.stdin
    try:
        for n,line in enumerate(src,1):
            if not line.strip(): continue
            try:
                out=engine.apply(parse(line))
            except (ValueError,KeyError,TypeError,sqlite3.Error) as ex:
                print(json.dumps({"status":"tape_error","line":n,"last_accepted_seq":engine.seq,"reason":str(ex)}),file=sys.stderr)
                return 2
            print(json.dumps(out,separators=(",",":")))
        if not engine.books or any(not b.closed for b in engine.books.values()):
            print(json.dumps({"status":"tape_error","reason":"unfinished_or_empty_tape"}),file=sys.stderr)
            return 2
        return 0
    finally:
        if args.tape: src.close()
        engine.close()


if __name__=="__main__":
    raise SystemExit(cli())
