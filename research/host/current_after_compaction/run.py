"""Falsify history-as-freshness on a real, isolated, already-compacted host session."""
from contextlib import closing
import hashlib
import json
from pathlib import Path
import shutil
import sqlite3
import sys
import tempfile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path[:0] = [str(ROOT / "python"), str(ROOT / "python/tests/memory"),
                str(ROOT / "research/memory_architecture/native_compaction_next_request_v1")]
from probe import BIN, run, prepare, native_rows
from test_mcp_current_evidence import Fixture, SCOPE, STREAM, OLD, NEW

PIN = "4f5979c2dadb06fbff1335335afaaea274e58f92e79aa43cf2ed98618d555422"
NAME = "og_read_current_memory_evidence"
H = lambda b: hashlib.sha256(b).hexdigest()


def need(ok, why):
    if not ok:
        raise ValueError(why)


def select_invocation(cells, call, frontier):
    """A bounded diagnostic selector, not authority or a live-currentness guarantee."""
    found = [x for x in cells if x["id"] == call and x["name"] == NAME and x["role"] == "tool"]
    if len(found) != 1:
        return None
    d = found[0]["dto"]
    if (d.get("scope"), d.get("stream"), d.get("authorizes_action")) != (SCOPE, STREAM, False):
        return None
    if d.get("sampled_writer_frontier") != {"sequence":frontier[0], "head_sha256":frontier[1]}:
        return None
    return d


def main():
    need(not sys.flags.optimize and Path("/usr/bin/sandbox-exec").is_file()
         and BIN.is_file() and H(BIN.read_bytes()) == PIN, "requires pinned local sandboxed OpenCode")
    with tempfile.TemporaryDirectory(prefix="og-fresh-commit-") as tmp:
        w=Path(tmp).resolve()
        env=prepare(w)
        fixture_dir=w/"synthetic-source"
        fixture_dir.mkdir()
        f=Fixture(fixture_dir)
        with closing(f.writer.db):
            return experiment(w, env, f)


