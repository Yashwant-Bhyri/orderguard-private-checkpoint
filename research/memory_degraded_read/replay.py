"""Real stdio acceptance for an opt-in synthetic, read-only Memory adapter."""
import asyncio
from contextlib import AsyncExitStack
from hashlib import sha256
import json
import os
from pathlib import Path
import shutil
import sys
import tempfile
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from ..decision_memory_routes import routes
from ..memory_book_shards import registry as reg
from ..memory_book_shards.entrypoints import publish_shard, read_shard
from ..memory_book_shards.verify import fixture
from ..memory_source_intake.intake import Enrollment, Event, Intake
from ..memory_source_intake.verify import selected
from ..memory_native_tool import server as native

def need(check, why):
    if not check:
        raise RuntimeError(why)

def snapshot(root):
    return {p.relative_to(root).as_posix(): (p.stat().st_dev,p.stat().st_ino,sha256(p.read_bytes()).hexdigest())
            for p in root.rglob("*") if p.is_file()}

def correction(root, scope):
    q="Revised to 72 seed trays."
    with Intake(root/"west"/reg.WRITER,Enrollment(scope,"publisher-west")) as w:
        event=Event(scope,"publisher-west","revision-west","limit","revision",q,selected(q,q),target_arrival_id="source-west")
        need(w.ingest(event).status=="APPLIED","revision")
        c=w.store.capture(scope,3)
        return native.Frontier(c.committed_seq,c.head_sha256)

def setup(root, stale=False):
    specs, frontiers = {}, {}
    for name, amount in (("east",31),("west",84)):
        scope=routes.Scope("fictional",name,"g1")
        front,pin=fixture(root,name,scope,amount)
        if stale=="current" and name=="west":
            advanced=correction(root,scope)
            ep=root/name/reg.ENROLLMENT
            enrollment=json.loads(ep.read_text())
            enrollment["publications"].append(advanced.__dict__)
            ep.write_bytes(routes.raw_json(enrollment))
            pin=routes.sha(ep.read_bytes())
            front=advanced
        specs[name]=(name,pin)
        frontiers[name]=front
    layoutpath=root/"manifest.json"
    layoutpath.write_bytes(routes.raw_json(reg.make_layout(root,specs)))
    pin=routes.sha(layoutpath.read_bytes())
    obj=reg.load_layout(layoutpath,pin)
    for n,head in frontiers.items():
        need(publish_shard(obj,n,head,initialize=True,expected_previous_sha256=None).status=="PUBLISHED","seed publish")
    if stale=="lag":
        correction(root,routes.Scope("fictional","west","g1"))
    return layoutpath,pin,obj,frontiers

calls=0
starts=0
out={}
async def open_session(stack,path,pin,n):
    global starts
    src=Path(__file__).resolve().parents[2]
    proc=StdioServerParameters(command=sys.executable,args=['-B','-m','research.memory_degraded_read.adapter',
        '--layout',str(path),'--layout-sha256',pin,'--shard',n],cwd=str(src))
    pipes=await stack.enter_async_context(stdio_client(proc))
    session=await stack.enter_async_context(ClientSession(*pipes[:2]))
    await session.initialize()
    need([x.name for x in (await session.list_tools()).tools]==[native.TOOL_NAME],'read tool only')
    starts+=1
    return session

async def read(session):
    global calls
    reply=await session.call_tool(native.TOOL_NAME,{})
    calls+=1
    need(not reply.isError and len(reply.content)==1,"MCP error")
    txt=reply.content[0].text
    obj=json.loads(txt)
    need(obj["authorizes_action"] is False,"authority")
    return txt,obj

async def stage(tag, sessions, expected, exact):
    vals={}
    for name,session in sessions.items():
        txt,r=await read(session)
        status=expected[name]
        need(r["status"]==status,(tag,name,r["status"],status))
        if status=="RESOLVED":
            need(txt==exact[name],(tag,name,"different data"))
        elif status=="REQUIRED_UNAVAILABLE":
            need(txt==exact[name],(tag,name,"gap envelope differs"))
            need(r["packet"]["required"]==r["packet"]["optional"]==[],(tag,"stale content"))
        else:
            need(r["packet"] is None,(tag,"information disclosure"))
        vals[name]=status
    out[tag]=vals

async def fresh(tag,path,pin,expected,exact):
    async with AsyncExitStack() as stack:
        sessions={n:await open_session(stack,path,pin,n) for n in expected}
        await stage(tag,sessions,expected,exact)

