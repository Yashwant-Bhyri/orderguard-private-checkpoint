"""Independent offline trace-integrity gate for the synthetic og-sim-v0 wire."""
import argparse
from collections import Counter
import hashlib
from itertools import zip_longest
import json
import re

WIRE = "og-sim-v0"
LABELS = set("""
scope_opened scope_closed authority_recorded quote_recorded note_recorded
unverified_no_release duplicate_event conflicting_event_id unknown_paper_order
invalid_receipt_overflow reconciliation_required paper_applied paper_partial
paper_filled paper_canceled paper_duplicate paper_stale paper_cancelled
within_cap_reserved cap_exceeded no_quote no_authority inactive_authority
invalid_or_stale_quote noncurrent_read_cut adapter_abstained scope_frozen
invalid_model_response paper_candidate_did_not_admit scope_not_open
conflicting_request_id historical_label_not_new_admission
""".split())
MISSING = {"no_authority","no_quote","noncurrent_read_cut","scope_not_open","conflicting_request_id"}
PHASES = ("paper_snapshot","read_context","capture","model_stub","hard_gate")
VERDICTS = ("ALLOW","REFUSE","HOLD")
ABSENT = object()


def canonical(x):
    return json.dumps(x,sort_keys=True,ensure_ascii=True,separators=(",",":"),allow_nan=False).encode("ascii")


def feed(h, x):
    b = canonical(x)
    h.update(len(b).to_bytes(8,"big")+b)


def natural(x):
    return type(x) is int and x>=0


def parse_file(path):
    def pairs(p):
        d={}
        for k,v in p:
            if k in d: raise ValueError("duplicate_key")
            d[k]=v
        return d
    def invalid_constant(c): raise ValueError("nonfinite")
    with open(path,encoding="utf-8") as stream:
        for line in stream:
            if not line.strip(): continue
            yield json.loads(line,object_pairs_hook=pairs,parse_constant=invalid_constant)


def semantic(out):
    # Remove only these *positions*, not like-named fields nested in evidence.
    r=dict(out)
    r.pop("queue_age_ns",None)
    if isinstance(r.get("phases"),list):
        r["phases"]=[{k:v for k,v in p.items() if k!="elapsed_ns"}
                     if isinstance(p,dict) else p for p in r["phases"]]
    return r


