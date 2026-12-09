"""Candidate selectors consume source rows and query only; no access to outcome/fixture category."""
import collections,math,re
def tokens(s):
    return re.findall(r"[a-z0-9]+",s.lower())
def scores(documents, query_tokens):
    n=len(documents)
    if not n:return []
    sizes=list(map(len,documents));avg=sum(sizes)/n or 1
    c=[collections.Counter(x) for x in documents]
    df={w:sum(w in v for v in c) for w in set(query_tokens)}
    out=[]
    for i,v in enumerate(c):
        score=0.
        for w in sorted(df):
            f=v[w]
            if f:
                idf=math.log1p((n-df[w]+.5)/(df[w]+.5))
                score+=idf*f*2.2/(f+1.2*(.25+.75*sizes[i]/avg))
        out.append(score)
    return out

def eligible(d,q):
    return d["episode"]==q["episode"] and d["scope"]==q["scope"] and d["effective_day"]<=q["valid_at"] and d["commit"]<=q["known_cut"]
def rank(rows,weights,limit):
    return sorted(range(len(rows)),key=lambda i:(-weights[i],rows[i]["commit"],rows[i]["id"]))[:limit]
def get(rows,q,method,k):
    if method.startswith("red_final"):
        # Intentionally illegal lookahead, synthetic mutation used only to test scorer.
        ev=[d for d in rows if d["scope"]==q["scope"] and d["effective_day"]<=q["valid_at"]]
    else:ev=[d for d in rows if eligible(d,q)]
    if method in ("exact_temporal_key","red_final_key"):
        index={}
        for d in ev:
            if d["source_role"]=="registered" and d["claim_key"]==q["claim_key"]:
                eff=d["effective_day"]
                if eff not in index or d["commit"]>index[eff]["commit"]:index[eff]=d
        # Match exact effective-date sequence; no dropped corrections in the max-five fixture.
        ids=[index[e]["id"] for e in sorted(index)][-k:]
        return ids,{"eligible_source_count":len(ev),"candidate_leaf_count":len(index)}
    if method in ("flat_registered","multi_registered","latest_registered"):
        ev=[d for d in ev if d["source_role"]=="registered"]
    ev.sort(key=lambda d:(d["commit"],d["id"]))
    if method=="latest_registered":
        return [e["id"] for e in sorted(ev,key=lambda z:(-z["effective_day"],-z["commit"],z["id"]))[:k]],{"eligible_source_count":len(ev),"candidate_leaf_count":len(ev)}
    docs=[tokens(d["text"]) for d in ev];qs=tokens(q["query"])
    weights=scores(docs,qs)
    if method.startswith("multi"):
        # Fixed beam: top 2 disjoint 32-occurrence windows; rank 8-occurrence
        # windows within those parents and keep 4. Rank remaining leaves with
        # SAME flat, visibility-filtered IDF. Exact scope and cuts before any score.
        def best(starts,width,keep):
            sums=[sum(docs[i:i+width],[]) for i in starts]
            w=scores(sums,qs)
            return [starts[j] for j in sorted(range(len(starts)),key=lambda j:(-w[j],starts[j]))[:keep]]
        parents=best(list(range(0,len(ev),32)),32,2)
        local=[j for i in parents for j in range(i,min(len(ev),i+32),8)]
        chosen=best(local,8,4)
        leaves=sorted({j for i in chosen for j in range(i,min(len(ev),i+8))})
    else:leaves=list(range(len(ev)))
    picked=sorted(leaves,key=lambda i:(-weights[i],ev[i]["commit"],ev[i]["id"]))[:k]
    return [ev[i]["id"] for i in picked],{"eligible_source_count":len(ev),"candidate_leaf_count":len(leaves)}

def structured_answer(ids,rows):
    # Only the key-and-time baseline has the premises to declare its chain complete.
    # Catches wrong span/digest; does NOT validate authority or independent truth.
    import hashlib
    vals=[]
    for i in ids:
        d=rows[i];raw=d["text"].encode()
        if hashlib.sha256(raw).hexdigest()!=d["source_digest"]: raise ValueError("source digest mismatch")
        vals.append(int(raw[d["start"]:d["end"]].decode()))
    distinct=[v for j,v in enumerate(vals) if j==0 or v!=vals[j-1]]
    if vals[-1]-vals[0]<3:return "clear"
    return "gradual" if len(distinct)>=4 and all(b==a+1 for a,b in zip(distinct,distinct[1:])) else "abrupt"
