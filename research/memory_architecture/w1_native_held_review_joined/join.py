"""Offline retained-stock held-review consumer and fenced fresh MCP observer."""
import argparse
from contextlib import closing
import importlib.util
import json
import os
from pathlib import Path
import shutil
import sqlite3
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PRE = HERE.parent / "w1_native_held_review_acceptance"
sys.path[:0] = [str(PRE), str(ROOT/"python")]
import accept as pre
import synthetic_fixture as source

PATH1 = "ea804ac0ccd44b7a68d310d520cf8448b57b79a1"
BINDING = "21d4a4b8c9bc19f294b75f60be10edc6df1f22d0"
STOCK = "27c66b030ecaab80948161d2283b668b94d9fedd"
BINDING_FILE = "research/memory_architecture/w1_native_held_review_acceptance/stock_binding.py"
SCHEMA = "og.path1.retained-stock-held-join/v1"
FENCE_PROBE = """import errno, socket
for fam in (socket.AF_INET, socket.AF_INET6, socket.AF_UNIX):
    try: socket.socket(fam)
    except OSError as e: assert e.errno == errno.EPERM
    else: raise RuntimeError("socket creation escaped")
a,b=socket.socketpair(); a.send(b"ok"); assert b.recv(2)==b"ok"; a.close(); b.close()
print("OFFLINE_KERNEL_FENCE_OK")
"""


def minimal_env(home, python_root=None):
    env = {"HOME":str(home),"PATH":os.defpath,"TMPDIR":str(home),"ORDERGUARD_DISABLE_LOCAL_ENV":"1",
           "OG_LLM":"replay","ORDERGUARD_RECEIVER_URL":""}
    if python_root is not None:
        env["PYTHONPATH"] = str(python_root)
    return env


def offline(fence, args, home, env):
    try:
        return subprocess.run([str(fence),*map(str,args)],cwd=home,env=env,stdin=subprocess.DEVNULL,
                              stdout=subprocess.PIPE,stderr=subprocess.PIPE,close_fds=True,timeout=15,check=False)
    except (OSError, subprocess.TimeoutExpired) as exc:
        raise pre.Blocked("OFFLINE_ENTRY_UNAVAILABLE") from exc


def fence_at(home):
    cc = shutil.which("gcc")
    if cc is None or sys.platform != "linux":
        raise pre.Blocked("KERNEL_OFFLINE_FENCE_UNAVAILABLE")
    path = home/"deny-network"
    build = subprocess.run([cc,"-std=gnu11","-Wall","-Wextra","-Werror","-O2",
                            str(HERE/"deny_network.c"),"-o",str(path)],cwd=home,
                           env=minimal_env(home),stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,
                           stderr=subprocess.PIPE,timeout=15,check=False)
    if build.returncode:
        raise pre.Blocked("KERNEL_OFFLINE_FENCE_UNAVAILABLE")
    verify = offline(path,[sys.executable,"-B","-c",FENCE_PROBE],home,minimal_env(home))
    if verify.returncode != 0 or verify.stdout != b"OFFLINE_KERNEL_FENCE_OK\n":
        raise pre.Blocked("KERNEL_OFFLINE_FENCE_UNVERIFIED")
    return path


def confirm_node_fence(fence, node, home):
    code = ("const s=require('node:net').createServer();"
            "s.on('error',e=>{if(e.code!=='EPERM')process.exitCode=1;else console.log('NODE_FENCE_OK')});"
            "s.on('listening',()=>{s.close();process.exitCode=1});s.listen(0,'127.0.0.1');")
    probe=offline(fence,[node,"-e",code],home,minimal_env(home))
    if probe.returncode!=0 or probe.stdout!=b"NODE_FENCE_OK\n":
        raise pre.Blocked("NODE_OFFLINE_FENCE_UNVERIFIED")


def pin_checkout(repo, sha, *, is_ancestor=False):
    if repo is None or not repo.is_dir():
        raise pre.Blocked("PINNED_CHECKOUT_UNAVAILABLE")
    check = (["merge-base","--is-ancestor",sha,"HEAD"] if is_ancestor else ["rev-parse","HEAD"])
    proc = subprocess.run(["git","-C",str(repo),*check],capture_output=True,check=False,timeout=8)
    if proc.returncode or (not is_ancestor and proc.stdout.decode().strip()!=sha):
        raise pre.Blocked("PINNED_CHECKOUT_MISMATCH")


