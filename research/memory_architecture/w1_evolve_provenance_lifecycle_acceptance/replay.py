"""Deterministic, in-memory-only observed lifecycle via public Memory APIs."""
import concurrent.futures,hashlib,json,sqlite3,sys,threading
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(ROOT/"python"))
from orderguard_memory import Memory,explain_cell
from orderguard_memory.store import DDL,CELL_DDL
BASE={"op":"add_table","table":"cooling","key":["site"],"columns":[{"name":"site","type":"text"},{"name":"setting","type":"number"}]}
NEW={"op":"add_column","table":"cooling","column":{"name":"unit","type":"text"}}
def cold_store():
    # Disposable older layout with no native bindings. No alteration of existing DB files.
    conn=sqlite3.connect(":memory:",isolation_level=None,check_same_thread=False)
    assert DDL.endswith(CELL_DDL+";")
    conn.executescript(DDL[:-len(CELL_DDL+";")])
    m=Memory(db=conn);m.apply([BASE]);return m
def file(m,key,stamp,setting):
    body=f"North chamber set to {setting} C."
    m.add(key,stamp,"doc","fictional lab bulletin","Cooling notice",body)
    i=m.file(key,"cooling",{"site":{"value":"North","quote":"North chamber"},"setting":{"value":setting,"quote":f"{setting} C"}})
    return i
def score(mem):return {"can_store_unit":"unit" in mem.schema()["cooling"]["columns"]}
def go():
    ready,release=threading.Event(),threading.Event()
    m=cold_store()
    old=file(m,"prior-note","2026-09-01T00:00:00Z",4)
    original=explain_cell(m,old,"setting")["status"]
    def pause(trial):
        ready.set()
        if not release.wait(8):raise AssertionError("fixture scheduler missed trial boundary")
    with concurrent.futures.ThreadPoolExecutor(max_workers=1) as th:
        fut=th.submit(m.evolve,[NEW],pause,score)
        try:
            assert ready.wait(8)
            m.enable_cell_sources()
            # Probe a COPY via public filing/explanation APIs. No event is filed on the
            # original during the trial; enrollment alone must invalidate its stale copy.
            observer=m.copy()
            probe=file(observer,"observer-only","2026-09-01T12:00:00Z",5)
            before_return=explain_cell(observer,probe,"setting")["status"]=="exact_source"
            observer.db.close()
        finally:
            release.set()
        decision=fut.result(timeout=8)
    assert before_return
    rid=file(m,"service-note","2026-09-02T00:00:00Z",6)
    after=explain_cell(m,rid,"setting")
    result={"schema_trial":{"accepted":decision.accepted,"reason":decision.reason},
      "legacy_evidence_before":original,"legacy_evidence_after":explain_cell(m,old,"setting")["status"],
      "tracking_was_enabled_before_trial_returned":before_return,
      "after_trial_next_filing":{"value":after["filed_value"],"status":after["status"],"source":(after["supplier"] or {}).get("source_id"),"quote":(after["span"] or {}).get("quote"),"explanation":after["explanation"]},
      "run_scope":"only a fresh in-memory legacy layout, two threads, one forced interleaving; no live store or migration"}
    if not decision.accepted:
        retry=m.evolve([NEW],lambda trial:None,score)
        result["new_trial_after_rejection"]={"accepted":retry.accepted,"reason":retry.reason,"source_after_retry":(explain_cell(m,rid,"setting")["supplier"] or {}).get("source_id")}
    return result
if __name__=="__main__":print(json.dumps(go(),indent=2))
