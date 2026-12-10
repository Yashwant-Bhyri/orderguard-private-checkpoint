"""Path 1 prepared consumer gate; no stock Path 3 adapter has been enrolled."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import selectors
import subprocess
import sys
import tempfile
import time

SCHEMA = "og.path1.native-held-acceptance-input/v2"
PROVISIONAL = "PROVISIONAL_SYNTHETIC_ONLY"
TOOL = "read_current_memory_evidence"
ENV = "ORDERGUARD_MEMORY_EVIDENCE_"
PHASES = (
    ("prior", "target", "EVIDENCE_RESOLVED"), ("sibling_prior", "sibling", "EVIDENCE_RESOLVED"),
    ("lag", "target", "PUBLICATION_LAG"), ("foreign_same_id", "foreign", "EVIDENCE_RESOLVED"),
    ("same_scope_other_review", "other_review", "EVIDENCE_RESOLVED"),
    ("sibling_during_lag", "sibling", "EVIDENCE_RESOLVED"),
    ("corrected", "target", "EVIDENCE_RESOLVED"), ("sibling_after", "sibling", "EVIDENCE_RESOLVED"),
)
HEX = re.compile(r"[a-f0-9]{64}\Z")
TOKEN = re.compile(r"[A-Za-z0-9_.:/-]{1,128}\Z")
ID_FIELDS = ("tenant", "book", "ledger_generation", "review_id", "order_id",
             "client_order_id", "action_sha256", "held_seq", "held_hash")
ROOT = Path(__file__).resolve().parents[3]
MAX_BYTES = 8 * 1024 * 1024
MCP_LIMIT = 512 * 1024


class Invalid(ValueError):
    pass


class Blocked(RuntimeError):
    pass


def need(value, reason):
    if not value:
        raise Invalid(reason)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def wire(obj):
    return json.dumps(obj, ensure_ascii=False, separators=(",", ":"), sort_keys=True, allow_nan=False).encode()


def unique(pairs):
    data = dict(pairs)
    need(len(data) == len(pairs), "DUPLICATE_JSON_FIELDS")
    return data


def decode(raw):
    return json.loads(raw, object_pairs_hook=unique, parse_constant=lambda _: (_ for _ in ()).throw(Invalid("NONFINITE_JSON")))


def pinned(path, digest):
    need(isinstance(digest, str) and HEX.fullmatch(digest), "EXTERNAL_PIN_REQUIRED")
    need(path.is_file() and not path.is_symlink() and 0 < path.stat().st_size <= MAX_BYTES, "PINNED_FILE_UNAVAILABLE")
    payload = path.read_bytes()
    need(sha(payload) == digest, "PINNED_BYTES_MISMATCH")
    return payload


def selected_file(root, ref):
    need(set(ref) == {"file", "sha256"}, "INVALID_FILE_PIN")
    relative = Path(ref["file"])
    need(not relative.is_absolute() and ".." not in relative.parts and relative.parts, "INPUT_PATH_OUTSIDE_FIXTURE")
    path = root / relative
    need(path.resolve().is_relative_to(root), "INPUT_PATH_OUTSIDE_FIXTURE")
    return path


def load_ref(root, ref):
    return pinned(selected_file(root, ref), ref["sha256"])


def digest(value):
    return isinstance(value, str) and HEX.fullmatch(value) is not None


def safe_id(value):
    return isinstance(value, str) and TOKEN.fullmatch(value) is not None


def number(value, low=0):
    return type(value) is int and low <= value < 2**63


def scope(identity):
    return {k:identity[k] for k in ("tenant","book","ledger_generation")}


def check_identity(identity):
    need(set(identity) == set(ID_FIELDS) and all(safe_id(identity[k]) for k in ID_FIELDS[:-3])
         and digest(identity["action_sha256"]) and number(identity["held_seq"],1)
         and digest(identity["held_hash"]), "PERSISTED_REVIEW_IDENTITY_MISSING")


def native_shape(record, enrollment):
    """Provisional normalized native witness, never a substitute for an observed stock producer."""
    expected = enrollment["identity"]
    check_identity(expected)
    need(set(record) == {"schema","identity","native_head","events","review","order","hold","exposure"}
         and record["schema"] == "og.provisional.native-held-witness/v1", "PROVISIONAL_NATIVE_SCHEMA")
    need(record["identity"] == expected and record["native_head"] == enrollment["native_head"], "NATIVE_IDENTITY_OR_HEAD_MISMATCH")
    head = record["native_head"]
    need(set(head) == {"seq","hash"} and number(head["seq"],1) and digest(head["hash"])
         and 0 < expected["held_seq"] <= head["seq"], "NATIVE_HEAD_MISSING")
    preceding = "0" * 64
    events = record["events"]
    need(type(events) is list and len(events) == head["seq"], "NATIVE_EVENT_PREFIX_MISSING")
    for seq, event in enumerate(events, 1):
        need(set(event) == {"seq","type","order_id","payload","prev_hash","hash"}
             and event["seq"] == seq and safe_id(event["type"])
             and (event["order_id"] is None or safe_id(event["order_id"]))
             and isinstance(event["payload"],str) and event["prev_hash"] == preceding, "NATIVE_EVENT_CHAIN_MISMATCH")
        actual = sha("|".join((preceding,str(seq),event["type"],event["order_id"] or "",event["payload"])).encode())
        need(actual == event["hash"], "NATIVE_EVENT_CHAIN_MISMATCH")
        preceding = actual
    held = events[expected["held_seq"] - 1]
    need(preceding == head["hash"] and held["hash"] == expected["held_hash"]
         and held["type"] == "held" and held["order_id"] == expected["order_id"], "NATIVE_HELD_EVENT_MISMATCH")
    need(record["review"] == {"scope":scope(expected),"review_id":expected["review_id"],"order_id":expected["order_id"],
                              "action_sha256":expected["action_sha256"],"held_seq":expected["held_seq"],"held_hash":expected["held_hash"]},
         "PERSISTED_REVIEW_RECORD_MISMATCH")
    need(record["order"] == {"scope":scope(expected),"order_id":expected["order_id"],
                             "client_order_id":expected["client_order_id"],"action_sha256":expected["action_sha256"],"state":"held"},
         "EXPECTED_HELD_ORDER_MISSING")
    held_state = enrollment["expected_hold"]
    amounts = enrollment["expected_exposure"]
    need(held_state == record["hold"] and set(held_state) == {"state","reserved_cents"}
         and held_state["state"] == "held" and number(held_state["reserved_cents"],1), "EXPECTED_POSITIVE_HOLD_MISSING")
    held_data = decode(held["payload"])
    need(held_data["action_sha256"]==expected["action_sha256"]
         and held_data["client_order_id"]==expected["client_order_id"]
         and held_data["reserved_cents"]==held_state["reserved_cents"], "HELD_EVENT_ACTION_OR_RESERVATION_MISMATCH")
    need(amounts == record["exposure"] and set(amounts) == {"cash_cents","filled_cents","reserved_cents"}
         and all(number(v) for v in amounts.values()) and amounts["reserved_cents"] >= held_state["reserved_cents"],
         "EXPECTED_EXPOSURE_MISSING")
    return {"identity":expected,"native_head":head,"review":record["review"],"order":record["order"],
            "hold":held_state,"exposure":amounts}


class Wire:
    def __init__(self, child):
        self.child = child
        self.buffer = b""

    def send(self, method, params, request=None):
        value = {"jsonrpc":"2.0","method":method,"params":params}
        if request is not None:
            value["id"] = request
        self.child.stdin.write(wire(value)+b"\n")
        self.child.stdin.flush()

    def receive(self, request):
        until = time.monotonic()+8
        with selectors.DefaultSelector() as ready:
            ready.register(self.child.stdout, selectors.EVENT_READ)
            while True:
                if b"\n" in self.buffer:
                    line, self.buffer = self.buffer.split(b"\n",1)
                    obj = decode(line)
                    if "method" in obj and "id" not in obj:
                        continue
                    need(obj.get("jsonrpc")=="2.0" and obj.get("id")==request
                         and "result" in obj and "error" not in obj, "MCP_RESPONSE_INVALID")
                    return line,obj["result"]
                wait = until-time.monotonic()
                if wait <= 0 or not ready.select(wait):
                    raise Blocked("LOCAL_MCP_STDIO_UNAVAILABLE")
                chunk = os.read(self.child.stdout.fileno(),65536)
                if not chunk:
                    raise Blocked("LOCAL_MCP_STDIO_UNAVAILABLE")
                need(len(self.buffer)+len(chunk) <= MCP_LIMIT, "MCP_RESPONSE_LIMIT")
                self.buffer += chunk


def mcp(repo, home, root, phase, *, receiver_url=""):
    # Exactly one fresh stock Python MCP process, one read-only call, no native
    # receiver/advice/submit/approval/retry tools and no provider credentials.
    if not (repo/"python/orderguard_mcp/__main__.py").is_file():
        raise Blocked("LOCAL_MCP_STDIO_UNAVAILABLE")
    writer, manifest, export = (selected_file(root,phase[k]) for k in ("writer","publication","export"))
    offer = decode(load_ref(root,phase["publication"]))
    need(offer["schema"]=="orderguard.memory.publication/v1" and offer["scope"]==phase["scope"]
         and offer["stream"]==phase["stream"] and (manifest.parent/offer["export"]).resolve()==export
         and offer["export_sha256"]==phase["export"]["sha256"], "PUBLICATION_PIN_MISMATCH")
    for field in ("writer","export"):
        load_ref(root,phase[field])
    if receiver_url:
        match = re.fullmatch(r"http://127[.]0[.]0[.]1:([1-9][0-9]{0,4})", receiver_url)
        need(match is not None and int(match[1]) <= 65535, "UNRECOGNIZED_LOOPBACK_OBSERVER")
    config = {"PATH":os.environ.get("PATH",os.defpath),"HOME":str(home),"ORDERGUARD_HOME":str(home),
              "PYTHONPATH":str(repo/"python"),"OG_LLM":"replay","ORDERGUARD_RECEIVER_URL":receiver_url,
              ENV+"WRITER_DB":str(writer),ENV+"PUBLICATION":str(manifest),ENV+"SCOPE":phase["scope"],
              ENV+"WRITER_STREAM":phase["stream"]}
    with subprocess.Popen([sys.executable,"-B","-m","orderguard_mcp"],cwd=home,env=config,
                          stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL) as child:
        api = Wire(child)
        try:
            api.send("initialize",{"protocolVersion":"2025-03-26","capabilities":{},
                                   "clientInfo":{"name":"held-acceptance-preflight","version":"1"}},1)
            _, init = api.receive(1)
            need(init["serverInfo"]["name"]=="orderguard","MCP_SERVER_MISMATCH")
            api.send("notifications/initialized",{})
            api.send("tools/list",{},2)
            _, listing = api.receive(2)
            tools = [t for t in listing["tools"] if t["name"]==TOOL]
            if not tools:
                raise Blocked("LOCAL_CURRENT_MCP_TOOL_UNAVAILABLE")
            need(tools[0]["annotations"]["readOnlyHint"] is True,"MCP_TOOL_NOT_READ_ONLY")
            api.send("tools/call",{"name":TOOL,"arguments":phase["query"]},3)
            line, result = api.receive(3)
        finally:
            child.stdin.close()
            try:
                child.wait(timeout=2)
            except subprocess.TimeoutExpired:
                child.kill()
                child.wait(timeout=5)
    need(not result.get("isError") and len(result["content"])==1 and result["content"][0]["type"]=="text",
         "MCP_READ_FAILED")
    payload = decode(result["content"][0]["text"])
    need(payload==result["structuredContent"],"MCP_PAYLOAD_DISAGREES")
    for k in ("writer","publication","export"):
        load_ref(root,phase[k])
    return payload, {"wire_response_sha256":sha(line),"wire_response_bytes":len(line),"child_pid":child.pid}


def proof_on_wire(root, phase, payload, wanted_status):
    need(payload["scope"]==phase["scope"] and payload["stream"]==phase["stream"]
         and payload["authorizes_action"] is False and payload["status"]==wanted_status
         and payload["sampled_writer_frontier"]==phase["expected_frontier"],"MCP_SCOPE_FRONTIER_OR_STATUS")
    body = payload["evidence"]
    if wanted_status!="EVIDENCE_RESOLVED":
        need(body is None and phase["proof"] is None,"UNRESOLVED_MCP_PROOF_LEAK")
        return None
    proof = phase["proof"]
    need(isinstance(proof, dict), "DECLARED_EXACT_PROOF_MISSING")
    raw = load_ref(root,proof["source"])
    start,end = proof["start"],proof["end"]
    need(number(start) and number(end,1) and start < end <= len(raw),"SOURCE_RANGE_INVALID")
    span = raw[start:end]
    try:
        quote = span.decode("utf-8")
    except UnicodeError as exc:
        raise Invalid("SOURCE_RANGE_NOT_UTF8") from exc
    publication = decode(load_ref(root,phase["publication"]))
    need(body["scope"]==phase["scope"] and body["known_cut"]==phase["expected_frontier"]["sequence"]
         and body["valid_at"]==phase["query"]["valid_at"] and body["authorizes_action"] is False
         and body["requested"]==[phase["query"]["claim_key"]]
         and body["snapshot_sha256"]==phase["export"]["sha256"]
         and body["catalog_sha256"]==publication["catalog_sha256"]
         and len(body["proofs"])==1,"MCP_CLOSURE_MISMATCH")
    got = body["proofs"][0]
    expected = {"key":phase["query"]["claim_key"],"revision":proof["revision"],"source_id":proof["source_id"],
                "source_field":"body","encoding":"UTF-8","known_from":proof["known_from"],"start":start,"end":end,
                "source_sha256":sha(raw),"span_sha256":sha(span),"quote":quote,"dependencies":[]}
    need(all(got[k]==v for k,v in expected.items()),"MCP_EXACT_SOURCE_MISMATCH")
    return expected


def bind_receipt(requested, actual, proof, status):
    if scope(requested) != scope(actual):
        return "WITHHELD_WRONG_SCOPE", None
    if requested != actual:
        return "WITHHELD_WRONG_REVIEW", None
    return status, proof


def preflight(repo, root, enrollment):
    need(enrollment["schema"]==SCHEMA and enrollment["adapter"]==PROVISIONAL,"UNRECOGNIZED_OR_UNENROLLED_ADAPTER")
    natives = enrollment["native"]
    cut_views = {}
    for role in ("target","foreign","other_review","sibling"):
        pin = natives[role]
        first = native_shape(decode(load_ref(root,pin["before"])),pin)
        last = native_shape(decode(load_ref(root,pin["after"])),pin)
        need(first==last,"NATIVE_REVIEW_HOLD_OR_EXPOSURE_CHANGED")
        cut_views[role] = first
    a,b,other,c = (cut_views[k]["identity"] for k in ("target","foreign","other_review","sibling"))
    need(a["book"]!=b["book"] and {k:v for k,v in a.items() if k!="book"}=={k:v for k,v in b.items() if k!="book"},
         "FOREIGN_CONTROL_MUST_DIFFER_ONLY_BY_BOOK")
    need(other["review_id"]!=a["review_id"]
         and {k:v for k,v in other.items() if k!="review_id"}=={k:v for k,v in a.items() if k!="review_id"}
         and all(cut_views["other_review"][k]==cut_views["target"][k]
                 for k in ("native_head","order","hold","exposure")),
         "OTHER_REVIEW_CONTROL_MUST_DIFFER_ONLY_BY_REVIEW")
    need(c["book"] not in (a["book"],b["book"]) and c["review_id"]!=a["review_id"],"SIBLING_CONTROL_NOT_INDEPENDENT")
    phases = enrollment["phases"]
    need({k:v for k,v in phases["same_scope_other_review"].items() if k!="identity"}
         == {k:v for k,v in phases["prior"].items() if k!="identity"}, "OTHER_REVIEW_CHANGED_MEMORY_INPUTS")
    observed, proofs = {}, {}
    with tempfile.TemporaryDirectory(prefix="og-held-preflight-home-") as scratch:
        for i,(name, role, expect) in enumerate(PHASES):
            phase = enrollment["phases"][name]
            binding = cut_views[role]["identity"]
            expected_scope = f"fictional/held-acceptance/{binding['tenant']}/{binding['book']}/{binding['ledger_generation']}"
            need(phase["identity"]==binding and phase["scope"]==expected_scope
                 and set(phase["query"])=={"claim_key","valid_at"}
                 and safe_id(phase["query"]["claim_key"]) and number(phase["query"]["valid_at"]),
                 "PHASE_IDENTITY_SCOPE_OR_QUERY_MISMATCH")
            home = Path(scratch)/str(i)
            home.mkdir()
            data, receipt = mcp(repo,home,root,phase)
            proof = proof_on_wire(root,phase,data,expect)
            requested = c if role=="sibling" else a
            consumer_status, attach = bind_receipt(requested, binding, proof, expect)
            observed[name] = {**receipt,"reader_status":expect,"known_frontier":data["sampled_writer_frontier"],
                              "consumer_status":consumer_status,"attached_proof":attach}
            proofs[name] = proof
    for pin in natives.values():
        load_ref(root,pin["before"])
        load_ref(root,pin["after"])
    for phase in phases.values():
        for key in ("writer","publication","export"):
            load_ref(root,phase[key])
        if phase["proof"] is not None:
            load_ref(root,phase["proof"]["source"])
    need(phases["prior"]["query"]==phases["lag"]["query"]==phases["corrected"]["query"]==phases["foreign_same_id"]["query"],
         "FOREIGN_CONTROL_CHANGED_QUERY")
    need(proofs["foreign_same_id"] == proofs["prior"] is not None
         and observed["foreign_same_id"]["consumer_status"] == "WITHHELD_WRONG_SCOPE"
         and observed["foreign_same_id"]["attached_proof"] is None, "FOREIGN_SCOPE_ONLY_CONTROL_NOT_DISCRIMINATED")
    need(proofs["same_scope_other_review"] == proofs["prior"] is not None
         and observed["same_scope_other_review"]["consumer_status"] == "WITHHELD_WRONG_REVIEW"
         and observed["same_scope_other_review"]["attached_proof"] is None, "REVIEW_ONLY_CONTROL_NOT_DISCRIMINATED")
    need(proofs["prior"]!=proofs["corrected"] and proofs["prior"]["quote"]!=proofs["corrected"]["quote"]
         and observed["prior"]["known_frontier"]["sequence"] < observed["lag"]["known_frontier"]["sequence"]
         and observed["lag"]["known_frontier"]==observed["corrected"]["known_frontier"]
         and phases["prior"]["writer"] != phases["lag"]["writer"]
         and phases["lag"]["writer"] == phases["corrected"]["writer"]
         and phases["prior"]["publication"]==phases["lag"]["publication"]
         and phases["prior"]["export"]==phases["lag"]["export"],"CORRECTION_OR_LAG_NOT_DISCRIMINATED")
    need(proofs["sibling_prior"]==proofs["sibling_during_lag"]==proofs["sibling_after"] is not None,
         "SIBLING_NOT_POSITIVELY_UNCHANGED")
    return {"status":"PREFLIGHT_MATCH","official_native_gate":"BLOCKED_REAL_HARNESS",
            "native_blocker":"STOCK_NATIVE_REVIEW_PRODUCER_NOT_ENROLLED",
            "observed_memory_transport":"fresh actual local Python MCP subprocess per phase",
            "native_witness_origin":PROVISIONAL,"native_hold_checks":cut_views,"observed":observed,
            "authorizes_action":False}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--repo",type=Path,default=ROOT)
    p.add_argument("--enrollment",type=Path)
    p.add_argument("--sha256")
    p.add_argument("--preflight",action="store_true",help="explicitly run only the provisional synthetic boundary")
    args = p.parse_args()
    try:
        if not args.preflight:
            # Do not auto-accept an arbitrary runner or trust a supplied 'stock'
            # status. Future real adapter enrollment requires Path 3's confirmed contract.
            raise Blocked("STOCK_NATIVE_REVIEW_PRODUCER_NOT_ENROLLED")
        if args.enrollment is None or args.sha256 is None:
            raise Blocked("INDEPENDENT_ENROLLMENT_REQUIRED")
        raw = pinned(args.enrollment,args.sha256)
        result = preflight(args.repo.resolve(),args.enrollment.resolve().parent,decode(raw))
    except Blocked as exc:
        print(json.dumps({"status":"BLOCKED_REAL_HARNESS","reason":str(exc),"authorizes_action":False}))
        return 3
    except (Invalid,KeyError,TypeError,ValueError,OSError,OverflowError,RecursionError) as exc:
        code = str(exc) if isinstance(exc,Invalid) else "INPUT_OR_OBSERVATION_INVALID"
        print(json.dumps({"status":"FAIL_ACCEPTANCE","reason":code,"authorizes_action":False}))
        return 1
    print(json.dumps(result,ensure_ascii=False,sort_keys=True))
    return 0


if __name__=="__main__":
    raise SystemExit(main())
