"""Retrospective read-only review: show the source change or explicitly refuse the refresh."""
import argparse,base64,importlib.util,json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
LAYER=HERE.parent/"w1_layered_context"
SHADOW=HERE.parent/"w1_shadow_memory_evolution"
sys.path.insert(0,str(LAYER))
from long_world import load as world_load,epoch
from authority_lane import select,AMEND,BASE
from decision_hinge import solve,PINS as PACKETS
from graph import sha,wire,need

spec=importlib.util.spec_from_file_location("scoped_shadow_declarations",SHADOW/"experiment.py")
shadow=importlib.util.module_from_spec(spec);spec.loader.exec_module(shadow)
CASE="96d9a16a997400"
POLCUT=("2025-05-09T18:00:00Z","2025-05-15T18:00:00Z")
# Published after inspecting held-in source histories. Source coverage in THIS bounded fixture only.
# Hash-ordered record ids, role/channel, the relevant clocks/reference, and complete byte digests.
COVER={POLCUT[0]:(132,"a9164d5919b91b18f857e995e0144538bb9e3502683262dd2e8e834e6a12f927"),
       POLCUT[1]:(139,"46d5532ee046d4bc711e24508d8a5b78ce2e8b6c8fa836313765ce31f518a0e3"),
       6:(4,"c6388517d8114cfefe61dc3bf5f7b4bc715d78b5a849996f8d9e1e791098854a"),
       7:(5,"82858e38588ea44bd13858055afced00c5c36406a286cdb59c202e830e9d11ec")}
def coverage(cut,rows):
    n,h=COVER[cut];digest=sha(wire(sorted(rows)))
    return dict(status="PINNED_FIXTURE_PREFIX" if len(rows)==n and digest==h else "INCOMPLETE_OR_DIFFERENT",
                expected=n,observed=len(rows),actual_set_sha256=digest,expected_set_sha256=h,
                global_completeness="NOT_ESTABLISHED")

def evidence(record,text):
    raw=record["text"].encode();needle=text.encode()
    need(raw.count(needle)==1 and record["sha256"]==sha(raw),"ambiguous_or_unbound_literal")
    lo=raw.index(needle);return {"source_id":record["id"],"role_label":record["source"],"quote":text,
                                 "source_span":[record["id"],sha(raw),lo,lo+len(needle),sha(needle)],
                                 "valid_at_source":record["effective_at"],"known_at_source":record["recorded_at"]}
def owner_view(p,t,table):
    rows=[r for r in p["records"] if r["book"]=="HAVEN" and r["recorded_at"]<=t and r["effective_at"]<=t]
    need(all(r["sha256"]==sha(r["text"].encode()) for r in rows),"record_bytes_changed")
    cov=coverage(t,[(r["id"],r["source"],r["recorded_at"],r["effective_at"],r["sha256"]) for r in rows])
    view=dict(coverage=cov,cut={"valid":t,"known":t})
    if cov["status"]!="PINNED_FIXTURE_PREFIX":return {**view,"recommendation":"UNKNOWN"}
    b,updates,floor=select(dict(book="HAVEN",records=rows,known_by=t,decision_at=t))
    # Use the existing typed quantity/term compiler, but recheck each immutable source span
    # against bytes actually visible at THIS cut. Never take its later policy as earlier policy.
    by={r["id"]:r for r in rows}
    def value(key):
        leaf=table["span/"+key];rid,body,lo,hi,span=leaf["source"];r=by[rid];raw=r["text"].encode()
        need(sha(raw)==body and sha(raw[lo:hi])==span and raw[lo:hi].decode()==leaf["literal"],"value_outside_current_snapshot")
        ev={"source_id":rid,"source_span":leaf["source"],"role_label":r["source"],"quote":leaf["literal"],
            "known_at_source":r["recorded_at"],"valid_at_source":r["effective_at"]}
        return table[key].get("value",leaf["literal"]),ev
    opening,opening_ev=value("opening-units");v=[value(k) for k in sorted(table) if k.startswith("settled-decrease-")]
    term,term_ev=value("access-terms")
    need(term=="its prospectus commits only to twenty business days","issuer_term_not_interpreted")
    # A stable counterfactual question is replayed at the earlier cut. Not an archived decision.
    req=table["requested-switch-units"]["value"];need(req==8 and "exchange 8 more units" in p["question"],"different_review_question")
    f=updates[-1][0] if updates else b
    src=evidence(f,AMEND.search(f["text"]).group() if updates else BASE.search(f["text"]).group())
    result=solve({"valid_at":epoch(t),"known_cut":epoch(t),"book":"HAVEN","operative_floor":floor,
                  "incoming_qualifying_units":0,"opening":opening,"debited":[n for n,_ in v],"switch_units":req,"known_sources":{}})
    return {**view,"recommendation":result["status"],"minimum":floor,"projected":result["post_switch_eligible_range"][0],
            "governing_evidence":src,"position_and_terms_evidence":[opening_ev,term_ev,*[ev for _,ev in v]]}
