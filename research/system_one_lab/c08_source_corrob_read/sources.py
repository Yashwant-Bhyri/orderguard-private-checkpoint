"""Input-only corroboration view: a citation can resolve yet add no independent observation."""
from collections import Counter
from dataclasses import asdict
from datetime import datetime,timezone
from hashlib import sha256
from pathlib import Path
from types import SimpleNamespace
import argparse,json,sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[2]/"python"))
from orderguard_autonomy.supervise import Claim,EvidenceStore,claim_flags

INDEX="fe19ea1516ece946c8650afdaccf81e20ff03166daed9266743cf4222a318061"
CASES={"syndicated":("2025-02-06T09:20:00Z",["brief","desk"]),
       "awaiting_original":("2025-02-06T09:20:00Z",["display"]),
       "two_primaries":("2025-02-06T09:30:00Z",["brief","display"])}
def stamp(s): return datetime.strptime(s,"%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc).timestamp()
def index():
    raw=(HERE/"nursery.json").read_bytes()
    if sha256(raw).hexdigest()!=INDEX: raise ValueError("paper registry changed")
    return json.loads(raw)
def assess(case,*,metric=None):
    data=index(); when,chosen=CASES[case]; now=stamp(when); scope=data["scope"]
    query=dict(data["claim"])
    if metric is not None: query["metric"]=metric
    store=EvidenceStore()
    catalogue={r["id"]:r for r in data["records"]}
    visible={}; cites={}
    for item in catalogue.values():
        if item["scope"]!=scope or stamp(item["known_at"])>now or now-stamp(item["known_at"])>3600: continue
        path=HERE/"source"/(item["id"]+".txt")
        raw=path.read_bytes()
        if sha256(raw).hexdigest()!=item["body_sha256"]: raise ValueError("paper source changed")
        text=raw.decode()
        parents=tuple(catalogue[k]["registration_sha256"] for k in item["parents"])
        registered=store.register(item["outlet"],text,stamp(item["known_at"]),derived_from=parents)
        if registered.sha256!=item["registration_sha256"]: raise ValueError("registration disagrees with manifest")
        visible[item["id"]]=(item,text)
        cites[item["id"]]=registered.sha256
    selected=[cites[k] for k in chosen]
    native=store.assess(selected,now,3600,min_sources=2)
    # claim_flags consumes only thesis and claims: no pretend trading/agent intent needed here.
    structural=claim_flags(SimpleNamespace(thesis="",claims=tuple(Claim(text=query["metric"],value=query["value"],unit=query["unit"],evidence_sha256=h) for h in selected)),store.known())
    missing=set(); leaves=set()
    def walk(key,path):
        if key in path or key not in visible: missing.add(key); return
        r,body=visible[key]
        if r["parents"]:
            for parent in r["parents"]: walk(parent,path|{key})
        else: leaves.add(key)
    for rid in chosen: walk(rid,set())
    enrolled=[]; matching=[]
    for key in sorted(leaves):
        r,body=visible[key]; reg=data["primary_registry"].get(r["outlet"])
        if not reg or reg["scope"]!=scope: missing.add(key); continue
        enrolled.append(key)
        fields=body.partition("\n")[2]
        try: obs=json.loads(fields)
        except ValueError: continue
        if reg["metric"]==query["metric"] and type(obs.get("value")) is type(query["value"]) and obs==query:
            matching.append({"id":key,"mechanism":reg["family"],"body_sha256":r["body_sha256"],
                             "known_at":r["known_at"],"semantic_basis":"typed primary observation equals requested scope, measurement instant, metric, quantity and unit",
                             "supporting_bytes":[len(body.partition("\n")[0].encode())+1,len(body.encode())]})
    # Deduplicate separately enrolled origins by known shared registry mechanism AND the native near-copy guard.
    # If a future fixture mixed mechanisms and overlapping near-copy clusters, require explicit adjudication;
    # today the only two registered mechanisms are separately enrolled and the original pair is not near-copy.
    roots=[cites[m["id"]] for m in matching]; distinct_mechanisms={m["mechanism"] for m in matching}
    native_primary_n=store.assess(roots,now,3600,min_sources=0).independent_origins
    count=0 if not roots else (len(roots) if len(roots)==len(distinct_mechanisms)==native_primary_n else 1)
    if missing: state="unknown_ancestry"; action="Obtain the referenced original and its intake record before counting the digest."
    elif count<2: state="insufficient_independent_support";action="Request a second directly observed, relevant primary record; another rewrite is not confirmation."
    else: state="corroborated_within_paper_registry";action="Report the measured quantity, time, scope and both primary sources. Do not generalize to other properties."
    return {"schema":"og.paper.claim-corroboration/v1","case":case,"scope":scope,"as_known_at":when,"claim":query,
            "registered_citing_outlets":[visible[k][0]["outlet"] for k in chosen],"distinct_outlet_count":len({visible[k][0]["outlet"] for k in chosen}),
            "distinct_citing_texts":len({visible[k][0]["body_sha256"] for k in chosen}),"citation_ids":selected,
            "native_evidence_store":asdict(native),"native_claim_flags":structural,
            "verified_enrolled_root_count":len(enrolled),"independent_claim_supporting_root_count":count,
            "unresolved_ancestry":sorted(missing),"supporting_primary_spans":matching,"status":state,"operator_next":action,
            "effect":"none","registry_pin":INDEX}
if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--case",choices=[*CASES,"compare"],required=True)
    a=p.parse_args(); print(json.dumps({"cards":[assess(case) for case in (CASES if a.case=="compare" else [a.case])]},indent=2,sort_keys=True))
