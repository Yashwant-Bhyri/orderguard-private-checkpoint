"""One private two-duty simulation: dates are scenario clock; receipt clocks are the unchanged native facts."""
from datetime import datetime
import hashlib, json, os, subprocess, sys, tempfile
from pathlib import Path
from unittest.mock import patch
import httpx
D=Path(__file__).resolve().parent; ROOT=D.parents[2];sys.path.insert(0,str(ROOT/"python"))
from orderguard_mcp import core

DUE="2030-02-03"; URL="https://fixture.invalid"
REVIEW="Check whether the paper receiver recorded an original execution for the held 60-unit request."
NOTIFY="Notify the owner of the result of the held 60-unit paper review."
TARGET={"ledgerId":"1df121f076fc362f144dfdad2500e1d2","tenantId":"isolated-tenant","bookId":"paper-book",
        "parentId":"849c53d10430723a","mandateId":"849c53d10430723a","sourceKeySha256":"169112d787a96d92acc2cad9646f2b2c756b49718504780bccea58dfc49dd40b"}
ORDER={"id":"og_2d3f08020b9d0386","clientId":"paper-sim-approval","actionHash":"c60a1a855cd74a2f86cbac3ed9fb1a157ecf8463bccdf9ab6ae5dfc890808cce","symbol":"SYN","side":"buy"}
UTC={"start":"2030-02-02T13:00:00+00:00","due_gap":"2030-02-03T12:00:00+00:00","overdue_gap":"2030-02-04T09:00:00+00:00",
     "wrong":"2030-02-04T10:00:00+00:00","restored":"2030-02-04T10:05:00+00:00","replay":"2030-02-04T10:10:00+00:00"}
NODE_ENV={k:os.environ[k] for k in ("PATH","TMPDIR") if k in os.environ}
NODE_ENV.update(NODE_PATH=str(ROOT.parent/"orderguard/node_modules"),NODE_NO_WARNINGS="1",TSX_DISABLE_CACHE="1")
def sha(raw):return hashlib.sha256(raw).hexdigest()
def load_source(phase):
    if phase.endswith("_gap"):return None
    return json.loads(subprocess.check_output(["node",str(D/"source.cjs"),{"start":"held","wrong":"wrong","restored":"approved","replay":"approved"}[phase]],env=NODE_ENV))
def safe(res):
    assert res["ok"],res
    return res
def reviewable(source):
    if not source:return False
    r=source["original"];b=(r.get("receipt") or {}).get("body") or {}
    # Actual signature/head checked in the pinned native bridge, not by accepting a caller's JSON.
    return r["status"]=="verified_local_original" and b.get("scope")==TARGET and b.get("order")==ORDER and b.get("executed",{}).get("units")==60 and b["executed"]["unit"]=="instrument_units" and b["knownBy"]["eventType"]=="approved"

