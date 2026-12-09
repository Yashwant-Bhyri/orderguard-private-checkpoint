"""Two independent actual read-only witnesses; no authority, loss of uncertainty or trading linkage."""
import argparse,hashlib,json,os,subprocess,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[2]
PAPER=HERE.parent/"w1_g1_vertical_slice/artifacts-run2/paper.sqlite"
MEMROOT=HERE.parent/"w1_memory_evidence_bundle"
MEM=MEMROOT/"observed/native-memory.sqlite"
MEM_SCOPE="fictional/tenant-A/book-A"
MEM_PIN="3e8ff4685185d0877fa07789092a7f54de811ec46b990735017e31d67b9297a9"
CAT_PIN="fd2854f5c7d6588186fdf6b2c6a2e1aea947db6964cf0ec55cf2ab8e34c70ff9"
PAPER_PIN="d9a7d2bb9931837bd6a5838c0c91d72ed44293fcc3ca402e65238961c1deb7ac"

def require(ok,why):
    if not ok:raise ValueError(why)
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
def closed(f,expected):
    require(f.is_file() and not f.is_symlink() and all(not Path(str(f)+s).exists() for s in ("-wal","-shm","-journal")),"expected closed synthetic snapshot without sidecars")
    require(sha(f)==expected,"independently configured fixture digest mismatch")
def run(cmd,message=""):
    env={k:v for k,v in os.environ.items() if k in ("PATH","TMPDIR","LANG")}
    env["PYTHONDONTWRITEBYTECODE"]="1"
    p=subprocess.run(cmd,input=message,capture_output=True,text=True,timeout=10,cwd=ROOT,env=env)
    require(p.returncode==0,"fixture witness failed: "+p.stderr[:400])
    return json.loads(p.stdout)
def memory(key,cut,catalog=True):
    cmd=[str(ROOT/".venv/bin/python"),"-B",str(MEMROOT/"witness.py"),"inspect",str(MEM),"--scope",MEM_SCOPE,
         "--snapshot-pin",MEM_PIN,"--key",key,"--valid","50","--known",str(cut)]
    if catalog:cmd+=["--catalog-id","manifest/fictional/preview-v1","--catalog-pin",CAT_PIN]
    r=run(cmd)
    require(r.get("authorizes_action") is False and r.get("native_bitemporal_coverage")=="NOT_REPRESENTED","unsafe or incompatible memory response")
    return r
def report():
    closed(PAPER,PAPER_PIN);closed(MEM,MEM_PIN)
    req=dict(v="og-paper-shadow/1",tenant="T",book="A",mandate_id="g1a-synthetic-A",client_order_id="O1",
             action={"symbol":"SYN","side":"buy","quantity":6,"limit_price":100})
    paper=run(["node",str(ROOT/"receiver/bridge/paper-v2-shadow.mjs"),"--snapshot",str(PAPER),"--sha256",PAPER_PIN,
               "--read-scope",str(HERE/"fixture-read-scope.json")],json.dumps(req)+"\n")
    require(paper["mode"]=="shadow_read_only" and paper["admission"]=="HOLD" and paper["grants_authority"] is False and paper["new_effect"] is False,"unsafe or incompatible paper response")
    past=memory("brief",14);latest=memory("brief",20);missing=memory("not-in-catalog",20);uncovered=memory("brief",20,False)
    for r,label,expected in [(past,"v1","900"),(latest,"v2","450")]:
        require(r["status"]=="EVIDENCE_RESOLVED" and r["preview_evidence_ready"] and r["scope"]==MEM_SCOPE,"memory lookup not supported")
        require(r["proofs"][0]["key"]=="probe" and r["proofs"][0]["revision"]==label and r["proofs"][0]["quote"]==expected,"unexpected fixture evidence")
    require([missing["status"],uncovered["status"]]==["MISSING_EVIDENCE","NATIVE_BITEMPORAL_CATALOG_NOT_REPRESENTED"] and all(not r["proofs"] and not r["preview_evidence_ready"] for r in (uncovered,missing)),"missing must stay missing")
    event=paper["original_economic_event"];curr=paper["current_disposition"]
    require(event["type"]=="held" and event["notional_cents"]==60000 and curr["native_status"]=="cancelled" and curr["order_residual_reserved_cents"]==0,"unexpected paper fixture")
    require(paper["original_delivery"] is None and paper["original_decision_response"] is None,"unexpected delivery claim")
    closed(PAPER,PAPER_PIN);closed(MEM,MEM_PIN)
    return {"version":"og-review-two-observations/1","status":"observed_separate_fixtures","authorizes_action":False,"shared_authority_proved":False,
            "causal_link_between_paper_and_memory":None,"joint_time_cut":None,"new_reservation":False,"source_snapshots_unchanged":True,
            "paper":{"scope":{"tenant":req["tenant"],"book":req["book"],"mandate":req["mandate_id"]},"fixture_sha256":PAPER_PIN,"witness":paper},
            "memory":{"scope":MEM_SCOPE,"fixture_sha256":MEM_PIN,"catalog_sha256":CAT_PIN,
                      "same_valid_at":50,"known_14":past,"known_20":latest,"requested_claim_absent":missing,"catalog_pin_withheld":uncovered}}
def render(d):
    r=d["paper"]["witness"];m=d["memory"];a=r["original_economic_event"];c=r["current_disposition"]
    before=m["known_14"]["proofs"][0];after=m["known_20"]["proofs"][0]
    return f"""# What the reviewers could actually establish

**Paper order O1.** At event {a['seq']}, the synthetic A ledger recorded a ${a['notional_cents']/100:,.2f} hold. The same paper ledger now records that order as locally {c['native_status']}, with ${c['order_residual_reserved_cents']/100:,.2f} still reserved **for O1**. That doesn't establish that any owner received a notice, or what the original response bytes said.

**Separate Memory fixture.** For the same effective tick {m['same_valid_at']}, the pinned catalog showed the sensor reading “{before['quote']}” at knowledge cut {m['known_14']['known_cut']} (source {before['source_id']}, revision {before['revision']}). At cut {m['known_20']['known_cut']} the corrected reading was “{after['quote']}” (source {after['source_id']}, revision {after['revision']}). The earlier view didn't silently acquire the correction. These are literal fixture readings, not prices or spending limits.

**When the evidence is missing.** An unlisted claim returned `{m['requested_claim_absent']['status']}` with no evidence. With the catalog pin withheld, even a known claim had no supported two-time lookup. Neither result means zero or approved.

The paper scope (T/A, mandate g1a-synthetic-A) and the Memory scope ({m['scope']}) are separate. Nothing shows that the sensor correction caused the cancellation. There is no common authority or time cut. Both files remained unchanged; no order or reservation was created."""
if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--format",choices=["story","json"],default="story");a=p.parse_args()
    try:d=report()
    except (ValueError,KeyError,TypeError,OSError,subprocess.SubprocessError) as e:
        print(json.dumps({"status":"demo_unavailable","authorizes_action":False,"reason":str(e)}),file=sys.stderr);raise SystemExit(2)
    print(render(d) if a.format=="story" else json.dumps(d,indent=2,ensure_ascii=False))