async def run(root):
    path,pin,obj,fronts=setup(root)
    names=("east","west")
    exact={n:routes.raw_json(read_shard(obj,n)).decode() for n in names}
    need(all(json.loads(exact[n])["packet"]["required"][0]["quote"]==q for n,q in zip(names,("31 seed trays.","84 seed trays."))),"stock evidence wrong")
    clean={n:"RESOLVED" for n in names}
    fault={"east":"SHARD_UNAVAILABLE","west":"RESOLVED"}
    deny={n:"SHARD_UNAVAILABLE" for n in names}
    a=root/"east"/reg.WRITER; bpub=root/"west"/reg.PUBLICATION
    baseline=snapshot(root)
    backup=a.with_name("parked.db")
    async with AsyncExitStack() as stack:
        active={n:await open_session(stack,path,pin,n) for n in names}
        await stage("healthy",active,clean,exact)
        a.rename(backup)
        await stage("missing_continuing",active,fault,exact)
        await fresh("missing_fresh",path,pin,fault,exact)
        shutil.copyfile(backup,a)
        need(backup.read_bytes()==a.read_bytes() and backup.stat().st_ino!=a.stat().st_ino,"distinct writer")
        before_read=snapshot(root)
        await stage("replacement_continuing",active,fault,exact)
        await fresh("replacement_fresh",path,pin,fault,exact)
        need(snapshot(root)==before_read,"read changed fixture")
        for n in names:
            need(read_shard(obj,n)["status"]=="SHARD_UNAVAILABLE","stock changed")
            need(publish_shard(obj,n,fronts[n],expected_previous_sha256=routes.sha((root/n/reg.PUBLICATION).read_bytes())).status=="SHARD_UNAVAILABLE","stock publisher changed")
        need(snapshot(root)==before_read,"stock negative control changed fixture")
        saved=bpub.with_suffix(".parked")
        bpub.rename(saved)
        await stage("missing_west_publication",active,{"east":"SHARD_UNAVAILABLE","west":"PUBLICATION_UNAVAILABLE"},exact)
        bpub.write_bytes(b'{}')
        await stage("invalid_west_publication",active,{"east":"SHARD_UNAVAILABLE","west":"PUBLICATION_UNAVAILABLE"},exact)
        os.replace(saved,bpub)
        # Do not weaken global uncertainty to an unrelated-writer exclusion.
        a.unlink()
        os.link(root/"west"/reg.WRITER,a)
        await stage("ambiguous_storage",active,deny,exact)
        a.unlink()
        raw=path.read_bytes(); path.write_bytes(raw+b' ')
        await stage("wrong_manifest",active,deny,exact)
        path.write_bytes(raw)
        # A restored physical identity does not establish a missing current pointer.
        apub=root/"east"/reg.PUBLICATION
        tmp=apub.with_suffix(".parked");apub.rename(tmp)
        os.replace(backup,a)
        await stage("original_without_publication",active,{"east":"PUBLICATION_UNAVAILABLE","west":"RESOLVED"},exact)
        os.replace(tmp,apub)
        await stage("original_restored",active,clean,exact)
    need(snapshot(root)==baseline,"persistent mutation")
    return True

async def lag(root,mode):
    path,pin,obj,_=setup(root,stale=mode)
    expected={"east":"SHARD_UNAVAILABLE","west":("PUBLICATION_LAG" if mode=="lag" else "REQUIRED_UNAVAILABLE")}
    before_answer=routes.raw_json(read_shard(obj,"west")).decode()
    a=root/"east"/reg.WRITER; bak=a.with_name("parked.db")
    baseline=snapshot(root)
    a.rename(bak)
    await fresh("west_"+mode,path,pin,expected,{"west":before_answer})
    bak.rename(a)
    need(snapshot(root)==baseline,"stale fixture mutated")

async def main():
    for mode in ("clean","lag","current"):
        with tempfile.TemporaryDirectory() as d:
            if mode=="clean":
                await run(Path(d).resolve())
            else:
                await lag(Path(d).resolve(),mode)
    print(json.dumps(dict(schema="orderguard.synthetic-isolated-current-read.v1",baseline_commit="f5f2149658b0d03a0744b11f0784250c69ac53bc",actual_stdio_reads=calls,reader_processes=starts,statuses=out,physical_identities_and_bytes_restored=True,one_read_tool_no_authority=True),indent=2,sort_keys=True))
if __name__=="__main__":
    asyncio.run(main())