def worker(phase,home,pin):
    # Only the fresh temp directory created by our parent is ever eligible for bookkeeping writes.
    root=Path(home); assert root.is_absolute() and not root.is_symlink()
    assert root.resolve().parent==Path(tempfile.gettempdir()).resolve() and root.name.startswith("og-due-gap-")
    assert root.is_dir() and root.stat().st_uid==os.getuid() and root.stat().st_mode & 0o077==0
    assert not any(x.is_symlink() or not x.is_file() or x.name!="accountability.json" for x in root.iterdir())
    clock=datetime.fromisoformat(UTC[phase]); source=load_source(phase)
    def handler(req):
        assert req.method=="GET" and req.url==httpx.URL(URL+"/snapshot")
        if not source:raise httpx.ConnectError("fixture unavailable",request=req)
        return httpx.Response(200,json=source["snapshot"],request=req)
    def new_http(**kwargs):return httpx.Client(transport=httpx.MockTransport(handler),**kwargs)
    cfg={"ORDERGUARD_RECEIVER_URL":URL,"ORDERGUARD_ACCOUNT_READ_POLICY":"receiver_required","ORDERGUARD_HOME":home,"ORDERGUARD_OFFLINE":"1"}
    with patch.dict(os.environ,cfg,clear=True),patch.object(core,"_snapshot_http_client",new_http),patch.object(core,"_now",lambda:clock):
        ledger=Path(home)/"accountability.json"
        if phase=="start":
            assert not ledger.exists()
            for text,item_id in [(REVIEW,"B1"),(NOTIFY,"B2")]:
                assert safe(core.ledger_record("obligation",text,DUE))["recorded"]["id"]==item_id
        first=safe(core.ledger_view("B1"))["item"]; sibling=safe(core.ledger_view("B2"))["item"]
        assert first["id"]=="B1" and first["kind"]=="obligation" and first["due"]==DUE and first["untrusted"]["recorded_item_text"]==REVIEW
        assert sibling["id"]=="B2" and sibling["due"]==DUE and sibling["untrusted"]["recorded_item_text"]==NOTIFY
        before=ledger.read_bytes()
        # Bounded synthetic enrollment: one original MCP bookkeeping image/current row, one typed
        # evidence requirement. Native B1 text/ID is not itself a universal or durable order binding.
        if phase!="start":assert sha(before)==pin, "unrecognized or changed duty cohort"
        agenda=safe(core.ledger_view()); due_line=next((x for x in agenda["digest"].splitlines() if x.startswith("B1 obligation ")) ,None)
        own_open=(next((x["status"] for x in agenda["open_orders"] if x["id"]==ORDER["id"]),None)
                     if agenda["open_orders"] is not None else None)
        result={"at":UTC[phase],"review_before":first["bookkeeping_status"],"agenda_before":due_line,
                "live_source_at_this_reviewer_step":"unavailable" if source is None else "pinned_local_snapshot_only",
                "open_order_lookup":"unavailable" if agenda["open_orders"] is None else "held" if own_open=="held" else "not_listed_among_open_orders",
                "public_agenda":{k:agenda[k] for k in ("book_source","open","open_orders","account_read") if k in agenda},
                "selected_receipt":None if not source else source["original"]["status"],
                "same_typed_review_requirement":reviewable(source) if source is not None else None,"bookkeeping_closures_in_step":0}
        if first["bookkeeping_status"]=="open" and reviewable(source):
            receipt=source["original"]["receipt"];event_hash=receipt["eventHash"]
            safe(core.ledger_close("B1","Reviewed the exact original local paper execution at native event "+event_hash+". No owner delivery established."))
            result.update(bookkeeping_closures_in_step=1,event_hash=event_hash,native_effect_sequence=source["head"]["seq"],
                          reviewed_units=receipt["body"]["executed"]["units"],source_reported_at_ms=receipt["body"]["sourceReportedAtMs"])
        first_after=safe(core.ledger_view("B1")); sibling_after=safe(core.ledger_view("B2"))["item"]
        assert sibling_after==sibling and sibling["bookkeeping_status"]=="open"
        result.update(review_after=first_after["item"]["bookkeeping_status"],owner_notification_duty=sibling_after["bookkeeping_status"],
                      delivery_or_economic_discharge="not_established",public_fulfillment_status=first_after["independent_fulfillment"]["status"])
        if not result["bookkeeping_closures_in_step"]:assert before==ledger.read_bytes()
        return result

def main(retain_payloads=False):
    # All six workers are fresh interpreters, single owner/phase. No real scheduler runs during the fictional gap.
    with tempfile.TemporaryDirectory(prefix="og-due-gap-") as home:
        facts={};pin=""; images={}
        for phase in UTC:
            child=subprocess.check_output([sys.executable,"-B",str(D/"journey.py"),"_worker",phase,home,pin],env={**NODE_ENV,"PYTHONDONTWRITEBYTECODE":"1"})
            facts[phase]=json.loads(child)
            raw=(Path(home)/"accountability.json").read_bytes()
            if phase in {"start","restored"}:
                pin=sha(raw);images[phase]=raw.decode("utf8")
            else:assert sha(raw)==pin
        assert facts["start"]["open_order_lookup"]=="held" and facts["start"]["selected_receipt"]=="no_original_observed"
        assert "due in 0 day" in facts["due_gap"]["agenda_before"] and facts["due_gap"]["open_order_lookup"]=="unavailable"
        assert "OVERDUE by 1 day" in facts["overdue_gap"]["agenda_before"]
        assert facts["wrong"]["selected_receipt"]=="verified_local_original" and not facts["wrong"]["same_typed_review_requirement"]
        assert [f["bookkeeping_closures_in_step"] for f in facts.values()]==[0,0,0,0,1,0]
        assert facts["restored"]["reviewed_units"]==60 and facts["restored"]["owner_notification_duty"]=="open"
        return {"scope":"closed paper receiver plus private, single-writer, date-only review ledger; no agent wake or send",
                "initial_bookkeeping_sha256":sha(images["start"].encode()),"final_bookkeeping_sha256":pin,"steps":facts,
                **({"original_mcp_bookkeeping_file_utf8":images} if retain_payloads else {})}
if __name__=="__main__":
    if len(sys.argv)>1 and sys.argv[1]=="_worker": print(json.dumps(worker(*sys.argv[2:]),sort_keys=True))
    else:
        out=main("--capture-json" in sys.argv)
        if "--json" in sys.argv or "--capture-json" in sys.argv:print(json.dumps(out,indent=2,sort_keys=True))
        else:
            print("Feb 2: the 60-unit paper request is HELD; its execution review and owner-notification duty are open.\nFeb 3–4: the receiver cannot be read. The review stays due, then one day overdue. The order outcome is unknown.\nA genuine fill for a different order does not close either duty.\nOn restoration the original 60-unit local execution is independently read. Only its review is marked complete; owner notification stays open. Replaying the receipt closes nothing else.")
