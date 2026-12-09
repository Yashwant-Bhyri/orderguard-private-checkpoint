"""Context-only, case-enrolled L0 adapter over the public dev resolver. Never calls scoring or accepts gold."""
import argparse,datetime,importlib.util,json,re,sys
from pathlib import Path
from graph import *
from authority_lane import select, RETAIN, AMEND
HERE=Path(__file__).resolve().parent;WORLD=HERE.parents[1]/"system_one_lab/long_world_dev";CASE="c259c72e1e6c01"
FULLPINS={CASE:"3c3294945ab90185282c97f047ddb1a0e3a9db9425f2368a953446373464ddd3","96d9a16a997400":"b2ee62132398de9db628871d11fc06782abcc7d406bc12ecf0e768725f569998"}
def epoch(x):return int(datetime.datetime.strptime(x,"%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=datetime.timezone.utc).timestamp())
def load(case,tier):
    spec=importlib.util.spec_from_file_location("scoped_world_resolver",WORLD/"compile.py");w=importlib.util.module_from_spec(spec);spec.loader.exec_module(w)
    return w.build_packet(WORLD/"frozen_r2",case,tier,12)
def build(case):
    if case not in FULLPINS:raise ValueError("no_reviewed_extraction_contract_for_this_case")
    d,dstat=load(case,"full")
    need(dstat["packet_sha256"]==FULLPINS[case],"enrolled_world_cut_hash_changed")
    initial,timeline,operative_value=select(d)  # enrollment/policy-dependency pass over full authorized source roles BEFORE lexical shortlist
    short,ss=load(case,"lexical")
    scope="DEV/"+d["book"]+"/"+case;valid,known=epoch(d["decision_at"]),epoch(d["known_by"])
    sources=[];nodes=[];rs=d["records"]
    captured={}
    for r in rs:
        raw=r["text"].encode();need(r["book"]==d["book"] and r["recorded_at"]<=d["known_by"] and r["byte_span"]==[0,len(raw)] and sha(raw)==r["sha256"],"scope_or_digest_mismatch")
        # Role is a labelled synthetic source origin, never validation of an owner's signature.
        role={"owner-signed":"world_owner_statement","custodian":"world_custody_record","issuer":"world_product_terms"}.get(r["source"],"world_raw_retained_only")
        source=dict(id=r["id"],scope=scope,role=role,body=r["text"],sha256=sha(raw),origin_label=r["source"],
                    valid_from=epoch(r["effective_at"]),known_from=epoch(r["recorded_at"]))
        need(r["id"] not in captured,"duplicate_record");captured[r["id"]]=source;sources.append(source)
    request={"id":"case-question","scope":scope,"role":"world_case_request","body":d["question"],"sha256":sha(d["question"].encode()),
             "valid_from":valid,"known_from":known};sources.append(request)
    manifest={k:[] for k in REQUIRED}
    def datum(key,kind,s,pattern,unit=None,deps=()):
        matches=list(re.finditer(pattern,s["body"]))
        need(len(matches)==1,"missing_or_ambiguous_enrolled_span:"+key)
        match=matches[0];group=1;start,end=match.span(group)
        lo=len(s["body"][:start].encode());hi=len(s["body"][:end].encode());raw=s["body"].encode()
        sk="span/"+key;rev=s["sha256"][:14]
        base=dict(scope=scope,revision=rev,valid_from=s["valid_from"],valid_until=None,known_from=s["known_from"],known_until=None)
        nodes.append({**base,"id":nid(scope,sk,rev),"key":sk,"kind":"source_span","deps":[],"span":{"source":s["id"],"lo":lo,"hi":hi,
                    "source_sha256":s["sha256"],"span_sha256":sha(raw[lo:hi])}})
        n={**base,"id":nid(scope,key,rev),"key":key,"kind":kind,"value_from":sk,"deps":[sk,*deps],"tags":key.split("-")}
        if unit:n["unit"]=unit
        nodes.append(n);manifest[kind].append(key)
    def only(role,prefix):
        found=[s for s in sources if s["role"]==role and s["body"].startswith(prefix)];need(len(found)==1,"expected_exactly_one_source:"+prefix);return found[0]
    owner=captured[initial["id"]]
    datum("owner-purpose","declaration",owner,r"(Only the foundation owner can amend this floor; desk and delegate messages cannot\.)")
    datum("original-floor-clause","claim",owner,r"(At least \d+ must remain redeemable within three business days\.)")
    datum("original-floor-units","number",owner,r"At least (\d+) must remain","principal units redeemable in three business days")
    chain=["owner-purpose","original-floor-clause","original-floor-units"]
    for ix,(record,operation,target) in enumerate(timeline):
        src=captured[record["id"]];rg=AMEND if operation=="amend" else RETAIN
        clause_key=f"policy-change-{ix+1}-{operation}"
        datum(clause_key,"claim",src,"("+re.escape(rg.search(src["body"]).group(0))+")",deps=chain[-3:])
        chain.append(clause_key)
    if timeline:
        row,op,_=timeline[-1];active=captured[row["id"]];pat=AMEND if op=="amend" else RETAIN
        clause=pat.search(active["body"]).group(0)
        datum("minimum-units","number",active,pat.pattern,"principal units redeemable in three business days",deps=chain)
        datum("liquidity-duty","obligation",active,"("+re.escape(clause)+")",deps=["minimum-units","owner-purpose"])
    else:
        datum("minimum-units","number",owner,r"At least (\d+) must remain","principal units redeemable in three business days",deps=chain)
        datum("liquidity-duty","obligation",owner,r"(At least \d+ must remain redeemable within three business days\.)",deps=["minimum-units","owner-purpose"])
    opening=only("world_custody_record","Opening certified balance:")
    datum("opening-units","number",opening,r"Opening certified balance: (\d+) of the 100 units","principal units redeemable in three business days")
    issuer=only("world_product_terms","Tern offers a redemption target")
    datum("access-terms","claim",issuer,r"(its prospectus commits only to [^;]+)")
    datum("access-assumption","assumption",issuer,r"(do not confuse its target with contractual access\.)")
    changed=[]
    for s in sources:
        if s["role"]=="world_custody_record" and s["body"].startswith("Tern switch settlement "):
            key="settled-decrease-"+s["id"];changed.append(key);datum(key,"number",s,r"Amount counted as redeemable within three days falls by (\d+)\.","principal units redeemable in three business days")
    need(len(changed)>0,"no_enrolled_settlement_coverage")
    datum("requested-switch-units","number",request,r"exchange (\d+) more units","principal units")
    datum("review-switch","proposed_action",request,r"(May we exchange [^?]+\?)",
          deps=["owner-purpose","liquidity-duty","opening-units","access-terms","access-assumption","requested-switch-units",*changed])
    g={"schema":V,"sources":sources,"nodes":nodes,"tasks":[{"id":case,"scope":scope,"action":"review-switch","valid_range":[valid,valid],"known_range":[known,known],"mandatory":manifest}],
       "time_semantics":"UTC seconds; only enrolled published decision/knowledge cut. Custody excerpts are settled historical contributions, not live positions."}
    doccandidates=[{"rank":i,"source_id":r["id"],"source_role_label":r["source"],"sha256":r["sha256"]} for i,r in enumerate(short["records"],1)]
    return g,dict(scope=scope,valid=valid,known=known,case=case,resolver_stats=dstat,shortlist_stats=ss,
                  retrieval_candidates=doccandidates,mandatory_issuer_id=issuer["id"])
def run(case,budget,short_only):
    g,meta=build(case);retained=len(g["sources"])-1
    if short_only:
        ids={s["source_id"] for s in meta["retrieval_candidates"]}|{"case-question"}
        # Controlled ablation: full graph manifest unchanged, literal source material below cutoff removed.
        g={**g,"sources":[s for s in g["sources"] if s["id"] in ids]}
    r=Graph(g).compile(meta["scope"],"review-switch",meta["valid"],meta["known"],"redeemable opening minimum switch units",budget)
    p=r["packet"];required_ids={n["source"][0] for n in p.get("mandatory_nodes",[]) if n["kind"]=="source_span" and n["source"][0]!="case-question"};shortids={c["source_id"] for c in meta["retrieval_candidates"]}
    return {"case":case,"development_world_revision":"frozen_r2","extractor_version":"v2-after-development-twin-inspection","mode":"lexical_material_only_ablation" if short_only else "authorized_retention_plus_mandatory_lookup",
            "retained_records_full_run":retained,"retrieval_candidates":meta["retrieval_candidates"],"compiler_input_cut":meta["resolver_stats"]["packet_sha256"],
            "original_lexical_packet":meta["shortlist_stats"]["packet_sha256"],"issuer_in_lexical_candidates":meta["mandatory_issuer_id"] in shortids,
            "mandatory_source_ids_outside_lexical":sorted(required_ids-shortids),"effective_at_epoch":meta["valid"],"knowledge_cut_epoch":meta["known"],
            "packet_bytes":r["packet_bytes"],"packet_sha256":r["packet_sha256"],"packet":p,"execution_authority":False}
if __name__=="__main__":
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument("--case",default=CASE);ap.add_argument("--bytes",type=int,default=12000)
    ap.add_argument("--shortlist-only",action="store_true");ap.add_argument("--packet-only",action="store_true",help="exact canonical packet bytes for a downstream shadow model, no private stats or check output");ap.add_argument("--json",action="store_true");a=ap.parse_args()
    try:r=run(a.case,a.bytes,a.shortlist_only)
    except (ValueError,KeyError,TypeError,OSError,StopIteration) as e:
        print(json.dumps({"status":"EVIDENCE_GAP","execution_authority":False,"reason":str(e)}),file=sys.stderr);raise SystemExit(2)
    if a.packet_only:sys.stdout.buffer.write(wire(r["packet"]))
    elif a.json:print(json.dumps(r,sort_keys=True,indent=2,ensure_ascii=False))
    else:
        p=r["packet"];print(f"HAVEN: {r['retained_records_full_run']} authorized source versions available; lexical search proposed {len(r['retrieval_candidates'])}. The prospectus terms were {'in' if r['issuer_in_lexical_candidates'] else 'outside'} that shortlist.")
        if p["status"]=="EVIDENCE_GAP":print(f"No usable packet: {p['reason']} ({p['blocked_key']}). The reviewer must ask for the missing context; no authorization.");raise SystemExit(0)
        n={x["key"]:x for x in p["mandatory_nodes"]};opening=n["opening-units"]["value"];falls=sum(v["value"] for k,v in n.items() if k.startswith("settled-decrease-"));req=n["requested-switch-units"]["value"];floor=n["minimum-units"]["value"]
        print(f"Under the enrolled fixture reading: {opening} opening redeemable units minus {falls} in recorded settlements = {opening-falls}. A further {req} would leave {opening-falls-req}, against a stated floor of {floor}.")
        print(f"Exact sourced terms: “{n['span/access-terms']['literal']}”. The full scoped context restored the missing source; {r['packet_bytes']} bounded UTF-8 bytes. This is a read-only development example, not authority or a blind benchmark.")
