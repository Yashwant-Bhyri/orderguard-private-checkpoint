"""One local reader integration, through the checked-in Python broker and real MCP pre-send tool."""
import argparse, json, os, sys
from unittest.mock import patch
from fence import MEDIA, Mount, ROOT
sys.path.insert(0,str(ROOT/"python"))
import httpx
from orderguard_guard.receiver_client import Receiver
from orderguard_guard.broker import ReceiverPaperBroker, SnapshotUnavailable
from orderguard_mcp import core

URL="https://paper.invalid"; A="og_fd466ef7b18cb55c"; B="og_6b44fb430945f7ae"
def consume(transport,wanted,session_order):
    calls=[]
    def get(req):
        assert req.method=="GET" and req.url.path=="/snapshot"
        calls.append(req.method)
        return transport(req)
    with httpx.Client(transport=httpx.MockTransport(get),trust_env=False) as http:
        # Real unmodified high-level clients use the default Accept: */* and their default retry policy.
        rx=Receiver(URL,client=http,sleep=lambda _:None)
        broker=ReceiverPaperBroker(rx,starting_cash=100000)
        def measured(method):
            try:return {"available":True,"value":method()}
            except SnapshotUnavailable as e:return {"available":False,"code":e.code}
        state=core._State()
        state.orders.append(dict(session_order)) # an explicitly injected stale local cache, not receiver evidence
        with patch.dict(os.environ,{"ORDERGUARD_RECEIVER_URL":URL},clear=True),patch.object(core,"_S",state),patch.object(core,"_receiver_factory",lambda _:rx):
            account={"positions":measured(broker.positions),"cash":measured(broker.cash)}
            try:
                book,source=core._trusted_book()
                projected={"source":source,"positions":book.positions}
            except core.ToolInputError as e:projected={"unavailable":str(e)}
            report=core.check_owner_message("Order "+wanted+" filled.",final=False)
        public=({"ok":True,"book_source":report["book_source"],"whole_report_support":report["whole_report_support"]["status"],
                 "receiver_read":report["evidence"]["receiver_read"]}
                if report["ok"] else {"ok":False,"error":report["error"]})
        return {"sdk":account,"mcp_native_projection":projected,"mcp_public_report":public,"snapshot_get_attempts":len(calls)}
def raw(m,accept=None):
    with httpx.Client(transport=httpx.MockTransport(m),trust_env=False) as c:
        res=c.get(URL+"/snapshot",headers={"Accept":accept} if accept else {})
        assert res.headers.get("Cache-Control")=="private, no-store" and res.headers.get("Vary")=="Accept"
        return {"http":res.status_code,"content_type":res.headers["content-type"],"body":res.json()}
def run():
    alpha,beta,stale=Mount("review"),Mount("clean"),Mount("stale")
    # Separate installed mounts for separate principals; HTTP inputs remain identical and cannot route across tenants.
    session={"id":A,"ticker":"SYN","side":"buy","qty":16,"status":"filled","fill_date":"2031-03-04","fill_price":10}
    bad=consume(alpha,A,session);good=consume(beta,B,session)
    legacy=raw(alpha);aware=raw(alpha,MEDIA);unknown=raw(stale,MEDIA)
    def net_down(req):raise httpx.ConnectError("offline control",request=req)
    outage=consume(net_down,A,session)
    s=bad["sdk"]; assert [s[k] for k in ("positions","cash")]==[{"available":False,"code":"missing_order_list"}]*2
    assert bad["snapshot_get_attempts"]==4 and bad["mcp_public_report"]["ok"] is False
    assert "unavailable" in bad["mcp_native_projection"] and good["mcp_native_projection"]=={"source":"receiver","positions":{"SYN":40}}
    assert good["sdk"]["positions"]["value"]=={"SYN":40} and good["sdk"]["cash"]["value"]==99600
    assert good["mcp_public_report"]["whole_report_support"]=="supported_in_scope"
    assert outage["mcp_native_projection"]=={"source":"session (receiver unreachable)","positions":{"SYN":16}}
    assert outage["mcp_public_report"]["whole_report_support"]=="not_fully_supported"
    assert legacy["http"]==409 and "orders" not in legacy["body"] and aware["http"]==200 and aware["content_type"]==MEDIA
    assert aware["body"]["nativeOriginal"]["units"]==16 and aware["body"]["sourceProposal"]["units"]==15 and aware["body"]["booking"] is None
    assert "orders" not in aware["body"] and "cash" not in aware["body"] and "positions" not in aware["body"]
    assert unknown["http"]==409 and unknown["body"]["reason"]=="source_cut_unverified"
    assert raw(alpha,"application/vnd.orderguard.paper-correction-review+json;version=2")["http"]==406
    return {"protocol":"og.scoped-paper-fence-witness/1","fenced_legacy":bad,"clean_independent_legacy":good,
        "old_mcp_fallback_on_genuine_transport_exception_negative_control":outage,
        "legacy_fence_reply":legacy,"aware_review_only_reply":aware,"stale_cut_aware_reply":unknown,
        "variant_note":"physically distinct clean scope; same request path/media on separately provisioned transports; no credential or network test"}
if __name__=="__main__":
    ap=argparse.ArgumentParser();ap.add_argument("--json",action="store_true");args=ap.parse_args()
    r=run()
    if args.json:print(json.dumps(r,sort_keys=True,indent=2))
    else:
        print("Affected book: legacy holdings and cash unavailable; MCP did not fall back to its stale session or certify the report.")
        view=r["aware_review_only_reply"]["body"]
        print(f"Review-aware read: original {view['nativeOriginal']['units']} units; source later proposed {view['sourceProposal']['units']}. No correction booked, no current account projection.")
        s=r["clean_independent_legacy"]["sdk"]
        print(f"Independent paper book: {s['positions']['value']['SYN']} SYN; paper cash USD {s['cash']['value']:,.2f} on USD 100,000 opening. Named fill remains checkable.")
        print("Limit: on actual transport loss MCP can still read old session rows. This candidate fences a delivered response, not an unavailable server or unaudited client.")