def owner():
    p,stats=world_load(CASE,"full");need(stats["packet_sha256"]=="b2ee62132398de9db628871d11fc06782abcc7d406bc12ecf0e768725f569998","upstream_world_changed")
    pin=PACKETS[CASE];b=(LAYER/"packets"/(CASE+"."+pin+".json")).read_bytes();need(sha(b)==pin,"typed_packet_changed")
    table={n["key"]:n for n in json.loads(b)["mandatory_nodes"]}
    old,new=[owner_view(p,t,table) for t in POLCUT]
    if "UNKNOWN" in (old["recommendation"],new["recommendation"]):return dict(id="owner-floor",scope="HAVEN",decision="Can this floor assessment be refreshed?",status="UNKNOWN",prior=old,now=new,story="The owner-policy history is not fully available at the enrolled cut.")
    need(old["position_and_terms_evidence"]==new["position_and_terms_evidence"] and old["projected"]==new["projected"],"other_dependencies_changed")
    return dict(id="owner-floor",scope="HAVEN",decision="Does this same proposed eight-unit switch fit the three-day floor?",
        history="One owner-amendment history, not counterfactual twin results. The earlier recommendation is replayed now on an unchanged hypothetical, not an archived message.",
        status="PREVIOUS_ASSESSMENT_STALE",prior=old,now=new,
        story=f"The projected {new['projected']} redeemable units did not change. The owner amended the floor from {old['minimum']} to {new['minimum']}; the switch went from {old['minimum']-old['projected']} below to {new['projected']-new['minimum']} above this condition alone.")
def journal():
    raw=(SHADOW/"frozen/occurrences.json").read_bytes()
    need(sha(raw)=="3165c1f6f9c97827ddf7649f93c09e648fad547a23ef25a70599595512b8b780","unrecognized_source_journal")
    es=[]
    for row in json.loads(raw):
        material=base64.b64decode(row["raw"],validate=True);need(sha(material)==row["sha256"],"corrupt_occurrence")
        es.append(shadow.Event(row["seq"],row["book"],row["id"],row["ref"],row["role"],row["kind"],material,row["sha256"]))
    return tuple(es)
def receipt_view(es,cut):
    events=[e for e in es if e.book=="A" and e.seq<=cut]
    cov=coverage(cut,[(e.id,e.role,e.seq,e.ref,e.digest) for e in events]);view=dict(cut={"knowledge_ingress_seq":cut,"economic_effective_time":"NOT_REPRESENTED"},coverage=cov)
    if cov["status"]!="PINNED_FIXTURE_PREFIX":return {**view,"recommendation":"UNKNOWN"}
    rr=shadow.simple_scan(events,"A","S17",cut)
    if rr["state"] not in ("source_declares","source_withdraws"):return {**view,"recommendation":"UNKNOWN"}
    e=next(e for e in events if e.id==rr["source_id"]);lo,hi=rr["byte_span"]
    ev={"source_id":e.id,"source_span":[e.id,e.digest,lo,hi,sha(e.raw[lo:hi])],"role_label":e.role,"quote":rr["quote"],"known_ingress_seq":e.seq}
    return {**view,"recommendation":"MAY_CITE_DECLARATION" if rr["state"]=="source_declares" else "REOPEN_SOURCE_CONFIRMATION","evidence":ev,"supersedes":rr["supersedes"],"basis_occurrence":rr["basis"]}
def receipt(missing):
    es=journal();prior=receipt_view(es,6)
    latest=tuple(e for e in es if not (missing and e.seq==7))
    now=receipt_view(latest,7)
    if now["recommendation"]=="UNKNOWN":
        status="REFRESH_UNVERIFIED";story="The earlier declaration was recorded, but the current evidence read is incomplete. Do not reuse the old recommendation; restore the missing source coverage."
    else:
        need(now["supersedes"]==prior["evidence"]["source_id"] and prior["basis_occurrence"]==now["basis_occurrence"],"withdrawal_not_bound_to_prior_declaration")
        status="PREVIOUS_ASSESSMENT_STALE";story="The custodian withdrew its own earlier declaration. Reopen confirmation before citing settlement as currently declared. This does not show a cash movement or reversal."
    return dict(id="receipt-unavailable" if missing else "receipt-withdrawn",scope="Book A / S17",status=status,prior=prior,now=now,
        decision="Can the report still cite a current custodian declaration?",history="Retrospective reading of one actual journal prefix at two knowledge cuts; no economic effective date provided.",
        story=story)
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--history",choices=("all","owner-floor","receipt-withdrawn","receipt-unavailable"),default="all");p.add_argument("--json",action="store_true");o=p.parse_args()
    jobs={"owner-floor":owner,"receipt-withdrawn":lambda:receipt(False),"receipt-unavailable":lambda:receipt(True)}
    rows=[]
    for k,fn in jobs.items():
        if o.history not in ("all",k):continue
        try:rows.append(fn())
        except (ValueError,KeyError,IndexError,StopIteration,OSError) as exc:
            # Never carry forward a recommendation when a pinned reader, source or dependency changed.
            rows.append(dict(id=k,scope="enrolled fixture",decision="Can this review be reconstructed?",status="REFRESH_UNVERIFIED",
                             prior={"recommendation":"UNKNOWN"},now={"recommendation":"UNKNOWN"},
                             story="The enrolled evidence could not be reconstructed. Do not use a previous recommendation.",
                             technical_reason=type(exc).__name__))
    if o.json:print(json.dumps({"schema":"og.context-diff/1","execution_authority":False,"applied_effects":[],"reviews":rows},indent=2,ensure_ascii=False));return
    for r in rows:
        print(r["decision"],"—",r["scope"]);print(r["prior"]["recommendation"],"→",r["now"]["recommendation"]);print(r["story"])
        for k in ("prior","now"):
            v=r[k];e=v.get("governing_evidence",v.get("evidence"))
            if e: print("  "+k+": “"+e["quote"]+"” ["+e["source_id"]+"]")
        print()
    print("Replayed fixture advice, not historical advice actually sent, a live source guarantee, or permission to transact.")
if __name__=="__main__":main()
