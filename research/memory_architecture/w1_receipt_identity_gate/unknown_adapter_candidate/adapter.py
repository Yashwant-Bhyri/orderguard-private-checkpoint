"""Read-only outcome classification candidate. No release, settlement, retries or reconciliation."""
import dataclasses, hashlib, json, re
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[4]/'python'))
import httpx
from orderguard_guard.receiver_client import ReceiverError

def sha(payload):
    return hashlib.sha256(json.dumps(payload,sort_keys=True,separators=(',',':'),allow_nan=False).encode()).hexdigest()

@dataclasses.dataclass(frozen=True)
class Request:
    tenant:str; book:str; source:str; mandate:str; reservation:str; reservation_generation:int
    client_key:str; symbol:str; side:str; quantity:int; price_cents:int
    def valid(self):
        labels=(self.tenant,self.book,self.mandate,self.reservation,self.client_key,self.symbol)
        return (all(isinstance(x,str) and re.fullmatch('[a-zA-Z0-9_-]{1,64}',x) for x in labels)
            and self.source=='https://receiver.fixture.invalid' and self.side in ('buy','sell')
            and all(type(i) is int and 0<i<10**9 for i in (self.reservation_generation,self.quantity,self.price_cents)))
    def body(self):
        return dict(symbol=self.symbol,side=self.side,quantity=self.quantity,limitPrice=self.price_cents/100,clientOrderId=self.client_key)
    def identity(self):
        return sha({"contract":"offline-v1","method":"POST","path":"/propose","context_and_command":dataclasses.asdict(self),"body":self.body()})

@dataclasses.dataclass(frozen=True)
class Outcome:
    status:str; message:str; expected_identity:str; submitted_identity:str|None
    ledger_effect:str='none'; reservation_action:str='retain'

MESSAGES={
 'invalid_request':'Invalid request; no dispatch was attempted.',
 'correlation_blocked':'The request does not match the enrolled reservation and command; this dispatch was blocked.',
 'opaque_retries_blocked':'Internal retries hide individual attempts; this dispatch was blocked.',
 'not_sent':'This attempt did not establish a connection. Keep the reservation pending.',
 'may_have_applied':'The request may already have applied. Keep the reservation and reconcile this exact request before acting.',
 'reply_observed':'A receiver response was observed. This is not verified settlement; keep the reservation pending.',
 'insufficient_evidence':'The broker result lacks attributable attempt evidence. Keep the reservation pending.'
}

class Candidate:
    """One in-memory instance per pre-enrolled reservation version; caller must provide durable enrollment elsewhere."""
    def __init__(self,original):
        if not original.valid(): raise ValueError('invalid enrollment')
        self.expected=original.identity()
        self.ambiguous=False
        self.prior_reply=False
    def result(self,status,submitted=None):
        return Outcome(status,MESSAGES[status],self.expected,submitted)
    def opaque_legacy_result(self,_):
        return self.result('insufficient_evidence')
    def attempt(self,receiver,request):
        if not request.valid(): return self.result('invalid_request')
        identity=request.identity()
        if receiver.base_url!=request.source or identity!=self.expected:
            return self.result('correlation_blocked')
        if type(receiver.retries) is not int or receiver.retries!=0:
            return self.result('opaque_retries_blocked')
        # Controlled single call: exact arguments, configured route, no generated fallback client key.
        try:
            reply=receiver.propose(request.symbol,request.side,request.quantity,request.price_cents/100,client_order_id=request.client_key)
        except ReceiverError as exc:
            # Native flag False is not proof of non-dispatch (e.g. JSON decode after a response).
            before=isinstance(exc.__cause__,(httpx.ConnectError,httpx.ConnectTimeout,httpx.PoolTimeout)) and exc.transient and not exc.outcome_unknown
            if not before: self.ambiguous=True
            if self.ambiguous: return self.result('may_have_applied',identity)
            if self.prior_reply: return self.result('reply_observed',identity)
            return self.result('not_sent',identity)
        # A valid-shaped response is information only. Never infer a ledger mutation or release.
        if (not isinstance(reply,dict) or reply.get('decision') not in ('filled','denied','held')
            or ('ledgerEffect' in reply and type(reply['ledgerEffect']) is not bool)
            or (reply.get('decision') in ('filled','held') and not (isinstance(reply.get('orderId'),str) and reply['orderId'].strip()))):
            self.ambiguous=True
        if self.ambiguous: return self.result('may_have_applied',identity)
        self.prior_reply=True
        return self.result('reply_observed',identity)