def audit(inputs,outputs):
    errors=Counter()
    examples={}
    reason_counts=Counter()
    decisions=Counter()
    decision_reasons=Counter()
    decision_status=Counter()
    unknown=Counter()
    evidence_modes=Counter()
    op_counts=Counter()
    attempts=matched=rows=outrows=0
    # No tenant, book, event ID, request ID, free-form reason or phase becomes a metric label.
    times={k:{"available":0,"min_ns":None,"max_ns":None} for k in PHASES+("queue_age",)}
    scopes={}
    def bad(k,i):
        errors[k]+=1
        if len(examples.setdefault(k,[]))<3: examples[k].append(i)
    def timed(k,value,i):
        if value is None: return
        if not natural(value): bad("invalid_timing",i); return
        s=times[k]; s["available"]+=1
        s["min_ns"]=value if s["min_ns"] is None else min(s["min_ns"],value)
        s["max_ns"]=value if s["max_ns"] is None else max(s["max_ns"],value)
    for i,(inp,out) in enumerate(zip_longest(inputs,outputs,fillvalue=ABSENT),1):
        if inp is not ABSENT: rows+=1
        if out is not ABSENT: outrows+=1
        if inp is ABSENT: bad("extra_output",i); continue
        if not isinstance(inp,dict) or inp.get("v")!=WIRE or type(inp.get("seq")) is not int or inp["seq"]!=i:
            bad("invalid_input_envelope",i); continue
        op=inp.get("op")
        if op not in ("begin","event","decision","end") or not all(isinstance(inp.get(k),str) and inp[k] for k in ("tenant","book")):
            bad("invalid_input_identity",i); continue
        scope=(inp["tenant"],inp["book"])
        if scope not in scopes:
            scopes[scope]={"h":hashlib.sha256(b"og-trace-v1:scope\0"),"ids":{},"history":{},
                           "snap":None,"begun":False,"ended":False}
        s=scopes[scope]
        if op=="begin":
            if s["begun"]: bad("duplicate_begin",i)
            s["begun"]=True
        if op=="end":
            if s["ended"] or not s["begun"]: bad("invalid_end",i)
            s["ended"]=True
        op_counts[op]+=1
        if op=="event" and (not s["begun"] or s["ended"]): bad("event_outside_scope",i)
        if op=="decision": attempts+=1
        if out is ABSENT: bad("missing_output",i); continue
        if not isinstance(out,dict): bad("output_not_object",i);continue
        if type(out.get("seq")) is not int or any(out.get(k)!=inp[k] for k in ("op","seq","tenant","book")) or out.get("v",WIRE)!=WIRE:
            bad("out_of_order_or_identity_mismatch",i);continue
        st=out.get("status"); reason=out.get("reason")
        if not all(isinstance(t,str) and t for t in (reason,st)): bad("missing_status_or_reason",i); continue
        label=reason if reason in LABELS else "OTHER"
        reason_counts[label]+=1
        feed(s["h"],[inp,semantic(out)])
        prev=s["snap"]
        pos,res,projected=(out.get(k) for k in ("position_cents","reserved_cents","projected_cents"))
        snap=(pos,res) if natural(pos) and natural(res) else None
        if snap is not None and (not natural(projected) or projected!=sum(snap)):
            bad("inconsistent_projection",i)
        if op=="event":
            if inp.get("kind")=="receipt" and inp.get("state")=="unknown":
                # Even an invalid or duplicate unknown must not cause a release.
                unknown["observed"]+=1
                if reason not in {"unverified_no_release","duplicate_event","conflicting_event_id","unknown_paper_order"} or st not in {"ok","replayed","blocked"} or out.get("terminal") is True:
                    bad("unknown_reported_as_terminal_or_ambiguous",i)
                if snap is None or prev is None: bad("unknown_ledger_unmeasured",i)
                elif snap!=prev: bad("unknown_moved_ledger",i)
                else: unknown["unchanged_ledger"]+=1
            ident=inp.get("id")
            if isinstance(ident,str) and st=="ok": s["ids"].setdefault(ident,i)
        if op=="decision":
            valid=True
            def fault(k):
                nonlocal valid
                valid=False; bad(k,i)
            verdict=out.get("verdict")
            if verdict not in VERDICTS or st not in ("decided","blocked","replayed"): fault("invalid_scoped_disposition")
            else:
                decisions[verdict]+=1; decision_reasons[label]+=1; decision_status[st]+=1
            if "request_id" in out and out["request_id"]!=inp.get("request_id"): fault("request_identity_mismatch")
            if (not s["begun"] or s["ended"]) and (st,verdict,reason)!=("blocked","HOLD","scope_not_open"): fault("decision_outside_scope")
            if st=="blocked" and verdict!="HOLD": fault("inconsistent_blocked_disposition")
            if reason!="scope_not_open" and (snap is None or not natural(projected)): fault("missing_decision_snapshot")
            if not {"projected_cents","reserved_cents","packet_sha256","evidence_ids"}<=out.keys(): fault("missing_decision_field")
            ev=out.get("evidence_ids")
            if not isinstance(ev,list) or not all(isinstance(x,str) and x for x in ev):
                fault("invalid_evidence_list");ev=[]
            if len(ev)!=len(set(ev)): fault("duplicate_evidence_id")
            packet=out.get("packet_sha256")
            if packet is not None and (not isinstance(packet,str) or re.fullmatch("[0-9a-f]{64}",packet) is None): fault("invalid_packet_digest")
            if (ev or verdict=="ALLOW") and packet is None: fault("missing_packet_digest")
            prevdecision=s["history"].get(out.get("replay_of_seq")) if type(out.get("replay_of_seq")) is int else None
            if st=="replayed":
                if prevdecision!=(inp.get("request_id"),verdict,packet,ev) or reason!="historical_label_not_new_admission":
                    fault("invalid_historical_pointer")
            elif ev:
                cut=inp.get("read_cut",i-1)
                if not natural(cut) or any(x not in s["ids"] or s["ids"][x]>min(cut,i-1) for x in ev): fault("unresolved_evidence_at_cut")
            if ev: evidence_modes["ordered_refs"]+=1
            elif verdict!="ALLOW" and (reason in MISSING or (st=="replayed" and prevdecision is not None)):
                evidence_modes["explicit_gap_or_historical_gap"]+=1
            else: fault("implicit_evidence_gap")
            s["history"][i]=(inp.get("request_id"),verdict,packet,ev)
            phases=out.get("phases",[])
            if not isinstance(phases,list): fault("invalid_phases")
            else:
                seen=set()
                for p in phases:
                    if not isinstance(p,dict) or not isinstance(p.get("phase"),str): fault("invalid_phase"); continue
                    phase=p["phase"]
                    if phase in seen: fault("duplicate_phase");continue
                    seen.add(phase)
                    if phase=="capture" and "sha256" in p and p["sha256"]!=packet: fault("capture_digest_mismatch")
                    if phase=="model_stub" and "receiver_sha256" in p and p["receiver_sha256"]!=packet: fault("receiver_digest_mismatch")
                    if phase=="hard_gate" and "verdict" in p and p["verdict"]!=verdict: fault("phase_verdict_mismatch")
                    if phase in PHASES: timed(phase,p.get("elapsed_ns"),i)
                    elif "elapsed_ns" in p and p["elapsed_ns"] is not None and not natural(p["elapsed_ns"]): fault("invalid_timing")
            timed("queue_age",out.get("queue_age_ns"),i)
            if valid: matched+=1
        elif "verdict" in out: bad("unexpected_nondecision_verdict",i)
        s["snap"]=snap
    if not rows or not attempts: bad("no_decision_workload",0)
    if any(s["begun"] and not s["ended"] for s in scopes.values()):bad("unclosed_scope",0)
    for s in times.values(): s["missing_or_not_applicable"]=attempts-s["available"]
    digest=hashlib.sha256(b"og-trace-v1:manifest\0")
    for key,s in sorted(scopes.items()): feed(digest,[key,s["h"].hexdigest()])
    return {"format":"og-trace-v1","wire":WIRE,"pass":not errors,
            "input_rows":rows,"output_rows":outrows,"attempted_decisions":attempts,
            "matched_decision_records":matched,"scope_count":len(scopes),"input_ops":dict(op_counts),
            "decision_labels_including_replays":dict(decisions),"all_reasons":dict(reason_counts),
            "decision_status":dict(decision_status),"decision_reasons":dict(decision_reasons),"unknown_receipts":dict(unknown),
            "evidence":dict(evidence_modes),"timing":times,
            "scoped_replay_sha256":digest.hexdigest() if not errors else None,
            "errors":dict(errors),"example_row_ordinals":examples}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("tape");p.add_argument("result");p.add_argument("--compare",help="independent second replay JSONL")
    a=p.parse_args()
    try:
        result=audit(parse_file(a.tape),parse_file(a.result))
        if a.compare:
            other=audit(parse_file(a.tape),parse_file(a.compare))
            equal=result["pass"] and other["pass"] and result["scoped_replay_sha256"]==other["scoped_replay_sha256"]
            result["repeat"]={"pass":equal,"second_trace_valid":other["pass"],
                              "second_errors":other["errors"],"second_sha256":other["scoped_replay_sha256"]}
            result["pass"]=bool(equal)
    except (OSError,UnicodeError,ValueError,RecursionError):
        result={"format":"og-trace-v1","pass":False,"errors":{"unreadable_input_or_invalid_json":1}}
    print(json.dumps(result,sort_keys=True,indent=2))
    return 0 if result["pass"] else 1

if __name__=="__main__": raise SystemExit(main())
