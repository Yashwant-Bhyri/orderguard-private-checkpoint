"""Local POSIX process loss after pointer replacement; no power-loss simulation."""
import asyncio
from contextlib import asynccontextmanager
from dataclasses import asdict
from hashlib import sha256
import json
import os
from pathlib import Path
import selectors
import signal
import subprocess
import sys
import tempfile
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

from ..memory_native_tool import server
from ..memory_publication_race import runner as fixture

BASE="a95c0404e2e7ba5f10d4c06f7b18e4b2f0eae302"
HERE=Path(__file__).resolve().parents[2]
NREAD=0
NCHILD=0
def need(check,why):
    if not check: raise RuntimeError(why)
def digest(path):
    return sha256(path.read_bytes()).hexdigest()
def physical(path):
    return (path.stat().st_dev,path.stat().st_ino,digest(path))

def plan_next(db,stage):
    with fixture.writer(db,fixture.MAIN) as w:
        if stage=="fifteen":
            fixture.revise(w);fixture.rebind(w)
        elif stage=="eleven_unbound":
            fixture.append(w,fixture.MAIN,"note-v3","load-ceiling","revision","Café dispatch: ceiling 11 loads.",target="note-v2")
        elif stage=="eleven_bound":
            fixture.append(w,fixture.MAIN,"review-v3",fixture.ROOT,"decision","Second verified load review.",target="review-v2",requires=("note-v3",))
        return fixture.frontier(w,fixture.MAIN)

