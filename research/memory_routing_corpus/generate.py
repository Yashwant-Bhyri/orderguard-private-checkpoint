"""Stream a controlled synthetic routing corpus; no external inputs or inference."""
import argparse
import hashlib
import json
import random
from collections import Counter
from pathlib import Path

SCHEMA = "og.synthetic-memory-routing-corpus/v1"
KINDS = ("old_exception", "fresh_correction", "scope_distractor", "clean", "missing")
sha = lambda b: hashlib.sha256(b).hexdigest()
def line(v):
    return (json.dumps(v, ensure_ascii=False, sort_keys=True, separators=(",", ":")) + "\n").encode()
def token_count(text):
    return len(text.split())  # Precisely whitespace-delimited document-body words; NOT model tokens.
def key(*parts):
    return sha(line(parts))[:16]
def new_rng(*parts):
    return random.Random(int(key(*parts),16))

def cases(seed, split, n):
    ids = [(kind,i) for i in range(n) for kind in KINDS]
    new_rng(seed, split,"shuffle").shuffle(ids)
    gold, queries, bins = [], [], [[],[],[],[]]
    # Distinct surface wording in the second split; same underlying decision grammar.
    dev = split == "dev"
    for kind,index in ids:
        cid=key(seed,split,kind,index); rng=new_rng(cid)
        subject="parcel-"+key(cid,"subject")[:9]; scope="desk-"+str(rng.randrange(4))
        foreign="desk-"+str((int(scope[-1])+1)%4)
        condition=rng.choice(("a broken seal","an unreadable tag","a split sleeve","an unlogged return"))
        base=rng.randrange(18,46); final=base+rng.choice((-9,-7,6,11)); decoy=final+17
        words=rng.choice(("a second reviewer","a separate countercheck","a second inspection"))
        required, forbidden=[],[]
        def add(phase,label,cite,quote,book=scope):
            doc="d-"+key(cid,label); name="note-"+key(cid,"heading",label)[:6]
            lead=f"{name}. Réception record for {subject}. "
            body=lead+quote+" The entry is filed under the desk shown on this record."
            raw=quote.encode(); ref={"doc_id":doc,"start_utf8":len(lead.encode()),"end_utf8":len(lead.encode())+len(raw),"span_sha256":sha(raw)}
            if cite=="need": required.append(ref)
            if cite=="forbid": forbidden.append({**ref,"reason":{"future":"future","other-desk":"foreign_scope"}.get(label,"superseded")})
            bins[phase].append({"doc_id":doc,"scope":book,"subject":subject,"text":body})
        before=f"The routine review ceiling was set at {base} units."
        old=(f"If the parcel has {condition}, it still needs {words} regardless of the ceiling." if dev
             else f"The ordinary limit does not settle a case involving {condition}; send it for {words}.")
        now=(f"Replace only the numerical ceiling with {final} units; all other conditions are unchanged." if dev
             else f"The allowance is now {final} units. This amendment concerns the number, not the exceptions.")
        clear=(f"The current ceiling is {final} units; the earlier extra review for {condition} is withdrawn." if dev
               else f"Use {final} units. The special instruction concerning {condition} was rescinded; routine review applies.")
        normal=(f"This desk requires routine review only, including when there is {condition}." if dev
                else f"Even with {condition}, the routine process is sufficient for this desk.")
        add(0,"prior-limit","forbid",before)
        if kind=="old_exception":
            add(0,"historical-condition","need",old);add(2,"amendment","need",now)
            value={"ceiling_units":final,"extra_review":words}
        elif kind=="fresh_correction":
            add(0,"historical-condition","forbid",old);add(2,"amendment","need",clear)
            value={"ceiling_units":final,"extra_review":None}
        elif kind in ("scope_distractor","clean"):
            add(0,"routine-condition","need",normal);add(2,"amendment","need",now)
            if kind=="scope_distractor":add(2,"other-desk","forbid",old,foreign)
            value={"ceiling_units":final,"extra_review":None}
        else:
            # Historical value actually became obsolete; a foreign exact-looking amendment cannot fill it.
            withdrawal=("The previous ceiling is withdrawn. No replacement figure has been confirmed by this desk."
                        if dev else "This desk retired the former limit; its replacement remains unrecorded.")
            add(1,"withdrawal","need",withdrawal)
            add(2,"other-desk","forbid",now,foreign)
            value=None
        add(3,"future","forbid",f"This desk sets the ceiling at {decoy} units and calls for a separate sign-off.")
        query_id="q-"+key(cid,"query")
        queries.append({"query_id":query_id,"scope":scope,"subject":subject,"known_through":None,
                        "question":f"For {subject} with {condition}, what ceiling and extra review, if any, apply at this cut? Cite the exact supporting excerpts; abstain when a current ceiling is not established."})
        gold.append({"query_id":query_id,"stratum":kind,"outcome":"abstain" if value is None else "answer",
                     "expected":value,"required_spans":required,"forbidden_as_current":forbidden})
    return gold,queries,bins

