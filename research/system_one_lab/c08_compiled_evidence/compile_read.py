"""Non-action operator projection from the prior nursery packet into the real graph input reader."""
from pathlib import Path
from hashlib import sha256
import argparse,json,sys
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
PRIOR=HERE.parent/"c08_source_corrob_read"
sys.path[:0]=[str(ROOT/"python"),str(PRIOR)]
import sources as prior
from orderguard_guard.graph import Rule,TriggerGraph

READER_SHA="c0419fc53c4a45fe76f3e2d1a0a14232e7379fb860d6a5c785157ba1af66a95f"
GRAPH_SHA="763acda0f75d91a16c9d00c1ff46c2c1e523b5ec9084cf38344fd8f12472be15"
CASES={"early":["syndicated","awaiting_original"],"later":["two_primaries"]}
INPUT="nursery_observation_documentation"
def never(*_): raise AssertionError("No operational rule evaluation in this read path")
def compile_read(cut,with_spans=False):
    if sha256((PRIOR/"sources.py").read_bytes()).hexdigest()!=READER_SHA or sha256((ROOT/"python/orderguard_guard/graph.py").read_bytes()).hexdigest()!=GRAPH_SHA:
        raise ValueError("pinned evidence-reader or native input-contract code differs")
    packets=[prior.assess(case) for case in CASES[cut]]
    if len({(p["as_known_at"],p["scope"],p["registry_pin"]) for p in packets})!=1: raise ValueError("cannot mix scopes or cuts")
    meta=prior.index(); when=packets[0]["as_known_at"]; scope=packets[0]["scope"]; claim=packets[0]["claim"]
    recs={r["registration_sha256"]:r for r in meta["records"]}
    by_id={r["id"]:r for r in meta["records"]}
    # This fixture has a single explicitly declared primary for each cited report;
    # do not guess a publisher -> root when a future packet has a different shape.
    events=[]; root_events=[]; groups={}; gaps=[]; checked={}; trace={}
    for packet in packets:
        if packet["claim"]!=claim: raise ValueError("different claims cannot share this requirements view")
        support={p["id"]:p for p in packet["supporting_primary_spans"]}
        for cite in packet["citation_ids"]:
            rec=recs[cite]; src=rec["outlet"]
            ev={"type":"notice","src":src,"scope":scope,"input":INPUT,"cite":cite}
            if rec["scope"]!=scope or prior.stamp(rec["known_at"])>prior.stamp(when): raise ValueError("out-of-scope citation")
            events.append(ev)
            if len(rec["parents"])!=1:
                gaps.append({"citing_outlet":src,"citation_ref":cite,"reason":"no_unique_declared_primary"}); continue
            pid=rec["parents"][0]
            if pid in packet["unresolved_ancestry"] or pid not in support:
                gaps.append({"citing_outlet":src,"citation_ref":cite,"missing_root":pid,
                             "reason":"original_not_available_at_cut" if pid in packet["unresolved_ancestry"] else "no_bound_primary_for_claim"})
                continue
            pr=by_id[pid]; span=support[pid]
            if pr["parents"] or pr["scope"]!=scope or prior.stamp(pr["known_at"])>prior.stamp(when) or span["body_sha256"]!=pr["body_sha256"]:
                raise ValueError("primary pin/scope/cut mismatch")
            group="enrolled:"+span["mechanism"]
            if src in groups and groups[src]!=group: raise ValueError("ambiguous outlet grouping; do not group")
            groups[src]=group; root_events.append(ev)
            trace.setdefault(group,{"registration_ref":pr["registration_sha256"],"citing_outlets":[]})["citing_outlets"].append(src)
            checked[pid]={"source_file":str((PRIOR/"source"/(pid+".txt")).relative_to(ROOT)),"registration_ref":pr["registration_sha256"],**span}

    matcher=lambda e: e.get("type")=="notice" and e.get("scope")==scope and e.get("input")==INPUT
    # Use only the actual non-price matcher/read_inputs schema. No checked functions call 'fires'.
    rule=Rule("paper.c08.read-only","Coverage of documents about the Room R2 opening survey.",[INPUT],never,0,"none",matchers={INPUT:matcher})
    def native(events,groups):
        graph=TriggerGraph(rules=[rule],groups=groups,baseline=[],min_sources=2)
        out=graph.read_inputs(events,rule)[INPUT]
        return {"value":out["value"],"sources":sorted(out["sources"]),"by_source":out["by_source"],"needs":graph.min_sources}
    default=native(events,{})
    projected=native(root_events,groups)
    return {"schema":"og.paper.compiled-graph-input/v1","native_method":"orderguard_guard.graph.TriggerGraph.read_inputs",
            "input_name":INPUT,"knowledge_cut":when,"scope":scope,"prior_packet_names":CASES[cut],"prior_enrollment_pin":prior.INDEX,
            "as_reported_outlet_input":default,"root_qualified_input":projected,"citing_outlets_by_verified_source_kind":trace,
            "unresolved_inputs":gaps,"value_means":"A document hit this coverage input, not the tray count or truth of the claim.",
            "coverage":"two_verified_source_kinds_present" if len(projected["sources"])>=projected["needs"] else "needs_another_primary",
            "semantic_support_from_graph":"not_assessed","independence_beyond_enrolled_paper_registry":"unknown",
            "typed_observation_evidence":({"query":claim,"scope":"Exact prior typed observation only; not independently adjudicated truth.","primary_spans":list(checked.values())}
                                           if with_spans else None),
            "operational_conclusion":"unknown","authority":"not_evaluated","rule_evaluated":False,"action":"none",
            "operator_next":"Retrieve the original imaging record; don't count the digest on its own." if gaps else
                              "Inspect the two original, scoped observations before interpreting the reported count."}
if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--cut",choices=(*CASES,"compare"),required=True)
    p.add_argument("--include-observation-spans",action="store_true");args=p.parse_args()
    print(json.dumps({"cards":[compile_read(c,args.include_observation_spans) for c in (CASES if args.cut=="compare" else [args.cut])]},sort_keys=True,indent=2))
