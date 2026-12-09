"""Bounded, read-only scoped revision-link candidate discovery (not coverage or authority)."""
from __future__ import annotations
import argparse,hashlib,json,pathlib,re
from collections import defaultdict
IN="orderguard.scoped-link-corpus/v1"
OUT="orderguard.scoped-link-candidates/v1"
MAX_NODES,MAX_INPUT,MAX_BODY,MAX_SPAN,MAX_PATH=128,768*1024,64*1024,4096,32
ID=re.compile(r"[A-Za-z0-9_./:@-]{1,128}\Z")
SHA=re.compile(r"[0-9a-f]{64}\Z")
def _id(v):return type(v) is str and ID.fullmatch(v) is not None
def _sha(v):return type(v) is str and SHA.fullmatch(v) is not None
def _tick(v):return type(v) is int and 0<=v<2**63
def _hash(b):return hashlib.sha256(b).hexdigest()
class Gap(Exception):pass
def need(test,code):
    if not test:raise Gap(code)
def _ref(r):
    need(isinstance(r,dict) and set(r)=={"scope","source_id","source_sha256"} and _id(r["scope"]) and _id(r["source_id"]) and _sha(r["source_sha256"]),"INVALID_REFERENCE")
    return (r["scope"],r["source_id"],r["source_sha256"])
def rdict(t):return dict(zip(("scope","source_id","source_sha256"),t))
def _cut(v,name):
    need(isinstance(v,dict) and set(v)=={"clock","tick"} and _id(v["clock"]) and v["clock"]==name and _tick(v["tick"]),"CLOCK_OR_CUTOFF_UNAVAILABLE")
    return v["tick"]
def _candidate(n,scope,route,known_clock,valid_clock):
    r=_ref(n["occurrence"]);span=n.get("source_span")
    need(isinstance(span,list) and len(span)==5 and span[:2]==[r[1],r[2]],"SOURCE_SPAN_BINDING_MISMATCH")
    lo,hi,span_sha=span[2:];body=n.get("body_utf8")
    need(type(body) is str and len(body)<=MAX_BODY,"SOURCE_BYTES_UNAVAILABLE")
    raw=body.encode();need(len(raw)<=MAX_BODY and _tick(lo) and _tick(hi) and 0<=lo<hi<=len(raw) and hi-lo<=MAX_SPAN and _sha(span_sha),"SOURCE_SPAN_UNAVAILABLE")
    need(_hash(raw)==r[2] and _hash(raw[lo:hi])==span_sha,"SOURCE_PROOF_MISMATCH")
    try:quote=raw[lo:hi].decode("utf8")
    except UnicodeError:raise Gap("INVALID_UTF8_SPAN")
    return {"scope":scope,"origin_role":n["origin_role"],"occurrence":rdict(r),"source_span":span,"quote":quote,
            "known_from":{"clock":known_clock,"tick":n["known_from"]},"valid_interval":{"clock":valid_clock,"half_open":n["valid_interval"]},
            "revises":n["revises"],"path_from_dependency":[rdict(x) for x in route]}
