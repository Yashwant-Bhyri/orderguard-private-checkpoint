"""Finite local context compiler for scoped, enrolled fixture graphs. Zero action capability."""
import hashlib,json,re
from collections import Counter
V="og.layered-context/1"
KINDS={"source_span","claim","number","assumption","declaration","obligation","proposed_action","tool_trace","context_trace"}
TRACES={"tool_trace","context_trace"}
REQUIRED={"claim","number","assumption","declaration","obligation","proposed_action"}
ROLE_TYPES={"claim":{"verified_memory_span","observed_local_native_record","world_source_claim","world_product_terms","world_custody_record","world_owner_statement"},
            "number":{"verified_memory_span","observed_local_native_record","world_reported_number","world_custody_record","world_owner_statement","world_case_request"},
            "assumption":{"fixture_assumption","world_assumption","world_product_terms"},"declaration":{"fixture_user_declaration","world_user_declaration","world_owner_statement"},
            "obligation":{"fixture_obligation","world_obligation","world_owner_statement"},"proposed_action":{"fixture_proposal","world_proposal","world_case_request"},
            "tool_trace":{"tool_result"},"context_trace":{"context_trace"}}
NONTRACE_ROLES=set.union(*(v for k,v in ROLE_TYPES.items() if k not in TRACES))
def wire(x):return json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(",",":"),allow_nan=False).encode()
def sha(b):return hashlib.sha256(b).hexdigest()
def need(c,s):
    if not c:raise ValueError(s)
def tok(x):return isinstance(x,str) and re.fullmatch(r"[a-zA-Z0-9._:/-]{1,100}",x) is not None
def num(x):return type(x) is int and 0<=x<2**53
def nid(scope,key,rev):return "n:"+sha(wire([V,scope,key,rev]))[:24]
def words(s):return set(re.findall('[a-z0-9]+',s.lower()))
def pairs(p):
    d=dict(p);need(len(d)==len(p),"duplicate_key");return d
def parse(b):return json.loads(b,object_pairs_hook=pairs)
def serialize_packet(x):return wire(x)
class Gap(Exception):
    def __init__(self,reason,key):self.reason,self.key=reason,key