def clean_blob(repo, commit, file):
    original = subprocess.check_output(["git","-C",str(repo),"show",commit+":"+file],timeout=8)
    pre.need((repo/file).read_bytes()==original,"PINNED_STOCK_OR_ADAPTER_SOURCE_CHANGED")


def stock_adapter(checkout):
    pin_checkout(checkout,BINDING)
    helper = str(Path(BINDING_FILE).with_name("accept.py"))
    for file in (BINDING_FILE,helper):
        clean_blob(checkout,BINDING,file)

    def local_module(name,file):
        spec=importlib.util.spec_from_file_location(name,checkout/file)
        module=importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        return module

    # stock_binding imports just decode/sha from its own accept.py. Temporarily
    # point that import at the exact #5 helper without replacing #2 transport.
    stock_accept=local_module("pinned_path5_accept",helper)
    old=sys.modules["accept"]
    try:
        sys.modules["accept"]=stock_accept
        module=local_module("pinned_path5_stock_binding",BINDING_FILE)
    finally:
        sys.modules["accept"]=old
    return module.adapt_stock_read


def economic_snapshot(orders, day):
    on_day = [r for r in orders if r["day"]==day]
    held = [r for r in on_day if r["status"]=="held"]
    filled = [r for r in on_day if r["status"]=="filled"]
    pre.need(all(pre.number(r["notional_cents"],1) for r in held+filled),"NATIVE_BAD_NOTIONAL")
    reserved = sum(r["notional_cents"] for r in held)
    used_filled = sum(r["notional_cents"] for r in filled)
    return {"day":day,"orders_total":len(orders),"held_orders":len(held),"filled_orders":len(filled),
            "held_cents":reserved,"filled_cents":used_filled,"used_cents":reserved+used_filled}


