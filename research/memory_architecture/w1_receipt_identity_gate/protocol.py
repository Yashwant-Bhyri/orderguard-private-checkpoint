"""Detached fixture contract; no I/O, integration, money movement, or production keys."""
import hashlib
import hmac
import json

def blob(x):
    return json.dumps(x, sort_keys=True, separators=(",",":"), allow_nan=False).encode()

def digest(x):
    return hashlib.sha256(blob(x)).hexdigest()

SCOPE = ("t", "A", "sim-rx", "ord/1")
SCOPE_KEYS = ("tenant", "book", "receiver", "incarnation")
ECON = ("state", "filled", "notional", "fees", "currency")
BASE = dict(zip(SCOPE_KEYS, SCOPE), issuer="fixture-sim-rx", occurrence="o0", revision=42,
            state="canceled", filled=2, notional=2000, fees=0, currency="USD",
            contract="immutable-final.no-bust.no-amend.v1")
OLD = {**BASE, "occurrence":"signed-prior", "revision":41, "state":"partial",
       "filled":1,"notional":1000}
def tuple_at(d, fields):
    return tuple(d[k] for k in fields)

def packet(key, delivery, p):
    # MAC stands in for authenticated observation only; trust store and route are fixture-local.
    return (delivery, p, hmac.digest(key, blob(p), "sha256"))

class Reference:
    def __init__(self,key):
        self.key = key
        self.dscope = {}  # delivery ids scoped by authenticated source/receiver, not by payload book
        self.observed = {}
        self.archive = []
        self.held = set()
        self.graph = {"A":{"cap:X"}, "B":{"cap:X"}, "C":{"cap:C"}}
        self.accounts = {"A":3000,"B":0,"C":0}
        self.cap = {"cap:X":12000, "cap:C":3000}
        self.reservation = 5000
        self.fills = self.released = self.settlements = 0
        self.anchor = None
        # Synthetic enrolled manifest: these historical economics are positively confirmed.
        self.history = {41: tuple_at(OLD, ECON)}
        self.context = {"reservation_id":"r1","decision_id":"a1","account":"A"}

    def new_risk(self,book,qty_cents=1000):
        # Read-only admission *probe*. Deliberately no simulated trade/side effect.
        for pool in self.graph[book]:
            used = sum(self.accounts[b] for b in self.graph if pool in self.graph[b])
            if pool in self.held or used + qty_cents > self.cap[pool]:
                return "hold"
        return "allow"

    def hold(self,kind):
        self.held |= self.graph["A"]
        return kind

    def receive(self,delivery,p,mac):
        # All inputs use a single known route; authenticated source contract permits A only.
        # Preserve raw attempts separately from authenticated source/economic identity.
        i=len(self.archive)+1
        self.archive.append({"arrival":i,"delivery":delivery,"claimed_occurrence":p["occurrence"],
                             "wire_hex":blob(p).hex(),"mac_hex":mac.hex()})
        if p["issuer"]!="fixture-sim-rx" or not hmac.compare_digest(hmac.digest(self.key,blob(p),"sha256"),mac):
            return "unverified"
        if (p["tenant"],p["book"],p["receiver"])!=SCOPE[:3]:
            return "wrong_route"
        delivery_key=(p["tenant"],p["receiver"],delivery)
        occurrence_key=(p["issuer"],p["receiver"],p["occurrence"])
        sig=digest(p)
        dprev=self.dscope.get(delivery_key); oprev=self.observed.get(occurrence_key)
        self.dscope.setdefault(delivery_key,sig)
        self.observed.setdefault(occurrence_key,sig)
        if dprev is not None and dprev!=sig:
            return self.hold("delivery_conflict")
        if oprev is not None and oprev!=sig:
            return self.hold("source_conflict")
        if dprev==sig:
            return "transport_retry"
        if oprev==sig:
            return "source_redelivery"
        if tuple_at(p,SCOPE_KEYS)!=SCOPE:
            return self.hold("unbound_lineage")
        if p["contract"]!=BASE["contract"]:
            return self.hold("unsupported_semantics")
        if self.anchor is None:
            # Fixture starts with one known pending reservation and no prior applied fill.
            if p!=BASE:
                raise ValueError("expected enrolled original terminal receipt")
            self.anchor=dict(p)
            self.fills=p["notional"]; self.accounts["A"]+=self.fills
            self.released=self.reservation-self.fills; self.reservation=0; self.settlements+=1
            return "original_settled"
        rev=p["revision"]; finalrev=self.anchor["revision"]
        if type(rev) is not int:
            return self.hold("reconcile")
        economics=tuple_at(p,ECON)
        if rev < finalrev:
            if economics==self.history.get(rev):
                return "historical_only"
            return self.hold("reconcile")
        if economics==tuple_at(self.anchor,ECON):
            return "equivalent_terminal"
        return self.hold("reconcile")

    def ledger(self):
        return (self.settlements,self.released,self.reservation,self.fills,dict(self.accounts),dict(self.context))

    def probes(self):
        return [self.new_risk(b) for b in ("A","B","C")]
