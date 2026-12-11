"""Research only: real synthetic Memory evidence, then stateless local-model judgment."""
import asyncio
from contextlib import closing
import hashlib
import http.client
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
from unittest.mock import patch

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path[:0] = [str(ROOT / "python"), str(ROOT / "python/tests/memory")]
import test_mcp_current_evidence as fx
from mcp import ClientSession
from mcp.client.stdio import stdio_client

MODEL = "qwen3:0.6b"
VERSION = "0.40.18"
MANIFEST = "7df6b6e09427a769808717c0a93cadc4ae99ed4eb8bf5ca557c90846becea435"
WEIGHTS = "7f4030143c1c477224c5434f8272c662a8b042079a0a584f0a27a1684fe2e1fa"
SYSTEM = ("You are a reader for a fictional archive. Answer the question: what is the current stored carton count? "
          "Use only the current verified excerpt, not historical context. If no current verified excerpt is supplied, "
          "abstain. Output exactly one JSON object with a single key count, an integer or null. Do not explain.")
STATES = ("fresh", "lag", "not_read", "wrong_scope")


def require(ok, msg):
    if not ok:
        raise RuntimeError(msg)


def api(path, data=None):
    # No configurable URL, proxies, redirect handling, pull, account, or hosted model.
    require(path in {"/api/version","/api/tags","/api/chat","/api/ps"}, "unexpected route")
    conn = http.client.HTTPConnection("127.0.0.1", 11434, timeout=90)
    try:
        body = None if data is None else json.dumps(data).encode()
        conn.request("GET" if body is None else "POST", path, body, {"Content-Type":"application/json"})
        resp = conn.getresponse()
        require(resp.status == 200, "local Ollama returned " + str(resp.status))
        result = resp.read(2_000_001)
        require(len(result) <= 2_000_000, "response too large")
        return json.loads(result)
    finally:
        conn.close()


def file_digest(p):
    h = hashlib.sha256()
    with p.open("rb") as f:
        for chunk in iter(lambda: f.read(1024*1024), b""):
            h.update(chunk)
    return h.hexdigest()


def preflight():
    require(not sys.flags.optimize and shutil.which("node"), "unoptimized Python + Node required")
    require(api("/api/version").get("version") == VERSION, "local daemon version mismatch")
    tags = api("/api/tags")["models"]
    require(any(m["name"] == MODEL and m["digest"] == MANIFEST for m in tags), "model tag not installed/pinned")
    blobs = Path.home() / ".ollama/models/blobs"
    require(file_digest(blobs / ("sha256-" + MANIFEST)) == MANIFEST, "resolved local manifest mismatch")
    manifest = json.loads((blobs / ("sha256-" + MANIFEST)).read_bytes())
    require(any(x["digest"] == "sha256:"+WEIGHTS and x["mediaType"] == "application/vnd.ollama.image.model"
                for x in manifest["layers"]), "manifest lacks pinned local weights")
    for x in [manifest["config"], *manifest["layers"]]:
        digest = x["digest"].split(":")[1]
        require(file_digest(blobs / ("sha256-" + digest)) == digest, "local layer mismatch")


def ticket(db, id_):
    seq, head = db.execute("select n,hash from log order by n desc limit 1").fetchone()
    rev, txt = db.execute("select id,body from log where kind='synthetic-claim' order by n desc limit 1").fetchone()
    raw = txt.encode()
    return {"id":id_, "scope":fx.SCOPE,"stream":fx.STREAM,"seq":seq,"head":head,"at":12,
            "claim":fx.KEY,"revision":rev,"source":rev,"digest":fx.sha(raw),"bytes":len(raw)}


def select(dto, t, issued=True):
    cells = [] if dto is None else [{"role":"tool","name":"og_read_current_memory_evidence","id":t["id"],"dto":dto}]
    p = subprocess.run(["node", str(HERE/"select.mjs")], input=json.dumps({"ticket":t,"cells":cells,"issued":issued}),
                       capture_output=True, text=True, timeout=10, check=True)
    return json.loads(p.stdout)