def child(c,head,previous,mode):
    global NCHILD
    db, enroll, pin, pub = c
    args=["--db",str(db),"--enrollment",str(enroll),"--enrollment-sha256",pin,"--publication",str(pub),
          "--sequence",str(head["committed_seq"]),"--head-sha256",head["head_sha256"]]
    args+=["--initialize"] if previous is None else ["--previous-sha256",previous]
    rd,wr=os.pipe()
    try:
        p=subprocess.Popen([sys.executable,"-B","-m","research.memory_postreplace_checkpoint.process",mode,str(wr),*args],
            cwd=HERE,pass_fds=(wr,),stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
    except BaseException:
        os.close(rd);raise
    finally:
        os.close(wr)
    NCHILD+=1
    return p, os.fdopen(rd,"rb",buffering=0)

def syncs(events):
    return [e["completed_fsync"] for e in events if "completed_fsync" in e]

def finished(c,head,previous,status):
    before=physical(c[0])
    p,channel=child(c,head,previous,"trace")
    try:
        stdout,stderr=p.communicate(timeout=12)
        need(p.returncode==(0 if status in ("PUBLISHED","ALREADY_PUBLISHED") else 2),"publisher CLI status")
        a=json.loads(stdout)
        need(a["status"]==status,"native publisher receipt")
        if status in ("PUBLISHED","ALREADY_PUBLISHED"):
            need(a["publication_sha256"]==digest(c[3]) and a["committed_seq"]==head["committed_seq"] and a["head_sha256"]==head["head_sha256"],"invalid acknowledgement fields")
        else:
            need(all(a[k] is None for k in ("publication_sha256","committed_seq","head_sha256")),"unexpected acknowledgement")
        events=[json.loads(line) for line in channel]
        expected_replaces = [True] if status=="PUBLISHED" else []
        need([e["pointer_replace_enter"] for e in events if "pointer_replace_enter" in e]==expected_replaces, "incorrect replace call count")
        if status=="PUBLISHED":
            need(events==[{"completed_fsync":"other_regular_file"},{"pointer_replace_enter":True},{"completed_fsync":"publication_directory"}],"incorrect successful publication syscall order")
        need(physical(c[0])==before,"publisher mutated DB file")
        return a,syncs(events)
    finally:
        if p.poll() is None:
            p.kill();p.communicate(timeout=10)
        channel.close()

@asynccontextmanager
async def mcp(c):
    db,enroll,pin,pub=c
    sp=StdioServerParameters(command=sys.executable,args=["-B","-m","research.memory_native_tool.server","--db",str(db),"--enrollment",str(enroll),
        "--enrollment-sha256",pin,"--publication",str(pub)],cwd=str(HERE))
    async with stdio_client(sp) as streams:
        async with ClientSession(*streams) as session:
            await asyncio.wait_for(session.initialize(),10)
            yield session

async def observe(s,expected,quantity=None,packet=None):
    global NREAD
    raw,obj,_ = await fixture.read(s)
    NREAD+=1
    need(obj["status"]==expected,"incorrect current state")
    if quantity is not None:
        need(obj["packet"]["required"][0]["quote"]==f"Café dispatch: ceiling {quantity} loads.","wrong exact quote")
    elif expected=="REQUIRED_UNAVAILABLE":
        need(obj["packet"]["required"]==obj["packet"]["optional"]==[],"stale evidence")
    else:
        need(obj["packet"] is None,"unexpected permission/evidence")
    if packet is not None:
        need(obj['packet']==packet,"full archive vs current mismatch")
    return raw

def archive_same(db,packet):
    with server.ReadOnlyStore(db) as s:
        # reopen renders the stored receipt, not a fresh current route.
        old=s.reopen(fixture.MAIN,packet["receipt_sha256"])
        need(fixture.CANONICAL(old)==fixture.CANONICAL(packet),"archived bytes changed")

async def run(root,advance):
    planned,db=root/"plan.sqlite",root/"writer.sqlite"
    head0=fixture.bootstrap(planned,fixture.MAIN,25,0)
    head1=plan_next(planned,"fifteen"); head2=plan_next(planned,"eleven_unbound"); head3=plan_next(planned,"eleven_bound")
    enroll,pin,pub=fixture.setup_enrollment(root,fixture.MAIN,[head0,head1,head2,head3])
    c=(db,enroll,pin,pub)
    need(fixture.bootstrap(db,fixture.MAIN,25,0)==head0,"initial head")
    with fixture.writer(db,fixture.MAIN) as w:
        archive=fixture.route(w,archive=True)
    previous,initial_sync=finished(c,head0,None,"PUBLISHED")
    old_pin=previous["publication_sha256"]
    async with mcp(c) as session:
        await observe(session,"RESOLVED",25,archive)
        need(plan_next(db,"fifteen")==head1,"bound revision")
        await observe(session,"PUBLICATION_LAG")
        old_ptr=physical(pub)
        db_at_kill=physical(db); p,side=child(c,head1,old_pin,"pause")
        try:
            observed=[]
            while not observed or observed[-1].get("barrier")!="post_replace_pre_directory_sync":
                with selectors.DefaultSelector() as sel:
                    sel.register(side,selectors.EVENT_READ)
                    need(sel.select(timeout=10),"no killpoint")
                line=side.readline()
                need(line,"barrier EOF")
                observed.append(json.loads(line))
            need(observed==[{"completed_fsync":"other_regular_file"},{"pointer_replace_enter":True},
                            {"barrier":"post_replace_pre_directory_sync"}], "unexpected pre-barrier syscall transcript")
            new_ptr=physical(pub)
            need(new_ptr[:2]!=old_ptr[:2],"atomic replacement not visible")
            expected_raw=fixture.CANONICAL({"schema":server.PUBLICATION_SCHEMA,"enrollment_sha256":pin,**head1})
            need(pub.read_bytes()==expected_raw and sha256(expected_raw).hexdigest()!=old_pin,"wrong new pointer bytes")
            visible=await observe(session,"RESOLVED",15)
            need(p.poll() is None,"publisher left barrier")
            p.send_signal(signal.SIGKILL)
            result,stderr=p.communicate(timeout=10)
            need(p.returncode==-signal.SIGKILL and result==b"" and not side.read(),"publisher returned a result or not killed")
            need(physical(pub)==new_ptr and physical(db)==db_at_kill,"process death changed pointer or DB")
        finally:
            if p.poll() is None: p.kill();p.communicate(timeout=10)
            side.close()
    # A completely fresh MCP process observes the outcome separately from the killed call.
    states=["25","lag","15_with_publisher_paused"]
    async with mcp(c) as fresh:
        need(await observe(fresh,"RESOLVED",15)==visible,"fresh reader missed exact visible packet")
        states+=["15_after_process_loss"]
        if not advance:
            _,sync=finished(c,head1,old_pin,"ALREADY_PUBLISHED")
            need(sync==["current_pointer","publication_directory"] and physical(pub)==new_ptr,"retry replaced the pointer or skipped sync")
            need(await observe(fresh,"RESOLVED",15)==visible,"retry changed evidence")
            states+=["15_after_same_target_retry"]
            retry="ALREADY_PUBLISHED"
        else:
            need(plan_next(db,"eleven_unbound")==head2,"advance before retry")
            await observe(fresh,"PUBLICATION_LAG")
            _,sync=finished(c,head1,old_pin,"FRONTIER_CHANGED")
            need(not sync and physical(pub)==new_ptr,"obsolete retry moved pointer")
            await observe(fresh,"PUBLICATION_LAG")
            current,_=finished(c,head2,new_ptr[2],"PUBLISHED")
            await observe(fresh,"REQUIRED_UNAVAILABLE")
            need(plan_next(db,"eleven_bound")==head3,"terminal decision rebind")
            await observe(fresh,"PUBLICATION_LAG")
            finished(c,head3,current["publication_sha256"],"PUBLISHED")
            await observe(fresh,"RESOLVED",11)
            states+=["lag_after_writer_advanced","lag_after_refused_old_retry","required_unavailable_after_new_pointer","lag_after_rebind","11_after_newest_publication"]
            retry="FRONTIER_CHANGED"
    before_archive=physical(db)
    archive_same(db,archive)
    need(physical(db)==before_archive,"archive lookup wrote DB")
    return dict(reader_states=states,killed_process_returned_ack=False,killed_process_reaped=True,
                retry_status=retry,retry_successful_fsyncs=sync,old_archive_byte_exact=True,
                pointer_identity_and_bytes_preserved_by_retry=True,observed_pointer_replace_calls_during_retry=0,publisher_db_file_unchanged_across_all_calls=True)
async def main():
    arms={}
    for arm in ("same_frontier","advanced_before_retry"):
        with tempfile.TemporaryDirectory() as d:
            arms[arm]=await run(Path(d).resolve(),arm=="advanced_before_retry")
    print(json.dumps(dict(schema="og.memory.postreplace.process-loss/v1",base=BASE,arms=arms,
                         actual_stdio_reads=NREAD,reader_processes=4,publisher_processes=NCHILD),sort_keys=True,indent=2))
if __name__=="__main__": asyncio.run(main())
