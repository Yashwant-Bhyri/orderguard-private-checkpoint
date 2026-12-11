"""Fresh host-scoped selection and a separately observed fictional recipient."""
from contextlib import closing
import json
from pathlib import Path
import secrets
import shutil
import sqlite3
import sys
import tempfile

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
sys.path[:0]=[str(ROOT/"python"),str(ROOT/"python/tests/memory"),
              str(ROOT/"research/memory_architecture/native_compaction_next_request_v1")]
from probe import BIN, prepare, run, native_rows,SHA
from test_mcp_current_evidence import Fixture, SCOPE, STREAM, OLD, NEW

PIN="4f5979c2dadb06fbff1335335afaaea274e58f92e79aa43cf2ed98618d555422"
TOOL="og_read_current_memory_evidence"


def need(ok,reason):
    if not ok: raise ValueError(reason)


def main():
    need(not sys.flags.optimize and Path("/usr/bin/sandbox-exec").is_file()
         and SHA(BIN.read_bytes())==PIN,"requires pinned no-network Mac host")
    with tempfile.TemporaryDirectory(prefix="og-scoped-receipt-") as t:
        w=Path(t).resolve()
        env=prepare(w)
        data=w/"source";data.mkdir()
        fx=Fixture(data)
        with closing(fx.writer.db):
            return scenario(w,env,fx)


def scenario(w,env,fx):
    for src,dst in (("adapter.mjs","stub.mjs"),("gate.mjs","gate.mjs"),("recipient.py","recipient.py")):
        shutil.copyfile(HERE/src,w/dst)
    cfg=json.loads(env["OPENCODE_CONFIG_CONTENT"])
    permitted={"ORDERGUARD_MEMORY_EVIDENCE_"+k for k in ("WRITER_DB","WRITER_STREAM","PUBLICATION","SCOPE")}
    base={k:v for k,v in fx.environment().items() if not k.startswith("ORDERGUARD_MEMORY_EVIDENCE_") or k in permitted}
    cfg.update(mcp={"og":{"type":"local","enabled":True,"timeout":15000,"environment":base,
                 "command":[sys.executable,"-B","-m","orderguard_mcp"]}},permission={"*":"deny",TOOL:"allow"})
    env.update(OPENCODE_CONFIG_CONTENT=json.dumps(cfg),OG_FIXTURE_PYTHON=sys.executable,OG_FIXTURE_RECIPIENT=str(w/"recipient.py"))
    db=w/"data/opencode/opencode.db"; sid=None;summary={}; seen=set();ids=[]
    def raw():
        with closing(sqlite3.connect(fx.writer_path.as_uri()+"?mode=ro",uri=True)) as c:
            seq,head=c.execute("select n,hash from log order by n desc limit 1").fetchone()
            source,text=c.execute("select id,body from log where kind='synthetic-claim' order by n desc limit 1").fetchone()
        return seq,head,source,text.encode()
    def tape():
        p=w/"receipts"
        return [json.loads(r) for r in p.read_text().splitlines()] if p.exists() else []
    def stage(label, enabled, msg, expected, overrides=None):
        nonlocal sid
        seq,head,source,raw_bytes=raw()
        ticket=dict(id=secrets.token_hex(16),enabled=enabled,scope=SCOPE,stream=STREAM,claim="stored_count",at=12,
                    seq=seq,head=head,source=source,revision=source,digest=SHA(raw_bytes),bytes=len(raw_bytes))
        ticket.update(overrides or {})
        dest=w/(ticket["id"]+".receipt")
        before=tape(); args=[BIN,"run","--model","ogfixture/only","--format","json"]
        args+=(["--session",sid] if sid is not None else ["--title","Fictional scope receipt"])
        meta,out,_=run(args+[msg],dict(env,OG_FIXTURE_TICKET=json.dumps(ticket),OG_FIXTURE_ACK=str(dest)),w,45)
        need(meta["rc"]==0 and not meta["timed_out"] and b"LOCAL-STUB-RESPONDED" in out,"bounded host invocation failed")
        ids.append(meta["pid"]);native_ids,native_messages,parts=native_rows(db)
        need(len(native_ids)==1 and (sid is None or sid==native_ids[0]),"wrong session")
        sid=native_ids[0]
        later=tape();need(later[:len(before)]==before,"older callback receipt changed");callbacks=later[len(before):]
        regular=[r for r in callbacks if r["model"]!="summary"]
        need(raw()==(seq,head,source,raw_bytes),"writer advanced during test step")
        native_calls={v["callID"]:v for _,v in parts if v.get("type")=="tool"}
        delta=set(native_calls)-seen
        need(delta==({ticket["id"]} if enabled else set()),"unexpected MCP invocation count or ID")
        seen.update(delta)
        if enabled:
            part=native_calls[ticket["id"]]
            need(part["tool"]==TOOL and part["state"]["status"]=="completed","stock Memory call did not complete")
        if expected is None:
            need(not dest.exists() and all(x["disposition"]=="UNKNOWN" and x["count"] is None for x in regular),
                 "no matching fresh proof must not produce receipt")
        else:
            rec=json.loads(dest.read_text());acks=[r for r in regular if r["disposition"]=="FIXTURE_RECIPIENT_ACK"]
            need(len(acks)==1 and rec=={"id":ticket["id"],"digest":SHA(raw_bytes),"bytes":len(raw_bytes),"count":expected}
                 and acks[0]["digest"]==rec["digest"] and acks[0]["count"]==expected
                 and ("recipient decoded "+str(expected)).encode() in out,"did not observe exact downstream consumption")
        label_by_id={v["id"]:v for v in regular[-1]["visible"]}
        if enabled:need(ticket["id"] in label_by_id,"new result never crossed provider boundary")
        summary[label]={"new_native_read":enabled,"recognized_recipient_count":expected,
                        "recipient_disposition":"FIXTURE_RECIPIENT_ACK" if expected is not None else "UNKNOWN",
                        "visible_writer_sequences":[x["seq"] for x in regular[-1]["visible"]],
                        "fresh_status":label_by_id[ticket["id"]]["status"] if enabled else None}
        return ticket["id"],list(label_by_id),native_messages,parts
    stage("seed",False,"Review only synthetic evidence.",None)
    original,_,messages,parts=stage("initial",True,"FILLER "+"test "*6800,8)
    need(any(p.get("type")=="compaction" for _,p in parts) and any(d.get("summary") is True and d.get("agent")=="compaction" for _,d in messages),"real compaction missing")
    fx.advance_writer()
    _,visible,_,_=stage("retained_only",False,"Inspect historical context only.",None)
    need(visible==[original],"stale control lacks original tool evidence")
    stage("unpublished_correction",True,"Ask for the current source.",None)
    need(summary["unpublished_correction"]["fresh_status"]=="PUBLICATION_LAG","lag control invalid")
    fx.publish("corrected")
    stage("wrong_requested_scope",True,"Ask for a current lookup.",None,{"scope":"fictional/archive/elsewhere"})
    stage("wrong_requested_effective_tick",True,"Ask for a current lookup.",None,{"at":13})
    _,visible,_,_=stage("corrected",True,"Ask for a current lookup.",7)
    need(original in visible and SHA(OLD.encode())!=SHA(NEW.encode()) and len(set(ids))==7,
         "old and different new evidence were not both real")
    return {"schema":"og.host.independently-scoped-fixture-recipient.v1","stages":summary,"stock_host_processes":len(ids),
            "native_mcp_calls":len(seen),"recipient_receipts":2,"real_model_used":False,"economic_action":False}


if __name__=="__main__":
    print(json.dumps(main(),sort_keys=True,indent=2))