def candidate_links(corpus,*,scope,dependency_occurrence,valid_at,known_cut,max_candidates=4):
    """Corpus and eligibility map come from trusted ingress. Role in prose is ignored.
    Returns observed leaves only, never selects operative evidence or proves absence.
    A dependency must bind its exact scoped occurrence AND source hash at the cut.
    """
    out={"schema":OUT,"status":"UNAVAILABLE","scope":None,"candidate_refs":[],"corpus_completeness":"NOT_ESTABLISHED",
         "authorizes_action":False,"proves_operative_version":False,"role_binding":"caller_supplied_ingress_not_verified_by_adapter"}
    try:
        need(_id(scope) and type(max_candidates) is int and 1<=max_candidates<=8,"INVALID_QUERY")
        seed=_ref(dependency_occurrence);need(seed[0]==scope,"DEPENDENCY_SCOPE_MISMATCH")
        need(isinstance(corpus,dict) and corpus.get("schema")==IN,"UNSUPPORTED_CORPUS")
        clocks=corpus.get("clocks")
        need(isinstance(clocks,dict) and set(clocks)=={"known","valid"} and all(_id(v) for v in clocks.values()) and clocks["known"]!=clocks["valid"],"CLOCK_OR_CUTOFF_UNAVAILABLE")
        known=_cut(known_cut,clocks["known"]);valid=_cut(valid_at,clocks["valid"])
        out.update(scope=scope,known_cut=dict(known_cut),valid_at=dict(valid_at))
        policy=corpus.get("eligible_origin_roles");need(isinstance(policy,dict) and scope in policy,"SCOPE_BINDING_UNAVAILABLE")
        roles=policy[scope];need(isinstance(roles,list) and 0<len(roles)<=16 and all(_id(v) for v in roles),"SCOPE_BINDING_UNAVAILABLE")
        nodes=corpus.get("nodes");need(isinstance(nodes,list) and len(nodes)<=MAX_NODES,"CORPUS_BUDGET_EXCEEDED")
        by={};children=defaultdict(list)
        for n in nodes:
            need(isinstance(n,dict) and isinstance(n.get("occurrence"),dict),"INVALID_ENVELOPE")
            if n["occurrence"].get("scope")!=scope or n.get("origin_role") not in roles:continue
            need(_tick(n.get("known_from")),"CLOCK_OR_CUTOFF_UNAVAILABLE")
            if n["known_from"]>known:continue
            r=_ref(n["occurrence"]);need(r[1] not in by,"AMBIGUOUS_SCOPED_OCCURRENCE")
            need("revises" in n,"LINEAGE_METADATA_UNAVAILABLE");by[r[1]]=n
            if n["revises"] is not None:
                p=_ref(n["revises"])
                if p[0]==scope:children[p[1]].append(n)
        need(seed[1] in by and _ref(by[seed[1]]["occurrence"])==seed,"DEPENDENCY_NOT_VISIBLE")
        todo=[(seed,[seed])];visited=set();leaves=[];inapplicable=0
        while todo:
            ref,path=todo.pop();need(ref not in visited and len(path)<=MAX_PATH,"AMBIGUOUS_OR_OVERLONG_LINEAGE")
            visited.add(ref);n=by[ref[1]]
            # Verify every traversed body and quoted occurrence, not just leaf IDs.
            interval=n.get("valid_interval")
            need(isinstance(interval,list) and len(interval)==2 and _tick(interval[0]) and _tick(interval[1]) and interval[0]<interval[1],"VALID_INTERVAL_UNAVAILABLE")
            cand=_candidate(n,scope,path,clocks["known"],clocks["valid"])
            kids=children.get(ref[1],[])
            if not kids:
                if interval[0]<=valid<interval[1]:leaves.append(cand)
                else:inapplicable+=1
            else:
                for child in kids:
                    need(_ref(child["revises"])==ref,"LINEAGE_REFERENCE_MISMATCH")
                    need(child["known_from"]>n["known_from"],"AMBIGUOUS_OR_UNORDERED_LINEAGE")
                    cr=_ref(child["occurrence"]);todo.append((cr,path+[cr]))
        if inapplicable:
            # No prior-interval continuation/retraction rule is encoded. Don't silently
            # reinstate the old seed, choose an in-range sibling, or disclose future quotes.
            out.update(status="VALIDITY_TRANSITION_UNRESOLVED");return out
        if len(leaves)>max_candidates:
            out.update(status="COMPETING_REFS_EXCEED_BUDGET",observed_candidate_count=len(leaves));return out
        leaves.sort(key=lambda c:(c["occurrence"]["source_id"],c["occurrence"]["source_sha256"]))  # display order only
        out.update(status="COMPETING_REFS" if len(leaves)>1 else "OBSERVED_CANDIDATE",candidate_refs=leaves)
    except Gap as e:out["status"]=str(e)
    except (UnicodeError,TypeError,ValueError,KeyError):out["status"]="INVALID_ENVELOPE"
    return out
def _load(path):
    with path.open("rb") as f: b=f.read(MAX_INPUT+1)
    if len(b)>MAX_INPUT:raise ValueError("file exceeds byte budget")
    def unique(pairs):
        d=dict(pairs)
        if len(pairs)!=len(d):raise ValueError("duplicate JSON key")
        return d
    return json.loads(b,object_pairs_hook=unique)
def main():
    p=argparse.ArgumentParser();p.add_argument("corpus",type=pathlib.Path);p.add_argument("query",type=pathlib.Path);a=p.parse_args()
    # Typed discovery gaps are successful protocol calls; consumers must inspect status.
    print(json.dumps(candidate_links(_load(a.corpus),**_load(a.query)),ensure_ascii=False,sort_keys=True,indent=2))
if __name__=="__main__":main()
