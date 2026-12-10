"""Audit generated evidence references and report opportunities. Not a retrieval model."""
import argparse
import hashlib
import json
from collections import Counter
from pathlib import Path

def check(ok, message):
    if not ok:raise ValueError(message)
def records(path):
    with path.open("rb") as f:
        for raw in f:yield json.loads(raw)
def filehash(p):
    h=hashlib.sha256()
    with p.open("rb") as f:
        for b in iter(lambda:f.read(131072),b""):h.update(b)
    return h.hexdigest()
def audit(root,tail_words=4096):
    m=json.loads((root/"scorer/manifest.json").read_bytes())
    qpath=root/"reader/queries.jsonl";goldpath=root/"scorer/answers.jsonl";dpath=root/"reader/documents.jsonl"
    check({label:filehash(p) for label,p in [("queries",qpath),("answers",goldpath),("documents",dpath)]}==m["sha256"],"file digest differs")
    qs={q["query_id"]:q for q in records(qpath)};gs={g["query_id"]:g for g in records(goldpath)}
    check(set(qs)==set(gs) and len(qs)==m["denominators"]["queries"],"query/gold population")
    cuts={q["known_through"] for q in qs.values()};check(cuts=={m["eligible_documents"]},"mixed or wrong cut")
    cut=cuts.pop()
    wanted={r["doc_id"] for g in gs.values() for r in g["required_spans"]+g["forbidden_as_current"]}
    docs={};seen=set();words=eligible=last=0;scoped=Counter();scoped_count=Counter()
    for d in records(dpath):
        check(set(d)=={"doc_id","recorded_at","scope","subject","text"},"unexpected reader field")
        check(d["doc_id"] not in seen and d["recorded_at"]==last+1,"duplicate or unordered docs")
        seen.add(d["doc_id"]);last+=1;count=len(d["text"].split());words+=count
        bucket=(d["scope"],d["subject"])
        if last<=cut:
            eligible+=count;scoped[bucket]+=count;scoped_count[bucket]+=1
        if d["doc_id"] in wanted:docs[d["doc_id"]]=(d,words,scoped[bucket])
    check(words==m["document_body_whitespace_tokens"] and eligible==m["eligible_document_body_whitespace_tokens"] and last==m["documents"],"length")
    check(set(docs)==wanted,"missing cited record")
    global_age=[];local_age=[];reasons=Counter();required_count=0
    for k,g in gs.items():
        q=qs[k];b=(q["scope"],q["subject"]); oldest_global=oldest_local=0;texts=[]
        check(set(q)=={"query_id","scope","subject","known_through","question"},"unexpected query field")
        for field in ("required_spans","forbidden_as_current"):
            for r in g[field]:
                d,end,scope_end=docs[r["doc_id"]]
                raw=d["text"].encode();a,z=r["start_utf8"],r["end_utf8"]
                check(0<=a<z<=len(raw) and hashlib.sha256(raw[a:z]).hexdigest()==r["span_sha256"],"invalid byte span")
                excerpt=raw[a:z].decode()
                check(d["subject"]==q["subject"],"wrong referenced subject")
                if field=="required_spans":
                    check(d["recorded_at"]<=cut and d["scope"]==q["scope"],"required span is inadmissible")
                    oldest_global=max(oldest_global,eligible-end);oldest_local=max(oldest_local,scoped[b]-scope_end);texts.append(excerpt);required_count+=1
                else:
                    reason=r["reason"];reasons[reason]+=1
                    check(reason in {"foreign_scope","future","superseded"} and
                          (d["recorded_at"]>cut)==(reason=="future") and
                          (d["scope"]!=q["scope"])==(reason=="foreign_scope"),"false negative type")
        check(len({r["doc_id"] for r in g["required_spans"]+g["forbidden_as_current"]})==len(g["required_spans"])+len(g["forbidden_as_current"]),"duplicated evidence roles")
        if g["outcome"]=="answer":
            val=g["expected"];check(any(f"{val['ceiling_units']} units" in s for s in texts),"unsupported ceiling")
            if val["extra_review"] is not None:check(any(val["extra_review"] in s for s in texts),"unsupported exception")
        else:check(g["outcome"]=="abstain" and g["expected"] is None and g["stratum"]=="missing","malformed abstention")
        if g["stratum"]=="old_exception":global_age.append(oldest_global);local_age.append(oldest_local)
    check(dict(reasons)==m["forbidden_by_reason"] and required_count==m["denominators"]["required_spans"],"reference denominators")
    check(sum(reasons.values())==m["denominators"]["forbidden_spans"],"forbidden denominator")
    def ranges(ns):return {"min":min(ns),"median_low":sorted(ns)[(len(ns)-1)//2],"max":max(ns)}
    for stats,denom in [(scoped,"same_scope_subject_eligible_body_words_per_query"),(scoped_count,"same_scope_subject_eligible_documents_per_query")]:
        check(ranges([stats[(q["scope"],q["subject"])] for q in qs.values()])==m[denom],"post-filter distribution")
    return {"audited_documents":last,"audited_queries":len(gs),"validated_required_spans":required_count,"validated_forbidden_spans":sum(reasons.values()),
        "old_exception_cases":len(global_age),"tail_budget_body_words":tail_words,"old_exception_target_document_ends_outside_global_tail":sum(n>=tail_words for n in global_age),
        "old_exception_target_document_ends_outside_same_scope_subject_tail":sum(n>=tail_words for n in local_age),
        "global_eligible_words_after_oldest_required_document":ranges(global_age),"same_scope_subject_eligible_words_after_oldest_required_document":ranges(local_age)}
if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("root",type=Path);p.add_argument("--tail-words",type=int,default=4096)
    a=p.parse_args();print(json.dumps(audit(a.root,a.tail_words),sort_keys=True))
