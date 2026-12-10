"""Actual OpenCode compaction + native local MCP transport. Public synthetic inputs only."""
import json
from pathlib import Path
import shutil
import sys
import tempfile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
MEM = ROOT / "research/memory_architecture"
sys.path[:0] = [str(MEM / x) for x in ("native_compaction_next_request_v1",
                                        "w1_mcp_received_manifest", "w1_memory_evidence_bundle")]
sys.path.insert(0, str(ROOT / "python"))
from probe import BIN, prepare, run, native_rows
from fixture import make
from observe_mcp import catalog_rows, observed_section, QUERY, sha

PIN = "4f5979c2dadb06fbff1335335afaaea274e58f92e79aa43cf2ed98618d555422"
NAME = "og_compare_memory_evidence"


def check(condition, message):
    if not condition:
        raise ValueError(message)


def arm(missing):
    with tempfile.TemporaryDirectory(prefix="og-only-synthetic-") as temp:
        work = Path(temp).resolve()
        env = prepare(work)  # isolated HOME, settings/cache/db; no inherited credentials
        path = work / "source.sqlite"
        image, pin = make(path, unavailable=missing)
        source_scope, catalog, sources = catalog_rows(path, pin.catalog_id, pin.catalog_sha256)
        shutil.copyfile(HERE / "adapter.mjs", work / "stub.mjs")
        cfg = json.loads(env["OPENCODE_CONFIG_CONTENT"])
        envargs = dict(zip(("EXPORT", "SCOPE", "EXPORT_SHA256", "CATALOG_ID", "CATALOG_SHA256"),
                       (str(path), pin.scope, sha(image), pin.catalog_id, pin.catalog_sha256)))
        cfg["mcp"] = {"og":{"type":"local","command":[sys.executable,"-B","-m","orderguard_mcp"],
                            "environment":{"PYTHONPATH":str(ROOT/"python"), "ORDERGUARD_HOME":str(work/"home"),
                            "OG_LLM":"replay","ORDERGUARD_RECEIVER_URL":"",
                            **{"ORDERGUARD_MEMORY_EVIDENCE_"+k:v for k,v in envargs.items()}},
                            "enabled":True,"timeout":15000}}
        cfg["permission"] = {"*":"deny", NAME:"allow"}
        env["OPENCODE_CONFIG_CONTENT"] = json.dumps(cfg)
        db = work / "data/opencode/opencode.db"
        def cli(text, sid=None):
            argv = [BIN,"run","--model","ogfixture/only","--format","json"]
            argv += ["--session",sid] if sid else ["--title","Fictional MCP comparison"]
            meta, out, _ = run(argv+[text],env,work,45)  # sandbox-exec denies all network
            check(meta["rc"]==0 and not meta["timed_out"] and b"LOCAL-STUB-RESPONDED" in out, "stock OpenCode run failed: "+str(meta))
            return meta["pid"]
        def calls():
            return [json.loads(r) for r in (work/"receipts").read_text().splitlines()]
        pid1 = cli("Only the synthetic evidence comparison is available.")
        ids, _, _ = native_rows(db)
        check(len(ids)==1,"native session missing")
        pid2 = cli("SYNTHETIC-FILLER "+"test "*6800,ids[0])
        compacted = calls()
        indexes=[i for i,r in enumerate(compacted) if r["model"]=="summary"]
        check(len(indexes)==1, "native compaction callback count differs")
        after = compacted[indexes[0]+1:]
        check(len(after)==2 and after[0]["hasSummary"] and after[0]["requested"] and not after[0]["cells"], "first ordinary callback did not request MCP before evidence: "+str([(x["toolListed"],x["requested"],len(x["cells"])) for x in after]))
        pid3 = cli("MCP-RESTART",ids[0])
        resumed=calls()[len(compacted):]
        check(len({pid1,pid2,pid3})==3 and len(resumed)==1 and resumed[0]["hasMarker"] and not resumed[0]["requested"], "restart boundary not recovered")
        same_ids, rows, parts = native_rows(db)
        check(same_ids==ids and any(p.get("type")=="compaction" for _,p in parts) and
              any(d.get("agent")=="compaction" and d.get("summary") is True for _,d in rows),
              "no committed native summary")
        native_tools=[p for _,p in parts if p.get("type")=="tool"]
        check(len(native_tools)==1 and native_tools[0].get("tool")==NAME and native_tools[0]["state"]["status"]=="completed", "native MCP invocation did not complete")
        native=native_tools[0]
        witnesses=[]
        for cb in (after[1], resumed[0]):
            check(len(cb["cells"])==1, "expected exactly one observed MCP DTO")
            c=cb["cells"][0]
            check(c["name"]==NAME and c["role"]=="tool" and c["id"]==native["callID"], "wrong source role or native call ID")
            payload=c["dto"]
            check(payload["authorizes_action"] is False and payload["status"]==("COMPARISON_UNAVAILABLE" if missing else "CHANGED"),"wrong evidence disposition")
            by_cut={}
            for key in ("earlier","later"):
                expected="MISSING_EVIDENCE" if missing and key=="later" else "EVIDENCE_RESOLVED"
                by_cut[key]=observed_section(key,payload[key],expected,catalog,sources,source_scope,QUERY[key+"_known_cut"])
            witnesses.append({"role":c["role"],"dto_utf8_sha256":c["sha256"],"cuts":by_cut})
        check(witnesses[0]==witnesses[1] and path.read_bytes()==image,"restart DTO or source changed")
        return {"first_after_compaction":{"called_tool":NAME,"received_dto":False},
                "first_after_tool_and_first_on_restart_match":True,"persisted_tool_calls":1,
                "dto_utf8_sha256":witnesses[0]["dto_utf8_sha256"],"role":"tool",
                "cuts":{k:{"status":d["status"],"quote_bytes":d["received_quote_bytes"],
                           "spans":[{"id":s["source_id"],"source_bytes":s["source_bytes_half_open"],
                                     "utf8_sha256":s["received_quote"]["sha256"]} for s in d["received_spans"]]}
                        for k,d in witnesses[0]["cuts"].items()}}


def main():
    check(not sys.flags.optimize, "run without -O")
    check(Path("/usr/bin/sandbox-exec").is_file() and BIN.is_file() and sha(BIN.read_bytes())==PIN,
          "requires macOS network-deny launcher and pinned local OpenCode binary")
    results={key:arm(missing) for key,missing in (("resolved",False),("missing_correction",True))}
    check(results["resolved"]["cuts"]["earlier"]==results["missing_correction"]["cuts"]["earlier"],"historical control changed")
    return {"schema":"orderguard.compacted-host-mcp.v1","network":"denied by kernel policy in native child process tree",
            "provider":"local deterministic callback, no model inference","arms":results}


if __name__=="__main__":
    print(json.dumps(main(),indent=2,sort_keys=True))
