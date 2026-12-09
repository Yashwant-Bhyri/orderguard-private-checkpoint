"""Pure specification model. No key, signatures, issuer, DB, append, economics or production adapter."""
from dataclasses import asdict, dataclass
import hashlib
import json

def tag_hash(label, x):
    b=json.dumps(x,sort_keys=True,separators=(",",":"),allow_nan=False).encode()
    return hashlib.sha256(label.encode()+b"\0"+b).hexdigest()

@dataclass(frozen=True)
class Target:
    # scope_hash binds entire pinned tenant/book/source-key/ledger-id/parent/mandate map.
    scope_hash:str
    order_hash:str  # digest of complete original order ID/client/material/instrument/side map
    occurrence_id:str
    original_receipt:str

@dataclass(frozen=True)
class Node:
    """Already independently validated history, not a public input format."""
    digest:str
    revision:int
    predecessor:str|None
    known_day:int
    units:int

@dataclass(frozen=True)
class Proposal:
    """Abstract inputs, NOT signed source evidence. Only absolute whole-unit corrections at a frozen price in this tiny spec."""
    role_generation:str
    target:Target
    native_head:str
    predecessor:str|None
    revision:int
    absolute_units:int
    unit:str
    unchanged_price_usd_cents:int  # explicit per-unit USD cents; no price/bust support in this slice
    absolute_notional_usd_cents:int
    effective_day:int
    def digest(self):
        return tag_hash("og.spec-only.non-authoritative-replacement/1",asdict(self))

@dataclass(frozen=True)
class Seen:
    # In a deployed verifier an independent observer authenticates these exact bytes and their admission cut;
    # here "Seen" is a test precondition, not evidence of an actual signer.
    proposal:Proposal
    known_day:int

@dataclass(frozen=True)
class Cut:
    day:int
    native_head:str
    target:Target
    replacement_role_generation:str|None
    complete_relevant_history_and_siblings:bool
    prior:tuple[Node,...]
    independently_checked:tuple[Seen,...]
    unit_price_cents:int
    unit:str

def compatible(p, c):
    """Outcome is about eligibility for a source NOTE only; never applies or certifies a correction."""
    if c.replacement_role_generation is None: return 'unsupported_correction_authority'
    if not c.complete_relevant_history_and_siblings: return 'unknown_cut_coverage'
    if p.role_generation!=c.replacement_role_generation: return 'wrong_role_generation'
    if p.target!=c.target: return 'wrong_source_scope_or_target'
    if p.native_head!=c.native_head: return 'wrong_native_head'
    def same_domain(v):
        return (v.target,v.role_generation,v.native_head)==(c.target,c.replacement_role_generation,c.native_head)
    # Cut is an independent, complete, domain-specific observation of exact validated candidate bytes; a candidate
    # cannot supply its own known-by date or unverified sibling to block a legitimate proposal.
    seen=[x.proposal for x in c.independently_checked if x.known_day<=c.day and same_domain(x.proposal)]
    this=p.digest()
    if this not in {s.digest() for s in seen}: return 'not_known_or_unverified_at_cut'
    history=c.prior
    if not history: return 'original_unavailable'
    if history[0].digest!=c.target.original_receipt or history[0].revision!=1 or history[0].predecessor is not None:
        return 'incomplete_prior_history'
    if any(n.known_day>c.day for n in history) or any(
         b.revision!=a.revision+1 or b.predecessor!=a.digest or b.known_day<a.known_day for a,b in zip(history,history[1:])):
        return 'incomplete_prior_history'
    if not p.predecessor: return 'missing_predecessor'
    def syntax(v):
        return (type(v.revision) is int and v.revision>=2 and type(v.absolute_units) is int and v.absolute_units>0 and
                type(v.effective_day) is int and v.effective_day>=0 and v.unit==c.unit and
                type(v.unchanged_price_usd_cents) is int and v.unchanged_price_usd_cents==c.unit_price_cents and
                type(v.absolute_notional_usd_cents) is int and v.absolute_units*c.unit_price_cents==v.absolute_notional_usd_cents)
    if not syntax(p): return 'unsupported_replacement_material'
    occupied=next((n for n in history if n.revision==p.revision),None)
    if occupied and occupied.digest==this: return 'duplicate_no_new_admission'
    if occupied and occupied.predecessor==p.predecessor: return 'competing_revision_unresolved'
    active=history[-1]
    if p.revision!=active.revision+1: return 'nonadjacent_revision'
    if p.predecessor!=active.digest: return 'wrong_predecessor'
    siblings={x.digest() for x in seen if syntax(x) and x.revision==p.revision and x.predecessor==p.predecessor}
    if len(siblings)!=1: return 'competing_revision_unresolved'
    if p.effective_day>c.day: return 'known_future_effective_only'
    return 'compatible_reference_only'

