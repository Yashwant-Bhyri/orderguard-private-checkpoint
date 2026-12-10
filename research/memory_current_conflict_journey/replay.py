"""Fresh host processes, real writer amendment, and unchanged stock Memory MCP tools."""
import asyncio
from contextlib import closing
import hashlib
import json
import os
from pathlib import Path
import selectors
import sqlite3
import subprocess
import sys
import tempfile
from mcp import ClientSession,StdioServerParameters
from mcp.client.stdio import stdio_client
from orderguard_memory import current_evidence as current
from orderguard_memory.evidence_bundle import CATALOG
from orderguard_memory.evidence_comparison import ENV
from orderguard_memory.store import Memory
from .display import canonical,h

PIN="2f02fa432619bfb3af8ecde907672c2b0eced87b"
ROOT=Path(__file__).resolve().parents[2]
T="2042-11-03T00:00:00Z"
SCOPE="fictional/herbarium/north"
STREAM="fictional/source/a1"
KEY="tray_count"
VALID=9
QUOTES={"A":"数量：39 箱","B":"复核：40 箱","C":"修订：41 箱"}
DIAG="inspect_historical_memory_conflict";CURRENT="read_current_memory_evidence"
PASS="PAIRED_DIAGNOSTIC_AT_SAMPLED_FRONTIER"
OBS=[]
def need(ok,msg):
    if not ok:raise RuntimeError(msg)
def snap(root):
    return {p.name:(p.stat().st_ino,h(p.read_bytes())) for p in root.iterdir() if p.is_file()}
def body(k):
    return f"备查：{QUOTES[k]}。\n独立原文：{QUOTES[k]}。"
def writer(root,correct=False):
    m=Memory(root/"writer.sqlite")
    with closing(m.db):
        if not correct:
            m.add(current.HEADER_ID,T,current.HEADER_KIND,SCOPE,"enrollment",canonical({"scope":SCOPE,"stream":STREAM}).decode())
        for k in ("C",) if correct else ("A","B"):
            m.add("source/"+k,T,"memory-evidence-source-v1",SCOPE,KEY,body(k))
        need(m.verify(),"writer failed chain verification")
        return m.db.execute("SELECT n,hash FROM log ORDER BY n DESC LIMIT 1").fetchone()
def projection(root,tag,fault=None):
    path=root/(tag+".sqlite"); catid="CAT/"+tag
    m=Memory(path)
    with closing(m.db), closing(sqlite3.connect((root/"writer.sqlite").as_uri()+"?mode=ro",uri=True)) as w:
        w.execute("BEGIN")
        through,head=w.execute("SELECT n,hash FROM log ORDER BY n DESC LIMIT 1").fetchone()
        for_row=w.execute("SELECT id,n,seen_at,kind,origin,title,body FROM log WHERE id!=? ORDER BY n",(current.HEADER_ID,)).fetchall()
        rows=[]
        for sid,n,seen,kind,scope,title,text in for_row:
            k=sid.split("/")[-1]
            if not (k=="B" and fault=="missing-source"):
                m.add(sid,seen,kind,"fictional/other-book" if k=="B" and fault=="wrong-book" else scope,title,text)
            raw=text.encode(); quote=QUOTES[k].encode(); start=raw.rindex(quote)
            dep=[]
            if k=="B" and fault=="missing-dependency":
                dep=[{"key":"airway","revision":"unverified"}]
            rows.append(dict(key=KEY,revision=k,known_from=n,previous="B" if k=="C" else None,
                             valid_from=1,valid_until=30,deps=dep,pointer=dict(source_id=sid,source_sha256=h(raw),
                             start=start,end=start+len(quote),span_sha256=h(quote))))
        if fault=="budget":
            # 8 x 4096 bytes exceeds stock shared budget once direct spans are included.
            for n in range(8):
                key=f"cost{n}"
                raw=b"q"*4096
                m.add(key,T,"memory-evidence-source-v1",SCOPE,key,raw.decode())
                rows[1]["deps"].append({"key":key,"revision":"v"})
                rows.append(dict(key=key,revision="v",known_from=2,previous=None,valid_from=1,valid_until=30,deps=[],
                                  pointer=dict(source_id=key,source_sha256=h(raw),start=0,end=len(raw),span_sha256=h(raw))))
        cat=canonical(dict(schema=CATALOG,scope=SCOPE,through_cut=through,revisions=rows))
        m.add(catid,T,"memory-evidence-catalog-v1",SCOPE,"catalog",cat.decode())
        need(m.verify(),"closed export chain mismatch")
    pointer={"schema":current.PUBLICATION_SCHEMA,"scope":SCOPE,"stream":STREAM,"through":through,"source_head":head,
             "export":path.name,"export_sha256":h(path.read_bytes()),"catalog_id":catid,"catalog_sha256":h(cat)}
    temp=root/"next.json";temp.write_bytes(canonical(pointer));temp.replace(root/"active.json")
    env=dict(PYTHONPATH=str(ROOT/"python"),OG_LLM="replay",ORDERGUARD_RECEIVER_URL="",HOME=str(root),
             ORDERGUARD_HOME=str(root),PYTHONDONTWRITEBYTECODE="1")
    for k,v in {"SCOPE":SCOPE,"WRITER_STREAM":STREAM,"WRITER_DB":str(root/"writer.sqlite"),"PUBLICATION":str(root/"active.json"),
                "EXPORT":str(path),"EXPORT_SHA256":pointer["export_sha256"],"CATALOG_ID":catid,"CATALOG_SHA256":h(cat),
                "CONFLICT_INSPECTION":"1"}.items(): env[ENV+k]=v
    return env,pointer