class Graph:
    def __init__(self,data):
        need(data["schema"]==V and len(data["nodes"])<=20000 and len(data["sources"])<=10000 and len(data["tasks"])<=256,"unsupported_graph")
        self.d=data;self.sources={};self.nodes={};self.tasks={}
        for s in data["sources"]:
            need(tok(s["id"]) and tok(s["scope"]) and type(s["body"]) is str and len(s["body"].encode())<=256000,"invalid_source")
            id=(s["scope"],s["id"]);need(id not in self.sources and sha(s["body"].encode())==s["sha256"],"source_integrity");self.sources[id]=s
        seen=set()
        for n in data["nodes"]:
            need(n["kind"] in KINDS and all(tok(n[k]) for k in ("scope","key","revision")) and
                 n["id"]==nid(n["scope"],n["key"],n["revision"]) and n["id"] not in seen,"invalid_node_identity")
            need(all(num(n[k]) for k in ("valid_from","known_from")) and all(n[k] is None or num(n[k]) and n[k]>n[b] for k,b in (("valid_until","valid_from"),("known_until","known_from"))),"invalid_interval")
            need(isinstance(n["deps"],list) and len(n["deps"])<=32 and all(tok(k) for k in n["deps"]) and len(set(n["deps"]))==len(n["deps"]),"invalid_dependencies")
            need(n["kind"]=="source_span" or tok(n.get("value_from")) and n["value_from"] in n["deps"],"value_without_pointer")
            seen.add(n["id"]);self.nodes.setdefault((n["scope"],n["key"]),[]).append(n)
        for t in data["tasks"]:
            k=(t["scope"],t["action"]);need(all(tok(v) for v in k) and k not in self.tasks,"invalid_task")
            need(set(t["mandatory"])==REQUIRED and all(isinstance(v,list) and 0<len(v)<=16 and all(tok(x) for x in v) for v in t["mandatory"].values()) and
                 t["action"] in t["mandatory"]["proposed_action"],"invalid_task_manifest")
            need(tok(t.get("id")),"invalid_task_id");self.tasks[k]=t
    def at(self,scope,key,valid,known):
        found=[n for n in self.nodes.get((scope,key),[]) if n["valid_from"]<=valid and (n["valid_until"] is None or valid<n["valid_until"]) and
               n["known_from"]<=known and (n["known_until"] is None or known<n["known_until"])]
        if len(found)!=1:raise Gap("missing_at_cut" if not found else "ambiguous_at_cut",key)
        return found[0]
    def literal(self,n):
        ref=n["span"];s=self.sources.get((n["scope"],ref["source"]))
        if not s:raise Gap("missing_source",n["key"])
        if s["sha256"]!=ref["source_sha256"] or not num(ref["lo"]) or not num(ref["hi"]) or not 0<=ref["lo"]<ref["hi"]<=len(s["body"].encode()):raise Gap("span_mismatch",n["key"])
        raw=s["body"].encode()[ref["lo"]:ref["hi"]]
        if len(raw)>3072 or sha(raw)!=ref["span_sha256"]:raise Gap("span_mismatch",n["key"])
        try:v=raw.decode()
        except UnicodeDecodeError:raise Gap("split_utf8",n["key"])
        return v
    def compile(self,scope,action,valid,known,query,max_bytes=7500,k=4):
        need(tok(scope) and tok(action) and num(valid) and num(known) and type(max_bytes) is int and 512<=max_bytes<=1048576 and type(k) is int and 1<=k<=25 and isinstance(query,str) and len(query)<=1000,"invalid_query")
        task=self.tasks.get((scope,action));qs=words(query);ranks=[]
        base={"schema":V,"scope":scope,"action":action,"valid_at":valid,"known_cut":known,"execution_authority":False}
        for (sc,key),versions in self.nodes.items():
            if scope!=sc:continue
            try:n=self.at(scope,key,valid,known)
            except Gap:continue
            # Ranking sees keys/tags only. Text generation or a tool result cannot create a mandatory fact.
            score=len(qs & words(n["key"]+" "+" ".join(n.get("tags",[]))))
            if score:ranks.append({"id":n["id"],"key":key,"kind":n["kind"],"score":score})
        ranks.sort(key=lambda a:(-a["score"],a["key"]));short=ranks[:k]
        def gap(reason,key,required_bytes=None):
            d={**base,"status":"EVIDENCE_GAP","reason":reason,"blocked_key":key,"usable_for_review":False}
            if required_bytes is not None:d["min_required_packet_bytes"]=required_bytes
            need(len(wire(d))<=max_bytes,"gap_budget_too_small")
            return {"candidates":short,"packet":d,"packet_bytes":len(wire(d)),"packet_sha256":sha(wire(d))}
        if not task:return gap("unknown_enrolled_action",action)
        # An explicit fixture coverage bound never establishes real-world completeness.
        if not (task["known_range"][0]<=known<=task["known_range"][1] and task["valid_range"][0]<=valid<=task["valid_range"][1]):return gap("outside_enrolled_coverage",action)
        def make(nodes,key,visiting,with_trace=False):
            node=self.at(scope,key,valid,known)
            if node["id"] in nodes:return
            if key in visiting:raise Gap("dependency_cycle",key)
            if len(visiting)>=28 or len(nodes)>=256:raise Gap("closure_resource_limit",key)
            if not with_trace and node["kind"] in TRACES:raise Gap("untrusted_trace_on_mandatory_path",key)
            for child in node["deps"]:make(nodes,child,visiting|{key},with_trace)
            times=[node["valid_from"],node["valid_until"],node["known_from"],None]  # never leak the future correction that will end this observation
            out={"id":node["id"],"key":key,"rev":node["revision"],"kind":node["kind"],"v_k_intervals":times,
                 "deps":[self.at(scope,c,valid,known)["id"] for c in node["deps"]]}
            if node["kind"]=="source_span":
                s=self.sources.get((scope,node["span"]["source"]))
                if not s:raise Gap("missing_source",key)
                if not with_trace and s["role"] not in NONTRACE_ROLES:raise Gap("untrusted_source_on_mandatory_path",key)
                out.update(literal=self.literal(node),source=[s["id"],s["sha256"],node["span"]["lo"],node["span"]["hi"],node["span"]["span_sha256"]],source_role=s["role"])
            else:
                leaf=self.at(scope,node["value_from"],valid,known)
                if leaf["kind"]!="source_span":raise Gap("nonliteral_value",key)
                source=self.sources.get((scope,leaf["span"]["source"]))
                if not source or source["role"] not in ROLE_TYPES[node["kind"]]:raise Gap("source_role_type_mismatch",key)
                val=self.literal(leaf)
                if node["kind"]=="number":
                    if not re.fullmatch(r"0|[1-9][0-9]{0,14}",val):raise Gap("unsupported_numeric_literal",key)
                    out["value"]=int(val);out["unit"]=node.get("unit","unspecified")
                # For text, materialize each literal once; returned node references exact selected span.
                out["value_span_id"]=leaf["id"]
                if node["kind"] in TRACES:out["untrusted"]=True
            nodes[node["id"]]=out
        neednodes={}
        try:
            for kind,keys in task["mandatory"].items():
                for key in keys:
                    if self.at(scope,key,valid,known)["kind"]!=kind:raise Gap("mandatory_type_mismatch",key)
                    make(neednodes,key,set())
        except Gap as e:return gap(e.reason,e.key)
        required_ids=list(neednodes)
        # Trace captures are a DISTINCT untrusted/effect-free section, never a source of a mandatory claim.
        def packet(traces):
            return {**base,"status":"CONTEXT_READY","usable_for_review":True,"basis":"enrolled_fixture_only","interval_order":["valid_from","valid_until","known_from","known_until"],
                    "mandatory_nodes":list(neednodes.values()),"untrusted_context":list(traces.values())}
        out=packet({});length=len(wire(out))
        if length>max_bytes:return gap("mandatory_closure_over_budget",action,length)
        traces={}
        for c in short:
            if c["kind"] not in TRACES:continue
            attempt=dict(traces)
            try:make(attempt,c["key"],set(),True)
            except Gap:continue
            # Optional trace entries are always disjoint entries; no required branch omission.
            attempt={key:v for key,v in attempt.items() if key not in neednodes}
            if len(wire(packet(attempt)))<=max_bytes:traces=attempt
        out=packet(traces)
        return {"candidates":short,"packet":out,"packet_bytes":len(wire(out)),"packet_sha256":sha(wire(out)),"mandatory_nodes":len(required_ids)}
