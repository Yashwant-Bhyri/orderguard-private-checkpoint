"""Read-only observation helpers. No order, source signer, correction writer, or network client."""
from __future__ import annotations
import contextlib, hashlib, json, os, shutil, sqlite3, subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
EXPECTED_PIN = "edbbc2a2ad0cbc3fa682d2786db52f3ef191570ac06088233c74ad3a63a2b4fd"

def sha(data):
    return hashlib.sha256(data).hexdigest()

def file_pin(path):
    return sha(path.read_bytes())

def economic_rows(path):
    """Exact closed native paper cut. Do not present derived balances as account reads."""
    path=path.resolve(strict=True)
    if any(Path(str(path)+suffix).exists() for suffix in ("-wal","-shm","-journal")):
        raise ValueError("not a closed native file")
    initial=file_pin(path)
    with contextlib.closing(sqlite3.connect(path.as_uri()+"?mode=ro&immutable=1",uri=True)) as conn:
        conn.row_factory=sqlite3.Row
        conn.execute("PRAGMA query_only=ON")
        conn.execute("PRAGMA trusted_schema=OFF")
        if conn.execute("PRAGMA quick_check").fetchone()[0]!="ok":
            raise ValueError("native source failed read integrity")
        orders=[dict(row) for row in conn.execute("SELECT order_id,client_order_id,symbol,side,quantity,status,fill_price,notional_cents FROM orders ORDER BY seq")]
        events=[dict(row) for row in conn.execute("SELECT seq,type,order_id,hash FROM events ORDER BY seq")]
    assert initial==file_pin(path)
    return {"sha256":initial,"paper_rows":orders,"chain":events}

def capture(argv,*,deny=(),cwd=None,valid_exits=(0,)):
    """Disallow all writes and network in the entire actual reader process tree."""
    # Explicit runtime configuration, no ambient API credentials or SQLite handles.
    node=Path(shutil.which("node") or "/usr/bin/false").resolve()
    env={"PATH":str(node.parent)+":/usr/bin:/bin","NODE_PATH":str(ROOT.parent/"orderguard"/"node_modules"),
         "TSX_DISABLE_CACHE":"1","PYTHONDONTWRITEBYTECODE":"1","LANG":"C"}
    rules="(version 1)(allow default)(deny network*)(deny file-write*)"
    for path in deny:
        rules+="(deny file-read* (subpath "+json.dumps(str(path.resolve()))+"))"
    with subprocess.Popen(["/usr/bin/sandbox-exec","-p",rules]+list(map(str,argv)),stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,cwd=cwd or ROOT,env=env) as proc:
        out,err=proc.communicate(timeout=20)
        if proc.returncode not in valid_exits:
            raise RuntimeError(f"reader exited {proc.returncode}: "+err.decode(errors="replace")[-500:])
        ans=json.loads(out)
        return proc.pid,proc.returncode,ans

def project_return(view):
    prospective=view["sourceReportedReplacement"]
    return {
        "status":view["status"],"reason":view.get("reason"),
        "original":view["original"],"replacement":prospective,
        "economic_correction":view["nativeBookedCorrection"],"action_authority":view["actionAuthority"],
        "review_cut":view.get("reviewCut"),"envelopes_seen":view.get("envelopesSeen"),
        "duplicates_ignored":view.get("duplicatesIgnored")
    }