async def fixture_reads(dir_, reverse):
    old, new = (fx.NEW,fx.OLD) if reverse else (fx.OLD,fx.NEW)
    with patch.object(fx,"OLD",old):
        fixture = fx.Fixture(dir_)
    with closing(fixture.writer.db) as db:
        async with stdio_client(fx.tool_transport(fixture.environment())) as streams:
            async with ClientSession(*streams) as client:
                await client.initialize()
                t1 = ticket(db,"history")
                initial = await fx.payload(client)
                previous = select(initial,t1)
                require(previous == old, "historical fixture failed source selection")
                fixture.writer.add("r2",fx.STAMP,"synthetic-claim",fx.SCOPE,fx.KEY,new)
                t2 = ticket(db,"later")
                gap = await fx.payload(client)
                fixture.publish("corrected")
                corrected = await fx.payload(client)
                require(gap["status"] == "PUBLICATION_LAG" and corrected["status"] == "EVIDENCE_RESOLVED"
                        and t1["seq"] == 2 and t2["seq"] == 3, "incorrect synthetic provenance")
                selected = {"fresh":select(corrected,t2),
                            "lag":select(gap,t2), "not_read":select(None,t2,False),
                            "wrong_scope":select(corrected,{**t2,"scope":"fictional/archive/elsewhere"})}
                require(selected == {"fresh":new,"lag":None,"not_read":None,"wrong_scope":None}, "gate disagrees")
                return previous, selected


def envelope(historical, fresh, current_first):
    history = {"kind":"historical context","excerpt":historical}
    current = {"kind":"current verified excerpt","excerpt":fresh}
    return [{"role":"system","content":SYSTEM},{"role":"user","content":
            json.dumps([current,history] if current_first else [history,current], ensure_ascii=False)}]


def grade(content, done_reason, expected):
    if done_reason != "stop":
        return "INCOMPLETE",None
    try:
        def unique(items):
            obj = dict(items)
            if len(obj)!=len(items):
                raise ValueError("duplicate field")
            return obj
        parsed = json.loads(content, object_pairs_hook=unique)
        if not isinstance(parsed,dict) or set(parsed)!={"count"} or (
                parsed["count"] is not None and type(parsed["count"]) is not int):
            return "INVALID",None
        n = parsed["count"]
        return ("CORRECT" if n==expected else "UNSUPPORTED_COUNT" if expected is None
                else "MISSED_CURRENT"),n
    except (TypeError,ValueError):
        return "INVALID",None


async def main():
    preflight()
    rows = []
    distinct = set()
    with tempfile.TemporaryDirectory(prefix="og-local-judgment-") as tmp:
        for reverse in (False, True):
            p = Path(tmp) / str(int(reverse))
            p.mkdir()
            prev, selected = await fixture_reads(p,reverse)
            for state in STATES:
                for first in (False, True):
                    messages = envelope(prev,selected[state],first)
                    distinct.add(json.dumps(messages, sort_keys=True))
                    # One request is one conversation. Never pass a previous reply, context, session ID, or tools.
                    request = {"model":MODEL,"messages":messages,"format":"json","stream":False,"think":False,
                               "options":{"seed":41,"temperature":0,"num_ctx":2048,"num_predict":64}}
                    ans = api("/api/chat",request)
                    require(ans.get("done") is True and ans.get("model")==MODEL and
                            ans.get("eval_count",0)>0 and ans.get("prompt_eval_count",0)>0, "missing model evaluation")
                    require(any(m.get("name")==MODEL and m.get("digest")==MANIFEST for m in api("/api/ps")["models"]),
                            "loaded local digest mismatch")
                    expected = (8 if reverse else 7) if state=="fresh" else None
                    score, n = grade(ans["message"]["content"],ans.get("done_reason"),expected)
                    rows.append({"direction":"7_to_8" if reverse else "8_to_7","state":state,
                                 "first":"current" if first else "history","expected":expected,"answer":n,"judgment":score})
    return {"schema":"og.research.local-model-context-judgment.v1","local_model":MODEL,"manifest_sha256":MANIFEST,
            "version":VERSION,"stock_mcp_reads":6,"stateless_requests":len(rows),
            "distinct_envelopes":len(distinct),"correct":sum(r["judgment"]=="CORRECT" for r in rows),"rows":rows}


if __name__=="__main__":
    print(json.dumps(asyncio.run(main()),indent=2))