async def stock(env,through):
    vals=[]
    params=StdioServerParameters(command=sys.executable,args=["-B","-m","orderguard_mcp"],cwd=str(ROOT),env=env)
    before=snap(Path(env["HOME"]))
    async with stdio_client(params) as pipes:
        async with ClientSession(*pipes) as s:
            await s.initialize()
            for t,args in ((CURRENT,dict(claim_key=KEY,valid_at=VALID)),(DIAG,dict(claim_key=KEY,valid_at=VALID,known_cut=through))):
                res=await s.call_tool(t,args)
                need(not res.isError and res.structuredContent==json.loads(res.content[0].text),"broken stock read")
                vals.append(res.structuredContent)
    need(before==snap(Path(env["HOME"])),"MCP observer changed files")
    return vals
def cmd(*extras):
    return [sys.executable,"-B","-m","research.memory_current_conflict_journey.display","--claim-key",KEY,"--valid-at",str(VALID),*extras]
def host(env):
    previous=snap(Path(env["HOME"]))
    result=subprocess.run(cmd(),cwd=ROOT,env=env,capture_output=True,timeout=10,check=True)
    need(previous==snap(Path(env["HOME"])),"host observer changed fixture")
    return json.loads(result.stdout)
def pair(v,keys,expected_status):
    need(v["status"]==expected_status and v["winner"] is None and not v["authorizes_action"] and not v["operative_evidence"],"envelope")
    spans={s["revision"]:s for s in v["candidate_spans"]}
    need(len(v["candidate_spans"])==len(keys) and set(spans)==set(keys),"pair cardinality")
    for k in keys:
        s=spans[k];raw=body(k).encode();q=QUOTES[k].encode()
        need((s["source_id"],s["quote"],s["source_sha256"],s["span_sha256"],s["start"],s["end"])==
             ("source/"+k,QUOTES[k],h(raw),h(q),raw.rindex(q),raw.rindex(q)+len(q)),"wrong occurrence")
def withhold(v,status):
    need(v==dict(status=status,candidate_spans=[],winner=None,authorizes_action=False,operative_evidence=False,
                 answer_current_at_display_time=False),"failure is not atomic")