def judge(rows):
    prior,later,repeat,fork,bad,foreign,wrong_key,old_epoch,again=[rows[q] for q in ("before","later","repeat","fork","bad-predecessor","wrong-scope","wrong-key","stale-epoch","before-again")]
    assert prior==again and prior["status"]=="no_report_in_enrolled_cut" and prior["sourceReportedReplacement"] is None
    base=prior["original"]
    assert later["status"]==repeat["status"]=="verified_shadow_report_only"
    proposal=later["sourceReportedReplacement"]
    assert proposal==repeat["sourceReportedReplacement"] and proposal["precedingOriginal"]==base["receiptSha256"]
    assert proposal["meaning"]=="proposed_absolute_replacement_not_booked" and proposal["revision"]==2 and proposal["units"]!=base["units"]
    assert proposal["effectiveAtMs"]==base["sourceReportedAtMs"] and proposal["sourceReportedAtMs"]<=proposal["firstObservedAtMs"]
    assert prior["reviewCut"]["asKnownAtMs"] < proposal["firstObservedAtMs"] <= later["reviewCut"]["asKnownAtMs"]
    assert (later["envelopesSeen"],later["duplicatesIgnored"],repeat["envelopesSeen"],repeat["duplicatesIgnored"])==(1,0,2,1)
    assert fork["status"]=="disputed" and fork["sourceReportedReplacement"] is None
    assert all(row["status"]=="unavailable" and row["sourceReportedReplacement"] is None for row in (bad,foreign,wrong_key,old_epoch))
    assert all(row["nativeBookedCorrection"] is None and row["actionAuthority"] is False and row["original"]==base for row in rows.values())

def stage_verified(src,stage,relative,pins,destination=None):
    """Copy only specific, caller-selected regular public files, never a producer directory."""
    source=src/relative
    if source.is_symlink() or not source.is_file() or source.resolve().parent not in {src,src/"cases"}:
        raise ValueError("not a direct public fixture file: "+str(relative))
    if file_pin(source)!=pins[relative]:
        raise ValueError("wrong public fixture file pin: "+str(relative))
    name=destination or relative
    target=stage/name;target.parent.mkdir(exist_ok=True)
    shutil.copyfile(source,target)
    assert file_pin(target)==pins[relative]
    return target

CASES=("before","later","repeat","fork","bad-predecessor","wrong-scope","wrong-key","stale-epoch","before-again")

def read_exposures(stage,*,deny,reader,trust_fingerprint,role_pin,heads):
    captured={};pids=[];returns=[]
    for label in CASES:
        case="before" if label=="before-again" else label
        pid,rc,value=capture([shutil.which("node"), reader,stage,case,trust_fingerprint,role_pin,heads[case]],deny=deny,valid_exits=(0,2))
        pids.append(pid);returns.append(rc);captured[label]=value
        assert rc==(2 if value["status"] in ("unavailable","disputed") else 0)
    assert len(set(pids))==len(pids)
    judge(captured)
    return {label:{"pid":pid,"exit":rc,**project_return(captured[label])} for label,pid,rc in zip(CASES,pids,returns)}

