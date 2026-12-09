"""Candidate discovery from typed fictional envelopes; never adjudicates a mandate."""
from collections import Counter,defaultdict
from hashlib import sha256
from math import log1p
import re

def terms(t):return re.findall(r"[a-z0-9]+",t.casefold())
def bm(rows,words,k):
    docs=[Counter(terms(r["text"])) for r in rows];n=len(docs)
    if not n:return []
    lens=[sum(x.values()) for x in docs];avg=sum(lens)/n or 1
    ts=set(terms(words));df={w:sum(w in d for d in docs) for w in ts}
    weighted=[sum(log1p((n-df[w]+.5)/(df[w]+.5))*d[w]*2.2/(d[w]+1.2*(.25+.75*lens[i]/avg)) for w in sorted(ts) if w in d) for i,d in enumerate(docs)]
    return [rows[i] for i in sorted(range(n),key=lambda i:(-weighted[i],-rows[i]["known"],rows[i]["id"]))[:k]]
def proof(d):
    raw=d["text"].encode();s,e=d["start"],d["end"]
    if not 0<=s<e<=len(raw) or sha256(raw).hexdigest()!=d["body_sha256"] or sha256(raw[s:e]).hexdigest()!=d["span_sha256"]:raise ValueError("invalid source pointer")
    return {k:d[k] for k in ("scope","id","source_class","known","valid_from","valid_to","prior_id","start","end","span_sha256","body_sha256")}|{"quote":raw[s:e].decode("utf8")}
def route(rows,registry,q,method,k=2):
    result={"method":method,"scope":q["scope"],"valid_at":q["valid_at"],"known_cut":q["known_cut"],"status":"candidates_only",
            "basis":"development_fixture_receiver_envelopes","authorizes_action":False,"corpus_completeness":"NOT_ESTABLISHED","candidates":[]}
    scoped=[r for r in rows if r["scope"]==q["scope"] and r["known"]<=q["known_cut"]]
    if method!="lexical":scoped=[r for r in scoped if r["source_class"] in registry.get(q["scope"],[])]
    applicable=lambda r:r["valid_from"]<=q["valid_at"]<r["valid_to"]
    if method in ("lexical","typed_sparse"):
        candidates=bm([r for r in scoped if applicable(r)],q["user_words"],k)
    elif method=="dependency_route":
        anchors=q["dependency_seed_occurrences"]
        if not anchors:return result|{"status":"needs_dependency_binding"}
        by={r["id"]:r for r in scoped}
        if len(scoped)>128 or len(anchors)>8:return result|{"status":"discovery_budget_exceeded"}
        if len(by)!=len(scoped):return result|{"status":"ambiguous_occurrence_identity"}
        if any(x not in by for x in anchors):return result|{"status":"seed_unavailable"}
        children=defaultdict(list)
        for r in scoped:
            if r["prior_id"] is not None:children[r["prior_id"]].append(r)
        # Examine known historical parents too: a no-longer-effective anchor can lead
        # to a currently applicable child; a future-effective child doesn't hide its parent.
        todo=list(anchors);visited=set();valid={}
        while todo:
            i=todo.pop()
            if i in visited:continue
            visited.add(i)
            if applicable(by[i]):valid[i]=by[i]
            for r in children[i]:
                if r["known"]<=by[i]["known"]:return result|{"status":"ambiguous_or_unordered_link"}
                todo.append(r["id"])
        # Remove older applicable nodes only when an observed applicable descendant
        # is reachable. These are candidate frontiers, not certified versions.
        older=set()
        for v in valid:
            parent=by[v]["prior_id"]
            while parent in visited:
                if parent in valid:older.add(parent)
                parent=by[parent]["prior_id"]
        candidates=[valid[i] for i in sorted(set(valid)-older)]
        if len(candidates)>k:return result|{"status":"competing_candidates_exceed_budget","observed_count":len(candidates)}
        result["status"]="candidate_found" if len(candidates)==1 else "competing_candidates" if candidates else "no_applicable_candidate"
    else:raise ValueError("unsupported discovery method")
    try:result["candidates"]=[proof(d) for d in candidates]
    except (ValueError,UnicodeError):return result|{"status":"source_proof_unavailable","candidates":[]}
    return result