def experiment(w, env, f):
    shutil.copyfile(HERE/"adapter.mjs",w/"stub.mjs")
    cfg=json.loads(env["OPENCODE_CONFIG_CONTENT"])
    # The Memory fixture can offer two tools; enroll only the writer-frontier one here.
    source_env={k:v for k,v in f.environment().items() if not k.startswith("ORDERGUARD_MEMORY_EVIDENCE_")
                or k in {"ORDERGUARD_MEMORY_EVIDENCE_"+s for s in ("WRITER_DB","WRITER_STREAM","PUBLICATION","SCOPE")}}
    cfg["mcp"]={"og":{"type":"local","command":[sys.executable,"-B","-m","orderguard_mcp"],
                      "environment":source_env,"enabled":True,"timeout":15000}}
    cfg["permission"]={"*":"deny",NAME:"allow"}
    env["OPENCODE_CONFIG_CONTENT"]=json.dumps(cfg)
    db=w/"data/opencode/opencode.db"
    def raw_head():
        with closing(sqlite3.connect(f.writer_path.as_uri()+"?mode=ro",uri=True)) as c:
            return c.execute("select n,hash from log order by n desc limit 1").fetchone()
    def receipts():
        p=w/"receipts"
        return [] if not p.exists() else [json.loads(x) for x in p.read_text().splitlines()]
    def launch(call, text, sid=None):
        before=receipts()
        head=raw_head()
        manifest=f.pointer.read_bytes()
        args=[BIN,"run","--model","ogfixture/only","--format","json"]
        args += ["--session",sid] if sid else ["--title","Correction across reopened sessions"]
        meta,out,_=run(args+[text],dict(env,OG_FICTIONAL_CALL=call),w,45)
        need(not meta["timed_out"] and meta["rc"]==0 and b"LOCAL-STUB-RESPONDED" in out,"native process failed")
        after=receipts()
        need(after[:len(before)]==before and head==raw_head() and manifest==f.pointer.read_bytes(),"read mutated fixture or earlier receipts")
        return after[len(before):], meta["pid"]
    initial_head=raw_head()
    _,p0=launch("none","Review the fictional paper archive only.")
    ids,_,_=native_rows(db)
    need(len(ids)==1,"expected one native session")
    sid=ids[0]
    batch,p1=launch("initial-call","FILLER "+"test "*6800,sid)
    summ=[i for i,r in enumerate(batch) if r["model"]=="summary"]
    need(len(summ)==1,"missing genuine compaction")
    current=batch[summ[0]+1:]
    def pair(log, ident):
        need(len(log)==2 and log[0]["model"]=="only" and log[0]["requested"]==ident
             and log[1]["model"]=="only" and log[1]["requested"] is None, "not one new MCP call then one result")
        return log[0]["cells"],log[1]["cells"]
    def exact(d,text,rev):
        need(d is not None and d["status"]=="EVIDENCE_RESOLVED" and d["evidence"]["authorizes_action"] is False,
             "not a resolved non-authoritative observation")
        q,=d["evidence"]["proofs"]; raw=text.encode()
        need((q["revision"],q["quote"],q["span_sha256"],q["start"],q["end"])==(rev,text,H(raw),0,len(raw)),"wrong scoped source span")
    seen0,initial=pair(current,"initial-call")
    need(not seen0 and len(initial)==1,"unexpected initial result chronology")
    exact(select_invocation(initial,"initial-call",initial_head),OLD,"r1")
    f.advance_writer(); new_head=raw_head()
    need(initial_head[0]==2 and new_head[0]==3 and initial_head[1]!=new_head[1],"no committed correction")
    # Negative comparator: re-open the same host session without asking for a fresh read.
    old_only,p2=launch("none","Observe already retained history.",sid)
    need(len(old_only)==1 and old_only[0]["requested"] is None and old_only[0]["cells"]==initial,"expected replay of old result only")
    need(select_invocation(initial,"initial-call",new_head) is None,"old call could masquerade as new frontier")
    lag,p3=launch("lag-call","Request a new current read.",sid)
    seen1,lagged=pair(lag,"lag-call")
    need(seen1==initial and lagged[:1]==initial and len(lagged)==2,"old result not distinguishable from fresh lag")
    gap=select_invocation(lagged,"lag-call",new_head)
    need(gap is not None and gap["status"]=="PUBLICATION_LAG" and gap["evidence"] is None,"lag silently reused proof")
    f.publish("corrected")
    ready,p4=launch("recovered-call","Request a new current read.",sid)
    seen2,recovered=pair(ready,"recovered-call")
    need(seen2==lagged and recovered[:2]==lagged and len(recovered)==3,"old and new callbacks conflated")
    need(select_invocation(seen2,"recovered-call",new_head) is None,"old gap at same head cannot be this invocation")
    exact(select_invocation(recovered,"recovered-call",new_head),NEW,"r2")
    ids,rows,parts=native_rows(db)
    toolparts=[p for _,p in parts if p.get("type")=="tool"]
    need(ids==[sid] and len({p0,p1,p2,p3,p4})==5 and any(p.get("type")=="compaction" for _,p in parts)
         and any(m.get("agent")=="compaction" and m.get("summary") is True for _,m in rows),"native recovery evidence missing")
    need(len(toolparts)==3 and all(p.get("tool")==NAME and p["state"]["status"]=="completed" for p in toolparts)
         and {p["callID"] for p in toolparts}=={c["id"] for c in recovered},"native tool history and callback IDs disagree")
    return {"schema":"orderguard.host.writer-correction.v1","host":"pinned OpenCode, network denied, deterministic provider",
            "native_processes":5,"compactions_observed":1,"native_current_mcp_calls":3,
            "before":{"writer_sequence":2,"source_revision":"r1","observed_quote_sha256":H(OLD.encode())},
            "correction_committed_before_publication":{"writer_sequence":3,"resume_without_read":"unchanged old DTO at sequence 2",
                   "fresh_read":"PUBLICATION_LAG","fresh_proof_bytes":0,"old_DTO_still_in_callback":True},
            "after_publication":{"writer_sequence":3,"first_callback_before_reread":["original evidence","previous lag"],
                   "fresh_read":"EVIDENCE_RESOLVED","source_revision":"r2","observed_quote_sha256":H(NEW.encode()),
                   "historical_DTO_and_prior_lag_still_in_callback":True},
            "authority":False}


if __name__=="__main__":
    print(json.dumps(main(),indent=2,sort_keys=True))
