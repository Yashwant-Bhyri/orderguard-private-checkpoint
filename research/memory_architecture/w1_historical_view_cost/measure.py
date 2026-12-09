"""Offline bounded paired stopwatch for an actual evidence-reader path, never a model/venue."""
from pathlib import Path
import hashlib,json,platform,re,sqlite3,statistics,sys
from datetime import datetime,timezone
from time import perf_counter_ns as clock
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"w1_historical_evidence_read"))
from historical import Memory,PrefixPin,Unsupported,open_view,MAX_IMAGE,MAX_ROWS
from orderguard_memory.librarian import answer

CUT="2026-07-02T00:00:00Z"; BEFORE="2026-07-01T00:00:00Z"; LATER="2026-07-03T00:00:00Z"
WORDS=("reconciliation","delayed margin totals","Azuré","settlement cutoff","orphanedphrase")
ROUNDS=5
def digest(x):
    return hashlib.sha256(json.dumps(x,ensure_ascii=False,separators=(",",":")).encode()).hexdigest()

def fixture(n):
    mem=Memory();members={};eligible=text_bytes=0;eligible_text_bytes=0
    for i in range(n+12):
        item=f"paper/{i:05d}"
        scope="B" if i%5==1 else "A"
        seen=LATER if i%9==2 else BEFORE
        title=("Reconciliation", "Trade date", "Filed notice", "Settlement cutoff", "Collateral worksheet", "Correction","Margin totals")[i%7]
        body=("Azuré " if i%83==0 else "")+("Delayed " if i%47==0 else "")+f"Fictional archive; case {i:05d}. "+("No change in recorded balance. "*(1+i%5))
        row=(item,seen,"notice","Common paper desk",title,body)
        mem.add(*row)
        if i<n:
            members[item]=scope
            size=sum(len(v.encode()) for v in row);text_bytes+=size
            if scope=="A" and seen<=CUT: eligible+=1;eligible_text_bytes+=size
            if i==n-1: head=mem.db.execute("SELECT hash FROM log WHERE n=?",(n,)).fetchone()[0]
    image=mem.db.serialize();mem.db.close()
    return (image,PrefixPin("A",n,head,CUT,members),
            dict(prefix_rows=n,scoped_time_eligible_rows=eligible,post_frontier_rows=12,
                 image_bytes=len(image),prefix_text_bytes=text_bytes,scoped_eligible_text_bytes=eligible_text_bytes))

def read_question(view,q):
    # Real librarian answer renders the shortlist and opens its first result through the same view.
    # Scripted selections make prompt/citation equality measurable without involving inference.
    prompts=[];first=None
    def scripted(prompt):
        nonlocal first
        prompts.append(prompt)
        if len(prompts)==1:return json.dumps({"search":q})
        if len(prompts)==2:
            matched=re.search(r"^\[([^ \]]+) \|",prompt,re.M)
            first=matched[1] if matched else None
            if first:return json.dumps({"open":first})
        return json.dumps({"answer":None,"sources":[first] if first else []})
    r=answer(scripted,view,"Inspect the fictional archive for "+q,CUT,turns=3,use_tables=False)
    return prompts, r, view.shortlists[-1]

def one(image,p,mode,oracle):
    setup=[];look=[];responses=[];start=clock()
    def ask(v,q):
        t=clock(); result=read_question(v,q);look.append(clock()-t);responses.append(result)
    if mode=="fresh":
        for q in WORDS:
            t=clock()
            with open_view(image,p,scope="A",as_of=CUT) as v:
                setup.append(clock()-t);ask(v,q)
    else:
        t=clock()
        with open_view(image,p,scope="A",as_of=CUT) as v:
            setup.append(clock()-t)
            for q in WORDS:ask(v,q)
    elapsed=clock()-start
    assert elapsed>=sum(setup)+sum(look)
    # Serialization of checksums, assertions and equality comparisons OUTSIDE the stopwatch.
    hashes=[digest(response) for response in responses]
    assert all(hashes[i]==oracle[i] for i in range(len(WORDS))) if oracle else True
    hits=[len(r[-1]) for r in responses]
    return hashes,hits,dict(build_ns=setup,query_ns=look,five_question_session_ns=elapsed)

def med_ms(x):return round(statistics.median(x)/1e6,3)
def size(n):
    image,p,meta=fixture(n)
    # One unmeasured fresh/reused pair verifies app path and reduces cold-import distortion.
    oracle,hits,_=one(image,p,"fresh",[])
    assert hits[0]==8 and hits[-1]==0
    assert one(image,p,"reuse",oracle)[0]==oracle
    runs={m:[] for m in ("fresh","reuse")}
    for i in range(ROUNDS):
        for m in (("fresh","reuse") if i%2==0 else ("reuse","fresh")):
            h,count,measurement=one(image,p,m,oracle)
            assert h==oracle and count==hits
            runs[m].append(measurement)
    summary={}
    for m,v in runs.items():
        durations=[r["five_question_session_ns"] for r in v]
        summary[m]=dict(median_build_ms=med_ms([x for r in v for x in r["build_ns"]]),
                        median_question_ms=med_ms([x for r in v for x in r["query_ns"]]),
                        median_batch_ms=med_ms(durations),
                        batch_range_ms=[round(min(durations)/1e6,3),round(max(durations)/1e6,3)])
    return {**meta,"results_per_query":hits,"full_reader_hashes":oracle,"summary":summary,"raw_ns":runs}

def main():
    import dataclasses
    im,p,_=fixture(256)
    gates={}
    for label,image,pin,expected in [
        ("image over 12 MiB",bytes(MAX_IMAGE+1),p,"IMAGE_BOUND"),
        ("commit pin exceeds 4096 rows",im,dataclasses.replace(p,through_n=MAX_ROWS+1),"INVALID_PREFIX_PIN")]:
        try:
            with open_view(image,pin,scope="A",as_of=CUT):pass
        except Unsupported as e:assert str(e)==expected;gates[label]=str(e)
        else:raise AssertionError(label)
    return dict(result="offline single-process warm benchmark; not performance certification",
                captured_utc=datetime.now(timezone.utc).isoformat(),python=platform.python_version(),
                sqlite=sqlite3.sqlite_version,platform=platform.system()+"/"+platform.machine(),
                rounds_per_arm=ROUNDS,queries=list(WORDS),cases=list(map(size,(256,2048,4096))),limit_controls=gates)
if __name__=="__main__":print(json.dumps(main(),indent=2))