def native_readback(base, pin):
    """Another reader, independent of native stdout and #5: exact raw ledger + ledger economics."""
    path = pre.selected_file(base,pin["ledger"])
    raw = pre.load_ref(base,pin["ledger"])
    pre.need(not any(Path(str(path)+suffix).exists() for suffix in ("-wal","-shm","-journal",".lock")),
             "NATIVE_LEDGER_NOT_CLOSED")
    expected=pin["expected_identity"]
    scope=pre.decode(pre.load_ref(base,pin["scope"]))
    pre.need(scope==expected["scope"],"NATIVE_SCOPE_FILE_NOT_ENROLLED")
    with closing(sqlite3.connect(path.as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        db.row_factory=sqlite3.Row
        db.execute("PRAGMA query_only=ON")
        db.execute("PRAGMA trusted_schema=OFF")
        meta=dict(db.execute("SELECT k,v FROM meta").fetchall())
        orders=[dict(r) for r in db.execute("SELECT * FROM orders ORDER BY seq")]
        events=[dict(r) for r in db.execute("SELECT * FROM events ORDER BY seq")]
    pre.need(meta["schema"]=="2" and meta["paper_held_review_v1"]=="enabled"
             and pre.decode(meta["paper_execution_source_v1"])==scope,"NATIVE_RAW_SCOPE_MISMATCH")
    previous="0"*64
    for i,event in enumerate(events,1):
        recomputed=pre.sha("|".join((previous,str(i),event["type"],event["order_id"] or "",event["payload"])).encode())
        pre.need(event["seq"]==i and event["prev_hash"]==previous and event["hash"]==recomputed,"NATIVE_RAW_CHAIN_MISMATCH")
        previous=recomputed
    pre.need(events and expected["exactNativeHead"]=={"seq":len(events),"hash":previous},"NATIVE_EXACT_HEAD_NOT_PINNED")
    seq=expected["heldEvent"]["seq"]
    pre.need(pre.number(seq,1) and seq<=len(events),"NATIVE_HELD_EVENT_MISSING")
    event=events[seq-1]
    rows=[o for o in orders if o["order_id"]==expected["orderId"] and o["seq"]==seq]
    pre.need(len(rows)==1 and event["type"]=="held" and event["order_id"]==expected["orderId"]
             and event["hash"]==expected["heldEvent"]["hash"],"NATIVE_HELD_EVENT_MISMATCH")
    held=rows[0]
    envelope=pre.decode(event["payload"])["paperHeldReviewV1"]
    pre.need(held["status"]=="held" and held["fill_price"] is None
             and held["notional_cents"]==pin["expected_held_cents"] and pre.number(held["notional_cents"],1)
             and held["client_order_id"]==expected["clientOrderId"] and held["action_hash"]==expected["actionHash"]
             and envelope["body"]["reviewId"]==expected["reviewId"],"NATIVE_POSITIVE_HELD_ROW_MISSING")
    amounts=economic_snapshot(orders,held["day"])
    pre.need(amounts==pin["expected_economics"] and amounts["held_cents"]>=held["notional_cents"],
             "NATIVE_ECONOMICS_DISTINGUISHER_MISMATCH")
    pre.need(pre.load_ref(base,pin["ledger"])==raw,"NATIVE_FILE_ADVANCED_WHILE_READING")
    return {"held_row":held,"economics":amounts,"exact_native_head":expected["exactNativeHead"],
            "ledger_sha256":pre.sha(raw),"order_rows":len(orders),"native_events":len(events),
            "review_id":expected["reviewId"],"held_signature":envelope["signature"]}


def invoke_stock(fence, home, stock, node, adapter, root, pin, *, review_id=None):
    proof=pin["expected_identity"]
    scope=pre.selected_file(root,pin["scope"])
    ledger=pre.selected_file(root,pin["ledger"])
    public=pre.selected_file(root,pin["source_public"])
    pre.load_ref(root,pin["source_public"])
    head=proof["exactNativeHead"]
    command=[node,stock/"receiver/bridge/ledger-tool.mjs","read-held-review","--ledger",ledger,
             "--review-id",proof["reviewId"] if review_id is None else review_id,
             "--scope",scope,"--source-pub",public,"--expect-head",f"{head['seq']}:{head['hash']}"]
    result=offline(fence,command,home,minimal_env(home))
    if not result.stdout:
        raise pre.Blocked("PINNED_STOCK_READER_UNAVAILABLE")
    # The supervised capture's bytes get hashed before decoding. Expected scope,
    # exact head, persisted ID and action are separate raw ledger/enrollment pins.
    returned=adapter(stdout=result.stdout,exit_code=result.returncode,
                     stdout_sha256=pre.sha(result.stdout),expected_identity=proof)
    pre.load_ref(root,pin["ledger"])
    return returned,pre.decode(result.stdout)


def current_mcp(fence, home, phase, where):
    """Fence every fresh subprocess; wire receipt evidence comes from sequenced actual calls."""
    writer,active,export=(pre.selected_file(where,phase[k]) for k in ("writer","publication","export"))
    for k in ("writer","publication","export"):
        pre.load_ref(where,phase[k])
    env=minimal_env(home,ROOT/"python") | {
        pre.ENV+"WRITER_DB":str(writer),pre.ENV+"PUBLICATION":str(active),
        pre.ENV+"SCOPE":phase["scope"],pre.ENV+"WRITER_STREAM":phase["stream"]}
    with subprocess.Popen([str(fence),sys.executable,"-B","-m","orderguard_mcp"],cwd=home,env=env,
                          stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,close_fds=True) as child:
        rpc=pre.Wire(child)
        try:
            rpc.send("initialize",{"protocolVersion":"2025-03-26","capabilities":{},
                                   "clientInfo":{"name":"offline-held-join","version":"1"}},1)
            _,init=rpc.receive(1)
            pre.need(init["serverInfo"]["name"]=="orderguard","MCP_NOT_STOCK_SERVER")
            rpc.send("notifications/initialized",{})
            rpc.send("tools/list",{},2)
            _,listing=rpc.receive(2)
            tools=[t for t in listing["tools"] if t["name"]==pre.TOOL]
            pre.need(len(tools)==1 and tools[0]["annotations"]["readOnlyHint"] is True,"MCP_CURRENT_READ_MISSING")
            rpc.send("tools/call",{"name":pre.TOOL,"arguments":phase["query"]},3)
            raw,result=rpc.receive(3)
        finally:
            child.stdin.close()
            try:
                child.wait(timeout=2)
            except subprocess.TimeoutExpired:
                child.kill()
                child.wait(timeout=5)
    pre.need(not result.get("isError") and len(result["content"])==1 and result["content"][0]["type"]=="text",
             "MCP_CURRENT_READ_FAILED")
    payload=pre.decode(result["content"][0]["text"])
    pre.need(payload==result["structuredContent"],"MCP_WIRE_DTO_MISMATCH")
    for k in ("writer","publication","export"):
        pre.load_ref(where,phase[k])
    return payload,{"pid":child.pid,"frame_sha256":pre.sha(raw),"frame_bytes":len(raw)}


def admit(expected, actual, call):
    """Reject before a Memory process or context is allocated."""
    if pre.scope(expected)!=pre.scope(actual):
        return {"status":"WITHHELD_WRONG_SCOPE","proof":None}
    if expected!=actual:
        return {"status":"WITHHELD_WRONG_REVIEW","proof":None}
    return call()


def memory_series(fence, workspace, bindings=None):
    where=workspace/"memory"
    where.mkdir()
    canonical=HERE.parent/"w1_canonical_memory_intake"
    frozen=pre.decode(pre.pinned(canonical/"fixture-manifest.json",source.FROZEN_MANIFEST_SHA))
    rows=pre.pinned(canonical/"timeline.jsonl",frozen["sha256"]["timeline.jsonl"])
    raw_rows={r["id"]:r for r in map(pre.decode,rows.splitlines())}
    # Unbound Memory-only diagnostics do not construct or claim a native record.
    def role(name):
        if bindings is None:
            return {"tenant":"T00","book":name,"ledger_generation":"unbound-diagnostic","review_id":"memory-"+name}
        return bindings[name]
    a,c = role("target"),role("sibling")
    def key(binding, marker):
        return "joined-review/"+pre.sha(pre.wire({"binding":binding,"stream":marker}))
    def candidate(book, label, item, phase_key, revision, previous=None):
        event=source.prepare_source(where,book,label,item,phase_key,raw_rows["a/reference/"+("p15" if revision=="r2" else "p25")]["text"],
                                    raw_rows["a/reference/"+("p15" if revision=="r2" else "p25")]["span"],revision,previous)
        event["scope"]="fictional/held-join/"+"/".join(str(item[k]) for k in ("tenant","book","ledger_generation"))
        return event
    first=candidate("target","original",a,key(a,"target"),"r1")
    corrected=candidate("target","correction",a,key(a,"target"),"r2","r1")
    sibling=candidate("sibling","control",c,key(c,"sibling"),"s1")
    mids={}; spawned=[]
    main_writer=where/"main-writer.sqlite"
    side_writer=where/"sibling-writer.sqlite"
    active=where/"active.json"
    t_stream,s_stream="joined/target","joined/sibling-independent"
    def publish(event,stream,generation,sequence,rows,pointer=None):
        pub, export=source.publisher(where,generation,event["scope"],stream,rows,sequence)
        if pointer is not None:
            tmp=where/"active.next"
            tmp.write_bytes(pre.load_ref(where,pub))
            tmp.replace(pointer)
            pub=source.ref(where,pointer)
        return pub,export
    def one(label,event,stream,writer,frontier,pub,export,status):
        phase={"scope":event["scope"],"stream":stream,"writer":source.ref(where,writer),
               "publication":pub,"export":export,"query":{"claim_key":event["key"],"valid_at":source.EFFECTIVE},
               "expected_frontier":frontier,"proof":None if status!="EVIDENCE_RESOLVED" else
               {"source":event["source"],"source_id":event["id"],"revision":event["revision"],
                "start":event["start"],"end":event["end"],"known_from":frontier["sequence"]}}
        home=workspace/label; home.mkdir()
        data, receipt=current_mcp(fence,home,phase,where)
        proof=pre.proof_on_wire(where,phase,data,status)
        spawned.append(label)
        mids[label]={**receipt,"status":status,"frontier":data["sampled_writer_frontier"],"proof":proof}
        return mids[label]
    def attached(label, expected, actual, *args):
        if bindings is None:
            return one(label,*args)
        return admit(expected,actual,lambda: one(label,*args))
    _,head=source.writer(main_writer,first["scope"],t_stream,[first])
    p1,e1=publish(first,t_stream,"generation-one",head,[first],active)
    _,c_head=source.writer(side_writer,sibling["scope"],s_stream,[sibling])
    cp,ce=publish(sibling,s_stream,"sibling-generation",c_head,[sibling])
    attached("prior",a,a,first,t_stream,main_writer,head,p1,e1,"EVIDENCE_RESOLVED")
    attached("sibling_prior",c,c,sibling,s_stream,side_writer,c_head,cp,ce,"EVIDENCE_RESOLVED")
    diagnostic=[]
    if bindings is not None:
        launched=len(spawned)
        for label,alien in (("wrong_book",bindings["foreign"]),("wrong_review",c)):
            diagnostic.append({"probe":label,**admit(a,alien,lambda: (_ for _ in ()).throw(
                pre.Invalid("NEGATIVE_REACHED_MEMORY")))})
        pre.need(len(spawned)==launched and [r["status"] for r in diagnostic]==
                 ["WITHHELD_WRONG_SCOPE","WITHHELD_WRONG_REVIEW"],"WRONG_IDENTITY_NOT_WITHHELD")
    _,head2=source.writer(main_writer,first["scope"],t_stream,[corrected])
    pre.need(source.ref(where,active)==p1,"LAG_POINTER_CHANGED_BEFORE_CORRECTION")
    attached("lag",a,a,corrected,t_stream,main_writer,head2,p1,e1,"PUBLICATION_LAG")
    attached("sibling_lag",c,c,sibling,s_stream,side_writer,c_head,cp,ce,"EVIDENCE_RESOLVED")
    p2,e2=publish(corrected,t_stream,"generation-two",head2,[first,corrected],active)
    attached("corrected",a,a,corrected,t_stream,main_writer,head2,p2,e2,"EVIDENCE_RESOLVED")
    attached("sibling_after",c,c,sibling,s_stream,side_writer,c_head,cp,ce,"EVIDENCE_RESOLVED")
    pre.need(mids["prior"]["proof"]["quote"]=="Parameter FICT-A01 = 25"
             and mids["lag"]["proof"] is None and mids["corrected"]["proof"]["quote"]=="Parameter FICT-A01 = 15"
             and mids["corrected"]["frontier"]==mids["lag"]["frontier"]
             and mids["sibling_prior"]["proof"]==mids["sibling_lag"]["proof"]==mids["sibling_after"]["proof"],
             "MEMORY_TRANSITION_OR_SIBLING_MISMATCH")
    return {"reads":mids,"actual_memory_spawn_labels":spawned,"independent_sibling_stream":True,
            "withheld_identity_controls":diagnostic}


def closed_join(args, workspace, fence):
    if args.handoff is None or args.sha256 is None or not args.handoff.is_file():
        raise pre.Blocked("RETAINED_STOCK_FIXTURE_NOT_ENROLLED")
    if args.stock_checkout is None or args.binding_checkout is None:
        raise pre.Blocked("PINNED_STOCK_AND_BINDING_CHECKOUTS_REQUIRED")
    pin_checkout(args.stock_checkout,STOCK)
    adapter=stock_adapter(args.binding_checkout)
    unchanged = subprocess.run(["git","-C",str(args.stock_checkout),"status","--porcelain","--","receiver"],
                              capture_output=True,check=False,timeout=8)
    pre.need(unchanged.returncode==0 and not unchanged.stdout,"PINNED_STOCK_SOURCE_TREE_CHANGED")
    clean_blob(args.stock_checkout,STOCK,"receiver/bridge/ledger-tool.mjs")
    node=shutil.which("node")
    if node is None or not (args.stock_checkout/"node_modules/tsx").is_dir():
        raise pre.Blocked("PINNED_STOCK_LOCAL_TSX_UNAVAILABLE")
    confirm_node_fence(fence,node,workspace)
    base=args.handoff.resolve().parent
    raw=pre.pinned(args.handoff,args.sha256)
    pack=pre.decode(raw)
    pre.need(pack["schema"]==SCHEMA and pack["stock_commit"]==STOCK and pack["binding_commit"]==BINDING
             and isinstance(pack["producer_fixture_commit"],str) and len(pack["producer_fixture_commit"])==40
             and all(c in "0123456789abcdef" for c in pack["producer_fixture_commit"]),"HANDOFF_REVISION_MISMATCH")
    # An external provenance artifact is retained and pinned but is not a
    # trustworthy runtime pass bit. This offline process does not run Bridge.
    pre.load_ref(base,pack["producer_capture"])
    pins=pack["pins"]
    pre.need(set(pins)=={"target","foreign","sibling"},"NATIVE_REQUIRED_ROLES_MISSING")
    a,f,s=[pins[name]["expected_identity"] for name in ("target","foreign","sibling")]
    pre.need(a["scope"]==s["scope"] and a["scope"]!=f["scope"] and a["orderId"]==f["orderId"]
             and a["actionHash"]==f["actionHash"] and len({o["reviewId"] for o in (a,f,s)})==3
             and a["orderId"]!=s["orderId"] and pins["target"]["ledger"]==pins["sibling"]["ledger"],
             "STOCK_SCOPE_OR_SAME_BOOK_SIBLING_MISSING")
    before={role:native_readback(base,pin) for role,pin in pins.items()}
    normalized={}
    captures={}
    for role,pin in pins.items():
        binding, report=invoke_stock(fence,workspace,args.stock_checkout,node,adapter,base,pin)
        pre.need(binding["status"]=="STOCK_HISTORICAL_BINDING_MATCH"
                 and report["signature"]==before[role]["held_signature"],"STOCK_CAPTURE_NOT_BOUND")
        normalized[role]=binding["binding"]["identity"]
        captures[role]=binding["source_capture_sha256"]
    negative={}
    for label,role,wrong_id in (("target_id_on_foreign","foreign",a["reviewId"]),
                               ("foreign_id_on_target","target",f["reviewId"])):
        refused, body=invoke_stock(fence,workspace,args.stock_checkout,node,adapter,base,pins[role],review_id=wrong_id)
        pre.need(refused["binding"] is None and body=={"status":"unavailable","identity":None,"actionAuthority":False},
                 "STOCK_WRONG_ID_OR_SCOPE_DISCLOSED")
        negative[label]=refused["reason"]
    result=memory_series(fence,workspace,normalized)
    after={role:native_readback(base,pin) for role,pin in pins.items()}
    pre.load_ref(base,pack["producer_capture"])
    pre.need(before==after,"NATIVE_RAW_ORDER_HOLD_OR_ECONOMICS_CHANGED")
    clean={role:{k:v for k,v in state.items() if k!="held_signature"} for role,state in before.items()}
    return {"status":"CLOSED_STOCK_JOIN_OBSERVED","official_native_gate":"BLOCKED_REAL_HARNESS",
            "reason":"COLD_RESTART_SUPERVISOR_PROVENANCE_REQUIRES_INDEPENDENT_REVIEW","retained_handoff_sha256":pre.sha(raw),
            "stock_reader_receipt_sha256":captures,"stock_negative_reads":negative,"native_unchanged":clean,
            "memory":result,"compaction":"NOT_TESTED","authorizes_action":False}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    choice=parser.add_mutually_exclusive_group()
    choice.add_argument("--memory-only",action="store_true")
    choice.add_argument("--check-offline-fence",action="store_true")
    parser.add_argument("--handoff",type=Path); parser.add_argument("--sha256")
    parser.add_argument("--stock-checkout",type=Path)
    parser.add_argument("--binding-checkout",type=Path)
    args=parser.parse_args()
    for label in ("handoff","stock_checkout","binding_checkout"):
        value=getattr(args,label)
        if value is not None:
            setattr(args,label,value.resolve())
    try:
        if not (args.memory_only or args.check_offline_fence or args.handoff):
            raise pre.Blocked("RETAINED_STOCK_FIXTURE_NOT_ENROLLED")
        pin_checkout(ROOT,PATH1,is_ancestor=True)
        trusted=["python","research/memory_architecture/w1_native_held_review_acceptance",
                 "research/memory_architecture/w1_canonical_memory_intake"]
        exact=subprocess.run(["git","-C",str(ROOT),"diff","--quiet",PATH1,"--",*trusted],
                             capture_output=True,check=False,timeout=8)
        pre.need(exact.returncode==0,"PINNED_PATH1_PRODUCT_OR_ORACLE_CHANGED")
        with tempfile.TemporaryDirectory(prefix="og-native-held-joined-offline-") as temp:
            workspace=Path(temp)
            fence=fence_at(workspace)
            if args.check_offline_fence:
                node=shutil.which("node")
                if node is not None:
                    confirm_node_fence(fence,node,workspace)
                report={"status":"OFFLINE_KERNEL_FENCE_OK","node_loopback_bind_denied":node is not None,"receiver_run":False}
            elif args.memory_only:
                report={"status":"MEMORY_ONLY_OBSERVED","official_native_gate":"BLOCKED_REAL_HARNESS",
                        "stock_native_witness":None,"memory":memory_series(fence,workspace),"authorizes_action":False}
            else:
                report=closed_join(args,workspace,fence)
    except pre.Blocked as exc:
        print(json.dumps({"status":"BLOCKED_REAL_HARNESS","reason":str(exc),"authorizes_action":False}))
        return 3
    except (pre.Invalid,KeyError,ValueError,TypeError,OSError,sqlite3.Error,subprocess.SubprocessError) as exc:
        print(json.dumps({"status":"FAIL_ACCEPTANCE","reason":str(exc) if isinstance(exc,pre.Invalid) else "INVALID_PIN_OR_OBSERVATION",
                          "authorizes_action":False}))
        return 1
    print(json.dumps(report,ensure_ascii=False,sort_keys=True))
    return 0


if __name__=="__main__":
    raise SystemExit(main())
