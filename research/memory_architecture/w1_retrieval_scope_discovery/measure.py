import argparse,hashlib,json,pathlib,sys,copy
from collections import Counter,defaultdict
from discover import route
HERE=pathlib.Path(__file__).resolve().parent
def load(p):return json.loads(p.read_bytes())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 p=argparse.ArgumentParser();p.add_argument("--out",type=pathlib.Path,required=True);args=p.parse_args()
 f=HERE/"frozen";m=load(f/"manifest.json")
 assert sha(f/"manifest.json")=="5039711ea3518723b94f4496898f0edbd92b691009edd0f184d7a0621b7ef67d" and all(sha(f/n)==h for n,h in m["hashes"].items())
 rows=load(f/'docs.json');qs=load(f/'queries.json');reg=load(f/'authority_registry.json')
 methods=("lexical","typed_sparse","dependency_route")
 results=[(q,route(rows,reg,q,me,m["k"])) for q in qs for me in methods] # generate before gold read
 gold=load(f/'oracle.json');stats=defaultdict(Counter);lines=[]
 for q,r in results:
    cand=r["candidates"];target=gold[q["qid"]];ids={x["id"] for x in cand}
    t=stats[r["method"]]
    if target["required_candidate_ids"]:
        t["bound_questions"]+=1;t["all_required_in_budget"]+=set(target["required_candidate_ids"])<=ids
        t["all_and_only_required_in_budget"]+=set(target["required_candidate_ids"])==ids
        if q["qid"].endswith("/after"):t["after_amendment_full"]+=set(target["required_candidate_ids"])<=ids
    else:t["unbound_questions"]+=1;t["unbound_reported_as_unbound"]+=(r["status"]=="needs_dependency_binding" and not cand)
    t["returned_rows"]+=len(cand)
    t["wrong_source_class"]+=sum(x["source_class"] not in reg[q["scope"]] for x in cand)
    t["scope_or_cut_leak"]+=sum(x["scope"]!=q["scope"] or x["known"]>q["known_cut"] or not x["valid_from"]<=q["valid_at"]<x["valid_to"] for x in cand)
    assert not r["authorizes_action"]
    if r["method"]=="dependency_route":assert r["status"]==target["status"] and ids==set(target["required_candidate_ids"])
    lines.append({"qid":q["qid"],**r})
 # Counterfactual challenges: Same source bytes in another namespace cannot repair an absent
 # scoped parent; a changed source never yields its prior quoted evidence.
 q=next(x for x in qs if x["qid"]=="q0/after")
 broken=[d for d in rows if not(d["scope"]==q["scope"] and d["id"]=="bulletin-0")]
 no_seed=route(broken,reg,q,"dependency_route")
 tamper=copy.deepcopy(rows)
 item=next(x for x in tamper if x["scope"]==q["scope"] and x["id"]=="folio-7");item["text"]+=" altered"
 bad_hash=route(tamper,reg,q,"dependency_route")
 hard=route(rows,reg,next(x for x in qs if x["qid"]=="q2/after"),"dependency_route",1)
 assert (no_seed["status"],bad_hash["status"],hard["status"])==("seed_unavailable","source_proof_unavailable","competing_candidates_exceed_budget")
 # Missing *unannounced* leaf: an unseen amendment cannot be discovered from its absence.
 # This positive-looking stale response is the explicit completeness limitation, not a pass.
 dropped=[d for d in rows if not(d["scope"]==q["scope"] and d["id"]=="folio-7")]
 silent=route(dropped,reg,q,"dependency_route")
 assert [d["id"] for d in silent["candidates"]]==["bulletin-0"] and silent["corpus_completeness"]=="NOT_ESTABLISHED"
 args.out.mkdir(exist_ok=False)
 for name,obj in (("exact-candidates.json",lines),("report.json",{"stats":dict(stats),"red_controls":{"missing_local_seed":no_seed["status"],"changed_source":bad_hash["status"],"fork_over_budget":hard["status"],"silently_dropped_amendment":silent}})):
    (args.out/name).write_text(json.dumps(obj,ensure_ascii=False,sort_keys=True,indent=2)+"\n")
 print(json.dumps(stats,indent=2))
if __name__=="__main__":main()
