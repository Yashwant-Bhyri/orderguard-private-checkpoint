"""Small local acceptance controls for graph, optional traces, scope/time pin and packet budget."""
import copy,json
from pathlib import Path
from graph import *
HERE=Path(__file__).resolve().parent
d=parse((HERE/"retained.json").read_bytes())
def run(data=d,budget=7500,cut=20):return Graph(data).compile("T/A","review-ticket",50,cut,"dashboard desk match ticket review",budget,4)
r=run();old=run(cut=10);packet=wire(r["packet"])
assert len(packet)==r["packet_bytes"] and sha(packet)==r["packet_sha256"] and b"T/B" not in packet
assert b"OGT-01/ops/r2" not in wire(old["packet"])
assert all(n["v_k_intervals"][3] is None for n in old["packet"]["mandatory_nodes"])
assert {x["kind"] for x in r["packet"]["mandatory_nodes"]}==REQUIRED|{"source_span"}
assert all(not (x.get("untrusted") or x.get("source_role") in {"tool_result","context_trace"}) for x in r["packet"]["mandatory_nodes"])
assert any(x["kind"]=="tool_trace" for x in r["packet"]["untrusted_context"])
tight=run(budget=512);size=tight["packet"]["min_required_packet_bytes"];assert tight["packet_bytes"]<=512 and "mandatory_nodes" not in tight["packet"]
fits=run(budget=size);assert fits["packet_bytes"]==size and not fits["packet"]["untrusted_context"]
def negative(change,why):
    a=copy.deepcopy(d);change(a);r=run(a);assert r["packet"]["status"]=="EVIDENCE_GAP" and r["packet"]["reason"]==why and not r["packet"]["usable_for_review"],r["packet"];return why
def node(d,k):return next(n for n in d["nodes"] if n["scope"]=="T/A" and n["key"]==k)
names=[
negative(lambda a:a["sources"].remove(next(s for s in a["sources"] if s["scope"]=="T/A" and s["id"]=="OGT-01/ops/r2")),"missing_source"),
negative(lambda a:node(a,"review-duty")["deps"].append("dashboard-match-hint"),"untrusted_trace_on_mandatory_path"),
negative(lambda a:node(a,"ledger-assumption")["deps"].append("review-ticket"),"dependency_cycle"),
negative(lambda a:node(a,"span/owner-intent").update(span={**node(a,"span/owner-intent")["span"],"lo":2}),"span_mismatch"),
negative(lambda a:next(s for s in a["sources"] if s["scope"]=="T/A" and s["id"].endswith("/owner-intent")).update(role="world_source_claim"),"source_role_type_mismatch"),
negative(lambda a:node(a,"span/review-duty").update(known_from=21),"missing_at_cut")]
print(json.dumps({"local_controls":"passed","packet_bytes":len(packet),"mandatory_only_budget":size,"explicit_gap_reasons":names},indent=2))
