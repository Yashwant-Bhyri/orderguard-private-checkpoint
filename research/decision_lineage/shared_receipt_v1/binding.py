"""Opt-in content-bound computation reader. No formula, domain authority or source adapter lives here."""
from dataclasses import dataclass
from typing import Callable
import hashlib,json,re
def enc(o):return json.dumps(o,sort_keys=True,ensure_ascii=True,separators=(",",":"),allow_nan=False).encode()
def cid(o):return "sha256:"+hashlib.sha256(enc(o)).hexdigest()
def need(ok,msg):
    if not ok:raise ValueError(msg)
def check_ref(i,o):
    need(isinstance(o,dict) and o.get("id")==i and cid({k:v for k,v in o.items() if k!="id"})==i,"operand ID does not match actual version bytes")
def unique(pairs):
    d=dict(pairs);need(len(d)==len(pairs),"duplicate JSON name");return d
@dataclass(frozen=True)
class Contract:
    rule:str
    operation_version:str
    operands:tuple  # ordered (quantity_type, unit) requirements, not source truth
    result:tuple
    assumption_positions:tuple
    timing:Callable # explicit domain choice of clock/period
    calculate:Callable # existing domain implementation; caller-selected allowlisted contract
def dim(row):return (row["quantity_type"],row["unit"])
def build(c,refs,nodes):
    need(bool(re.fullmatch(r"[a-z0-9_.-]+/[1-9][0-9]*",c.rule)) and bool(re.fullmatch(r"[a-z0-9_.-]+/[1-9][0-9]*",c.operation_version)),"unversioned rule or operation")
    need(len(refs)==len(c.operands) and len(set(refs))==len(refs),"unexpected/missing/repeated operand reference")
    inputs=[]
    for i,wanted in zip(refs,c.operands):
        need(i in nodes,"missing referenced input");r=nodes[i];check_ref(i,r)
        need(dim(r)==wanted,"operand semantic type or dimension mismatch");inputs.append(r)
    scope=inputs[0]["scope"];need(isinstance(scope,dict) and scope and all(x["scope"]==scope for x in inputs),"scope mismatch")
    need(len(set(c.assumption_positions))==len(c.assumption_positions) and all(type(i) is int and 0<=i<len(inputs) for i in c.assumption_positions),"invalid assumption position")
    timing=c.timing(inputs);need(bool(timing.get("clock")) and bool(timing.get("effective_meaning")) and "known_bound" in timing,"missing temporal meaning")
    result=c.calculate(inputs)
    check_ref(result["id"],result)
    need(result["kind"]=="checked_computation" and result["rule"]==c.rule and result["scope"]==scope and dim(result)==c.result and
         result["inputs"]==list(refs) and result["input_types"]==[x["quantity_type"] for x in inputs],"computed result disagrees with registered inputs/contract")
    exact=result["value"];need(type(exact) is int,"integer display contract unavailable")
    body={"schema":"og.bound-calculation/1","rule":c.rule,"operation_version":c.operation_version,
          "upstream_receipt_id":result["id"],"scope":scope,"temporal":timing,
          "operands":[{"id":r["id"],"type":r["quantity_type"],"unit":r["unit"]} for r in inputs],"explicit_assumptions":[refs[i] for i in c.assumption_positions],
          "value":exact,"quantity_type":c.result[0],"unit":c.result[1],"authority":"none_from_receipt"}
    return {"id":cid(body),**body},result
def reopen(data,contracts,nodes,*,expected_type,expected_unit):
    # An outer digest alone does not prove semantics. Recompute from the registered evaluator.
    w=json.loads(data,object_pairs_hook=unique);need(enc(w)==data,"noncanonical persisted receipt")
    check_ref(w["id"],w);need(w.get("schema")=="og.bound-calculation/1" and w.get("rule") in contracts,"unregistered rule")
    refs=[x["id"] for x in w["operands"]];restored,_=build(contracts[w["rule"]],refs,nodes)
    need(enc(restored)==data,"persisted receipt differs from re-evaluated result")
    need(dim(restored)==(expected_type,expected_unit),"reported number is not the requested measure")
    return restored
