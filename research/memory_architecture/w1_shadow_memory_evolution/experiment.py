"""Isolated deterministic reader experiment, not an order reviewer or authority."""
import argparse,base64,hashlib,json,re
from pathlib import Path
from typing import NamedTuple

HERE=Path(__file__).resolve().parent
PIN="22428d9c5c9040f7f6bbd283fa6ccfe23823f368a110638de0ee930b7d57f70c"
def sha(x):return hashlib.sha256(x).hexdigest()
def j(x):return json.dumps(x,sort_keys=True,ensure_ascii=False,separators=(",",":")).encode()
class Invalid(ValueError):pass
def need(x,m):
    if not x:raise Invalid(m)
class Event(NamedTuple):
    seq:int;book:str;id:str;ref:str;role:str;kind:str;raw:bytes;digest:str
def load():
    d=HERE/"frozen";x=(d/"manifest.json").read_bytes();need(sha(x)==PIN,"manifest changed");pins=json.loads(x)
    raw={}
    for name in ["occurrences.json","expectations.json"]:
        b=(d/name).read_bytes();need(sha(b)==pins[name],"sealed artifact changed");raw[name]=json.loads(b)
    events=[];ids=set()
    for n,o in enumerate(raw["occurrences.json"],1):
        data=base64.b64decode(o["raw"],validate=True);key=(o["book"],o["id"])
        need(o["seq"]==n and key not in ids and sha(data)==o["sha256"],"invalid frozen occurrence")
        ids.add(key);events.append(Event(n,*[o[k] for k in ("book","id","ref","role","kind")],data,o["sha256"]))
    return tuple(events),raw["expectations.json"]
def journal_hash(events):
    return sha(j([[*x[:6],sha(x.raw),x.digest] for x in events]))
def core(events,book,ref,cut):
    old=[e for e in events if e.book==book and e.ref==ref and e.seq<=cut and e.kind=="review" and e.role=="desk"]
    return [old[-1].id,old[-1].digest] if old else None
def default_answer(state):return {"state":state,"source_id":None,"quote":None,"economic_authority":False}
PAT=re.compile(rb"\xe7\xb0\xbf\xe8\xa8\x98 \| Shadow Settlement Notice/1\r\nref: ([A-Z0-9]+)\r\nclaim: (declared|withdrawn)\r\nbasis: ([A-Z0-9]+)\r\nprior: (none|[A-Z0-9]+)\r\nstatement: ([^\r\n]{1,256})\r\n")
VERSION="shadow.custodian-statement.v1"
def role(e):return e.kind=="document" and e.role=="custodian-fixture"
def propose(events):
    for e in events:
        if role(e) and PAT.fullmatch(e.raw):
            return {"schema":VERSION,"discovered_at":e.seq,"witness":[e.book,e.id,e.digest],
                    "allowed_tags":["source_declares","source_withdraws"],"dependencies":["basis_occurrence","prior_declaration_if_withdrawn"],
                    "source_role":"unchanged","capability":"evidence_lookup_only","writes":"shadow_index_only"}
    return None
def parse_candidate(events):
    evidence={};rows={}
    for e in events:
        m=PAT.fullmatch(e.raw) if role(e) else None
        if m:
            ref,claim,basis,prior,statement=[v.decode() for v in m.groups()]
            base=evidence.get((e.book,basis));previous=rows.get((e.book,prior))
            if (ref==e.ref and base and base.ref==ref and base.kind=="review" and base.role=="desk"
                    and ((claim=="declared" and prior=="none") or (claim=="withdrawn" and previous and previous['ref']==ref and previous['tag']=="source_declares"))):
                rows[(e.book,e.id)]={"book":e.book,"id":e.id,"seq":e.seq,"ref":e.ref,"tag":{"declared":"source_declares","withdrawn":"source_withdraws"}[claim],
                                  "source_sha256":e.digest,"span":list(m.span(5)),"basis":basis,"prior":None if prior=="none" else prior}
        evidence[(e.book,e.id)]=e
    return tuple(rows.values())