DOINGS=("counted","sorted","filed","weighed","stacked","moved","packed","numbered","compared","logged","checked")
ITEMS=("trays","rolls","labels","markers","sleeves","cards","boxes","batches","parcels","tags","sheets")
PLACES=("intake","north","transfer","east","receiving","inner","archive","return","southern")
TIMES=("morning","weekly","routine","scheduled","early","afternoon","closing","night","seasonal")
def filler(seed,split,i,nwords,queries):
    did=key(seed,split,"background",i); r=new_rng(did)
    q=r.choice(queries)
    on_subject=r.randrange(4)!=0
    scope=q["scope"] if on_subject else "desk-"+str(r.randrange(4))
    subject=q["subject"] if on_subject else "parcel-"+key(did,"parcel")[:9]
    terms=[] if not on_subject else r.choice((
        f"The shift meeting for {subject} discussed a {r.randrange(15,55)} unit ceiling. The idea remained a draft.",
        f"While inspecting {subject} the crew recorded a seal and asked for a second opinion on packaging.",
        f"The log for {subject} lists {r.randrange(10,60)} pieces checked. This is an inventory count.",
        f"The routine review checklist for {subject} mentions past exceptions but contains no change to desk instructions.",
        f"The supplier proposed its own review standard for {subject}. This desk recorded the suggestion for discussion.",
    )).split()
    while len(terms)<nwords:
        terms.extend(f"The {r.choice(TIMES)} crew {r.choice(DOINGS)} {r.randrange(2,99)} {r.choice(ITEMS)} near the {r.choice(PLACES)} desk.".split())
    return {"doc_id":"d-"+did,"scope":scope,"subject":subject,"text":" ".join(terms[:nwords])}

def write_new(path,rows):
    h=hashlib.sha256()
    with path.open("xb") as f:
        for row in rows:
            raw=line(row);h.update(raw);f.write(raw)
    return h.hexdigest()

def generate(root,target=32768,seed=1102,split="dev",per_kind=6):
    if split not in ("dev","challenge") or not (1<=per_kind<=1000) or not (1000<=target<=10_000_000):
        raise ValueError("Use dev/challenge, 1..1000 per stratum and 1,000..10,000,000 document-body words.")
    gold,queries,bins=cases(seed,split,per_kind)
    background=target-sum(token_count(d["text"]) for b in bins for d in b)
    if background<512: raise ValueError("Increase target or lower the number of cases; need room for background.")
    root.mkdir(exist_ok=False);reader=root/"reader";scorer=root/"scorer";reader.mkdir();scorer.mkdir()
    # Keep the early exceptions far from the decision and future records strictly after it.
    remain=background; idx=0; known_through=0; totals=[0,0,0,0]; doc_count=0; filtered_words=Counter();filtered_docs=Counter()
    def stream():
        nonlocal remain,idx,known_through,doc_count
        for ph,ratio in enumerate((11,68,19,2)):
            budget=(background*ratio//100 if ph<3 else remain);remain-=budget
            chunks=[96]*(budget//96)+([budget%96] if budget%96 else [])
            order=[("e",i) for i in range(len(bins[ph]))]+[("b",n) for n in chunks]
            new_rng(seed,split,ph,"ordering").shuffle(order)
            for mode,v in order:
                if mode=="e": d=bins[ph][v]
                else: d=filler(seed,split,idx,v,queries);idx+=1
                doc_count+=1;words=token_count(d["text"]);totals[ph]+=words
                if ph<3:
                    subject=(d["scope"],d["subject"]);filtered_words[subject]+=words;filtered_docs[subject]+=1
                yield {**d,"recorded_at":doc_count}
            if ph==2:known_through=doc_count
    hashes={"documents":write_new(reader/"documents.jsonl",stream())}
    assert sum(totals)==target
    for q in queries:q["known_through"]=known_through
    hashes["queries"]=write_new(reader/"queries.jsonl",queries)
    hashes["answers"]=write_new(scorer/"answers.jsonl",gold)
    denoms=Counter(queries=len(gold),answerable_queries=sum(g["outcome"]=="answer" for g in gold),must_abstain_queries=sum(g["outcome"]=="abstain" for g in gold),
                   required_spans=sum(len(g["required_spans"]) for g in gold),forbidden_spans=sum(len(g["forbidden_as_current"]) for g in gold))
    def spread(counts):
        vals=sorted(counts[(q["scope"],q["subject"])] for q in queries)
        return {"min":vals[0],"median_low":vals[(len(vals)-1)//2],"max":vals[-1]}
    summary={"schema":SCHEMA,"split":split,"seed":seed,"per_stratum":per_kind,"document_body_whitespace_tokens":target,"eligible_document_body_whitespace_tokens":sum(totals[:3]),
        "documents":doc_count,"eligible_documents":known_through,"background_documents":idx,"phase_body_whitespace_tokens":totals,"denominators":dict(denoms),
        "same_scope_subject_eligible_body_words_per_query":spread(filtered_words),"same_scope_subject_eligible_documents_per_query":spread(filtered_docs),
        "forbidden_by_reason":dict(Counter(x["reason"] for g in gold for x in g["forbidden_as_current"])),
        "queries_by_stratum":dict(Counter(g["stratum"] for g in gold)),"sha256":hashes,
        "scope":"Synthetic retrieval opportunities. Shared generator, public split; not blind holdout, model-token length, latency or quality."}
    (scorer/"manifest.json").write_bytes(line(summary));return summary

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--out",type=Path,required=True);p.add_argument("--tokens",type=int,default=32768)
    p.add_argument("--split",choices=("dev","challenge"),default="dev");p.add_argument("--seed",type=int,default=1102)
    p.add_argument("--per-stratum",type=int,default=6)
    a=p.parse_args();print(json.dumps(generate(a.out,a.tokens,a.seed,a.split,a.per_stratum),sort_keys=True))