def race(root,env):
    before=snap(root);r,w=os.pipe()
    try:
        p=subprocess.Popen(cmd("--ready-fd",str(w)),env=env,cwd=ROOT,pass_fds=(w,),stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
    finally:
        os.close(w)
    try:
        with os.fdopen(r,"rb") as side, selectors.DefaultSelector() as sel:
            sel.register(side,selectors.EVENT_READ)
            need(sel.select(timeout=12),"no prepared digest")
            msg=json.loads(side.readline())
            need(set(msg)=={"ready_sha256"} and len(msg["ready_sha256"])==64,"leak at preparation")
        with selectors.DefaultSelector() as sel:
            sel.register(p.stdout,selectors.EVENT_READ)
            need(not sel.select(timeout=0),"operator output emitted before committed correction")
        need(before==snap(root),"preparer wrote inputs")
        source=root/"writer.sqlite"
        # Distinct *writer process*, completed before DISPLAY.
        arg=[sys.executable,"-B","-m","research.memory_current_conflict_journey.replay","--commit-correction",str(root)]
        completed=subprocess.run(arg,cwd=ROOT,env=env,capture_output=True,check=True,timeout=12)
        n,head=json.loads(completed.stdout)
        with closing(sqlite3.connect(source.as_uri()+"?mode=ro",uri=True)) as c:
            need(c.execute("SELECT n,hash FROM log ORDER BY n DESC LIMIT 1").fetchone()==(n,head) and
                 c.execute("SELECT body FROM log WHERE id='source/C'").fetchone()==(body("C"),),"commit not visible")
        changed=snap(root)
        need(set(changed)==set(before) and [name for name in before if before[name]!=changed[name]]==["writer.sqlite"],"unexpected correction scope")
        out,err=p.communicate(input=b"DISPLAY\n",timeout=12)
        need(p.returncode==0 and changed==snap(root),"presenter altered input or failed")
        v=json.loads(out);withhold(v,"FINAL_BINDING_UNAVAILABLE")
        return dict(order=["digest_ready_no_stdout","separate_writer_committed_and_joined","independent_sql_readback","display_released","withheld_no_spans"],final=v["status"])
    finally:
        if p.poll() is None: p.kill(); p.communicate(timeout=10)
async def main():
    results={}
    with tempfile.TemporaryDirectory() as d:
        root=Path(d); writer(root)
        env,p=projection(root,"old")
        c,arch=await stock(env,3)
        need(c["status"]=="AMBIGUOUS_EVIDENCE" and c["evidence"] is None,"operative value leaked")
        pair(arch,("A","B"),"HISTORICAL_CONFLICT_INSPECTED");need(not arch["currentness_established"],"not archival")
        a=host(env);pair(a,("A","B"),PASS);need(a["candidate_spans"]==arch["candidate_spans"],"not stock spans")
        need((a["basis"]["known_sequence"],a["basis"]["writer_head_sha256"],a["basis"]["publication_sha256"],a["basis"]["effective_tick"],
              a["basis"]["catalog_id"],a["basis"]["catalog_sha256"],a["basis"]["snapshot_sha256"])==
             (3,p["source_head"],h((root/"active.json").read_bytes()),VALID,p["catalog_id"],p["catalog_sha256"],p["export_sha256"]),"incomplete binding")
        results["aligned"]={"operative":c["status"],"presentation":a["status"],"stock_span_digest":h(canonical(arch["candidate_spans"]))}
        results["prepared_then_writer_advanced"]=race(root,env)
        lag,old=await stock(env,3)
        need(lag["status"]=="PUBLICATION_LAG" and lag["evidence"] is None and old==arch,"history changed or gap missed")
        results["lag"]="old archive byte-identical, stock current unavailable"
        env2,p2=projection(root,"new")
        c2,h2=await stock(env2,4)
        need(c2["status"]=="AMBIGUOUS_EVIDENCE" and c2["evidence"] is None,"fresh assigned operative number")
        fresh=host(env2);pair(fresh,("A","C"),PASS);need(fresh["candidate_spans"]==h2["candidate_spans"],"new pair not exact")
        withhold(host(env),"INCOMPLETE") # valid old static export is not a live pin
        results["fresh_publication"]={"operative":c2["status"],"presentation":fresh["status"],"stock_span_digest":h(canonical(h2["candidate_spans"]))}
    for fault in ("missing-source","wrong-book","missing-dependency","budget","unreadable"):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);writer(root);env,p=projection(root,"case",fault)
            if fault=="unreadable": Path(env[ENV+"EXPORT"]).unlink()
            c,hist=await stock(env,3)
            need(c["evidence"] is None and hist["candidate_spans"]==[],"unexpected evidence")
            withhold(host(env),"INCOMPLETE")
            results[fault]=dict(stock_current=c["status"],stock_history=hist["status"],presentation="INCOMPLETE")
    print(json.dumps(dict(schema="orderguard.research.current_conflict_journey/v1",upstream=PIN,
                         results=results,actual_stock_stdio_reads=16,operator_observer_processes=9,
                         defaults_changed=False,production_authority=False),sort_keys=True,indent=2))
if __name__=="__main__":
    if len(sys.argv)==3 and sys.argv[1]=="--commit-correction":print(json.dumps(writer(Path(sys.argv[2]),True)))
    else:asyncio.run(main())