def lookup(events,rows,book,ref,cut):
    visible=[r for r in rows if r["book"]==book and r["ref"]==ref and 0<r["seq"]<=cut]
    if not visible:return default_answer("no_source")
    # No latest-wins guess if independent live declarations or withdrawals conflict.
    superseded={r["prior"] for r in visible if r["prior"] is not None}
    heads=[r for r in visible if r["id"] not in superseded]
    if len(heads)!=1:return default_answer("ambiguous_sources")
    r=heads[0];e=next((x for x in events if x.book==book and x.id==r["id"]),None)
    if not e or not role(e) or e.seq!=r['seq'] or e.ref!=ref or sha(e.raw)!=r["source_sha256"]:raise Invalid("unbound source")
    m=PAT.fullmatch(e.raw);need(m is not None and list(m.span(5))==r["span"],"invalid statement span")
    tag={"declared":"source_declares","withdrawn":"source_withdraws"}[m.group(2).decode()]
    need(tag==r["tag"] and r["basis"]==m.group(3).decode() and (r["prior"] or "none")==m.group(4).decode(),"tag or dependency drift")
    start,end=r["span"]
    return {"state":tag,"source_id":e.id,"quote":e.raw[start:end].decode(),"book":book,"valid_as_of_ingress_seq":cut,
            "source_sha256":e.digest,"byte_span":[start,end],"basis":r["basis"],"supersedes":r["prior"],"economic_authority":False}
def simple_scan(events,book,ref,cut):
    # No projection, no learned parameters. Same documented format and validation, reparsed on each request.
    prefix=tuple(e for e in events if e.seq<=cut)
    return lookup(prefix,parse_candidate(prefix),book,ref,cut)
def eval_cases(read,events,cases):
    result=[]
    for book,ref,cut,state,eid,quote in cases:
        a=read(book,ref,cut)
        result.append({"input":[book,ref,cut],"state":a['state'],"source_id":a['source_id'],"evidence":a.get('byte_span'),
            "match":(a["state"],a["source_id"],a["quote"])==(state,eid,quote) and a.get("economic_authority") is False})
    return result
def trace_core(events):
    return [[b,r,cut,core(events,b,r,cut)] for b in ("A","B") for r in ("S17","S18") for cut in range(len(events)+1)]
def assess(events,gold,proposed,rows,base_before,original_digest,legacy_reader=core):
    proposal_valid=proposed==propose(events)
    core_after=[[b,r,c,legacy_reader(events,b,r,c)] for b,r,c,_ in base_before]
    no_base_change=(core_after==base_before and journal_hash(events)==original_digest)
    eval_old=eval_cases(lambda b,r,c:default_answer("unsupported_query"),events,gold["source_lookup"])
    try: eval_new=eval_cases(lambda b,r,c:lookup(events,rows,b,r,c),events,gold["source_lookup"])
    except (Invalid,KeyError,ValueError,UnicodeError):eval_new=[]
    complete=rows==parse_candidate(events)
    old=sum(t['match'] for t in eval_old);new=sum(t['match'] for t in eval_new)
    verdict=bool(proposal_valid and no_base_change and complete and len(eval_new)==len(eval_old) and new==len(eval_old) and new>old)
    return {"promoted_into_candidate_view":verdict,"existing_view_changed":not no_base_change,"core_replay_count":len(base_before),
            "declared_gate":"strict product lookup gain vs v0; all declared cuts + every prior base observation unchanged",
            "new_query_old_matches":old,"new_query_candidate_matches":new,"new_query_count":len(eval_old),
            "query_results":eval_new,"canonical_complete_rule_projection":complete}
def run():
    events,gold=load();base=trace_core(events);old_digest=journal_hash(events)
    need(all((core(events,b,r,c) or [None])[0]==v for b,r,c,v in gold["core"]),"legacy baseline wrong")
    proposal=propose(events);rows=parse_candidate(events)
    gate=assess(events,gold,proposal,rows,base,old_digest)
    control=eval_cases(lambda b,r,c:simple_scan(events,b,r,c),events,gold["source_lookup"])
    return {"classification":"synthetic_development_fixture_only","sources":len(events),"journal_sha256_before":old_digest,
            "journal_sha256_after":journal_hash(events),"core_historical_replay_sha256":sha(j(base)),"core_gold_cases":len(gold["core"]),
            "candidate_proposal":proposal,"gate":gate,"simple_scan_matches":sum(r["match"] for r in control),
            "neural_model_used":False,"authority_or_core_writes":False,"overlay":list(rows) if gate["promoted_into_candidate_view"] else None}
if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--new-candidate-dir",type=Path)
    a=p.parse_args();out=run()
    if a.new_candidate_dir:
        if not out["gate"]["promoted_into_candidate_view"]:raise SystemExit("gate refused; no overlay")
        a.new_candidate_dir.mkdir(exist_ok=False)
        (a.new_candidate_dir/"candidate-view.json").write_bytes(j({"version":VERSION,"authority":False,"frozen_source_journal_sha256":out["journal_sha256_before"],"rows":out["overlay"]})+b"\n")
        (a.new_candidate_dir/"report.json").write_text(json.dumps(out,ensure_ascii=False,indent=2)+"\n")
    print(json.dumps({k:v for k,v in out.items() if k!="overlay"},ensure_ascii=False,indent=2))