def main():
    import tempfile
    producer=HERE.parent/"paper_correction_shadow_v1"; src=(producer/"observed").resolve()
    frozen="5aecb5ee7578103db2cd056721af6b2596cf18644d9e5f4e65752ceade6c1ffd"
    facts=json.loads((src/"review-custody.json").read_bytes())
    assert file_pin(src/"review-custody.json")==frozen and file_pin(HERE/"expected.md")==EXPECTED_PIN
    reader=producer/"verify.cjs"; old_reader=HERE.parent/"paper_corrective_lifecycle_v1"/"read.cjs"
    assert file_pin(reader)=="8e46045d767eb75a176f0ccdc185fb8ec078e8f27e3618d96903936cf22a575b"
    assert file_pin(old_reader)=="721285d0e4351f21b74f3769a5e0cea29395b1200a2d4b7dd8890ab086e41ee5"
    names=["paper.sqlite","query.json","sibling-query.json","source.pub","custodian.pub","role.json"]+["cases/"+x+".json" for x in CASES if x!="before-again"]
    transfer={n:file_pin(src/n) for n in names}
    assert transfer["paper.sqlite"]==facts["dbShaBefore"]==facts["dbShaAfter"]
    canonical=lambda o:json.dumps(o,sort_keys=True,separators=(",",":"),ensure_ascii=False).encode()
    def semantic_control_ids(staged):
        def body(name):return json.loads((staged/"cases"/(name+".json")).read_bytes())["deliveries"][0]["b"]
        clean=body("later"); bad=body("bad-predecessor"); foreign=body("wrong-scope")
        diff=lambda a,b:sorted(k for k in a if a[k]!=b[k])
        assert diff(clean,bad)==["previousDigest"] and diff(clean,foreign)==["scope"]
        assert diff(clean["scope"],foreign["scope"])==["bookId"]
        reps=json.loads((staged/"cases/repeat.json").read_bytes())["deliveries"]
        assert len(reps)==2 and reps[0]==reps[1]
        return {"bad_predecessor_only_changed_field":"previousDigest","foreign_only_changed_field":"scope.bookId","repeat_envelope_canonical_bytes_identical":True}
    with tempfile.TemporaryDirectory(prefix="og-shadow-observe-") as td:
        stage=Path(td).resolve()
        for n in names:stage_verified(src,stage,n,transfer)
        for a,b in [("query.json","read-original.json"),("sibling-query.json","read-approved.json"),("source.pub","source-public.pem")]:
            stage_verified(src,stage,a,transfer,b)
        assert all((stage/f).read_bytes().startswith(b"-----BEGIN PUBLIC KEY-----") for f in ("source.pub","custodian.pub"))
        deny=[src,producer/"capture.cjs"]
        def native(name):
            pid,rc,val=capture([shutil.which("node"), old_reader,stage,name],deny=deny)
            assert rc==0 and val["status"]=="verified_local_original"
            return pid,val
        physical=economic_rows(stage/"paper.sqlite");beforeA,source=native("original");beforeB,unrelated=native("approved")
        controls=semantic_control_ids(stage)
        behavior=read_exposures(stage,deny=deny,reader=reader,trust_fingerprint=facts["custodianSpki"],role_pin=facts["roleDigest"],heads=facts["heads"])
        afterA,source2=native("original");afterB,unrelated2=native("approved")
        assert source==source2 and unrelated==unrelated2
        assert sha(canonical(unrelated))==facts["unrelatedOriginalDigest"]
        assert behavior["before"]["original"]["receiptSha256"]==sha(canonical(source["receipt"]))
        assert behavior["later"]["replacement"]["units"]==15 and source["receipt"]["body"]["executed"]["units"]==16 and unrelated["receipt"]["body"]["executed"]["units"]==3
        a=source["receipt"]["body"]["order"]["id"]; b=unrelated["receipt"]["body"]["order"]["id"]
        assert a!=b and len(physical["paper_rows"])==2
        assert {r["order_id"]:r["quantity"] for r in physical["paper_rows"]}=={a:16,b:3}
        assert all(r["status"]=="filled" for r in physical["paper_rows"])
        assert all(behavior[c]["reason"]=="proposal_outside_enrolled_contract" for c in ("bad-predecessor","wrong-scope","stale-epoch"))
        assert behavior["wrong-key"]["reason"]=="signature_not_verified"
        assert physical==economic_rows(stage/"paper.sqlite")==economic_rows(src/"paper.sqlite")
        pids=[beforeA,beforeB,*[x["pid"] for x in behavior.values()],afterA,afterB]
        assert len(set(pids))==len(pids)
        return {"schema":"og.independent-local-shadow-exposure/1","custody_file_sha256":frozen,"native_paper_sha256_before_and_after":physical["sha256"],"verified_reader_sha256":file_pin(reader),
                "observed_by_producer_only":"One synthetic native source issued both originals; that same prospective source signed the submitted replacement. No independent issuance or new order.",
                "four_direct_native_public_reads":{"before_A_pid":beforeA,"after_A_pid":afterA,"before_B_pid":beforeB,"after_B_pid":afterB,
                    "A_return_unchanged":True,"B_return_unchanged":True,"B_full_return_digest":sha(canonical(unrelated)),"A_and_B_are_distinct":True},
                "two_unchanged_native_paper_rows":physical["paper_rows"],"native_head":physical["chain"][-1],
                "independent_reader_controls":controls,"independent_enrolled_views":behavior,
                "boundary":"Separate file-only, custodian-enrolled, source-signed statement at finite named cut only; alternate negative cuts are not subsequent events. Preserve native units and paper economics. No evidence of a booked adjustment, new position/withdrawal, venue execution or authorisation; no independent key-custody, durable correction log or distributed freshness claim."}
if __name__=="__main__":
    print(json.dumps(main(),indent=2))
