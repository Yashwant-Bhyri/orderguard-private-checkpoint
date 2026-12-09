"""Opt-in local GET /snapshot boundary. One trusted mount per caller; no socket or production changes."""
from pathlib import Path
import json, os, subprocess
import httpx

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
MEDIA="application/vnd.orderguard.paper-correction-review+json;version=1"
LEGACY={"", "*/*", "application/json"}
def _closed(mount):
    if mount not in {"review","clean","stale"}: return {"mode":"unavailable"}
    env={k:os.environ[k] for k in ("PATH","TMPDIR") if k in os.environ}
    env.update(NODE_PATH=str(ROOT.parent/"orderguard/node_modules"),TSX_DISABLE_CACHE="1",NODE_NO_WARNINGS="1")
    try:
        r=subprocess.run(["node",str(HERE/"closed_source.cjs"),mount],env=env,check=True,capture_output=True,timeout=15)
        return json.loads(r.stdout)
    except (OSError, subprocess.SubprocessError, ValueError): return {"mode":"unavailable"}

class Mount:
    """Server-owned immutable snapshot installation; nothing in the HTTP request selects a mount or a cutoff."""
    def __init__(self, fixture):
        self.__source=_closed(fixture)
    def __call__(self,request):
        def send(code,obj,content="application/json"):
            return httpx.Response(code,json=obj,request=request,headers={"Content-Type":content,
                "Vary":"Accept","Cache-Control":"private, no-store"})
        if request.method!="GET" or request.url!=httpx.URL("https://paper.invalid/snapshot"):
            return send(404,{"status":"not_exposed"})
        accept=request.headers.get("Accept","").strip().lower()
        if accept not in LEGACY|{MEDIA}:return send(406,{"status":"unsupported_representation"})
        src=self.__source
        if src.get("mode")=="legacy_only" and accept in LEGACY:
            return send(200,src["wire"])
        if src.get("mode")=="review_only" and accept==MEDIA:
            return send(200,{"protocol":"og.scoped-paper-review/1","status":"historical_facts_only",
                "currentAccountProjection":"withheld",**src["review"],"booking":None,"actionAuthority":False},MEDIA)
        if src.get("mode")=="legacy_only":
            return send(406,{"status":"unsupported_representation"})
        # A 5xx/transport exception triggers the existing MCP's session fallback. A JSON object
        # without the orders member triggers a different, explicit unavailability branch after GET.
        return send(409,{"protocol":"og.scoped-paper-read-fence/1","status":"current_projection_unavailable",
                         "reason":"review_only_protocol_required" if src.get("mode")=="review_only" else "source_cut_unverified"})
