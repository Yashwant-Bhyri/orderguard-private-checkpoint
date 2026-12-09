from pathlib import Path
import argparse,collections,hashlib,json
from compare import get,structured_answer
HERE=Path(__file__).resolve().parent
h=lambda b:hashlib.sha256(b).hexdigest()
freeze_hash="14618804ff254dd6bd161afcd1c55373e6a3d16ca5e805ee52bb4952f322b645"
def load(p):return json.loads(p.read_bytes())
def main():
    par=argparse.ArgumentParser();par.add_argument("--out",type=Path,required=True);a=par.parse_args()
    f=HERE/"frozen";m=load(f/"manifest.json")
    if h((f/"manifest.json").read_bytes())!=freeze_hash or any(h((f/k).read_bytes())!=v for k,v in m["files"].items()):raise ValueError("frozen benchmark changed")
    raw=load(f/"docs.json");by={d["id"]:d for d in raw};qs=load(f/"queries.json")
    # First materialize all selector outputs without loading any outcome labels.
    methods=("flat","multi","flat_registered","multi_registered","latest_registered","exact_temporal_key","red_final_key")
    choices={}
    for q in qs:
        scope=[d for d in raw if d["episode"]==q["episode"] and d["scope"]==q["scope"]]
        for me in methods:
            ids,diag=get(scope,q,me,8)
            for k in m["budgets"]:
                choices[q["id"],me,k]=(ids[:k],diag)
    gold=load(f/"oracle.json")
    cases=[];tables={}
    for me in methods:
        for k in m["budgets"]:
            metrics={"questions":0,"entire_chain_present":0,"total_gold":0,"total_gold_retrieved":0,"mean_query_recall":0,"out_of_scope_or_cut_hits":0,"old_revision_hits":0,"label_matches_structured_only":0 if "key" in me else None}
            types=collections.defaultdict(lambda:{"asked":0,"complete":0})
            for q in qs:
                ids,diag=choices[q["id"],me,k];g=gold[q["id"]];chain=g["proof_chain"];targets=[x["source_id"] for x in chain];matched=len(set(ids)&set(targets))
                exists=matched==len(targets); bad=[];stale=[]
                for rid in ids:
                    d=by[rid]
                    if not(d["scope"]==q["scope"] and d["commit"]<=q["known_cut"] and d["effective_day"]<=q["valid_at"]):bad.append(rid)
                    if any(by[gi]["occurrence"]==d["occurrence"] and by[gi]["revision"]>d["revision"] for gi in targets):stale.append(rid)
                tag=m['episodes'][q["episode"]];types[tag]["asked"]+=1;types[tag]["complete"]+=exists
                metrics["questions"]+=1;metrics["entire_chain_present"]+=exists;metrics["total_gold"]+=len(targets);metrics["total_gold_retrieved"]+=matched
                metrics["mean_query_recall"]+=matched/len(targets);metrics["out_of_scope_or_cut_hits"]+=len(bad);metrics["old_revision_hits"]+=len(stale)
                label=structured_answer(ids,by) if "key" in me else None
                if label is not None:metrics["label_matches_structured_only"]+=label==g["label"]
                cases.append({"qid":q["id"],"method":me,"k":k,"ids":ids,"eligible":diag["eligible_source_count"],"leaves":diag["candidate_leaf_count"],"matched":matched,"expected_n":len(targets),"chain_complete":exists,"invalid_cut_hits":bad,"older_revision_hits":stale,"structured_label":label,"expected_label":g["label"]})
            metrics["mean_query_recall"]=round(metrics["mean_query_recall"]/len(qs),4);metrics["by_episode_type"]=dict(types);tables[f"{me}@{k}"]=metrics
    a.out.mkdir(exist_ok=False)
    for fn,obj in (("ranked-results.json",cases),("metrics.json",{"fixture_hash":freeze_hash,"source_count":len(raw),"query_count":len(qs),"method_hash":h((HERE/"compare.py").read_bytes()),"scorer_hash":h(Path(__file__).read_bytes()),"metrics":tables})):
        (a.out/fn).write_text(json.dumps(obj,sort_keys=True,separators=(",",":"))+"\n")
    print("k=8 full chain / recall / invalid hits / labels")
    for me in methods: 
        v=tables[me+"@8"];print(me,v["entire_chain_present"],v["mean_query_recall"],v["out_of_scope_or_cut_hits"],v["label_matches_structured_only"])
if __name__=="__main__":main()
