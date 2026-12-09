"""Projection of a closed, finite, opt-in local paper shadow review. No signer or native writer."""
from __future__ import annotations
import hashlib,json
from pathlib import Path
D=Path(__file__).resolve().parent
SRC=D.parents[2]/"order_engine/paper_correction_shadow_v1/observed"
CUSTODY="5aecb5ee7578103db2cd056721af6b2596cf18644d9e5f4e65752ceade6c1ffd"
SCOPE="shadow-lab-tenant/one-paper-book"; ORDER="isolated-original"
READS={
 "before":"ffec0ce244bb8e8a65286b77f384c544059cda9429e59d80b879f79cf981860d",
 "later":"bff3f82bb90a58f8fd116e8b52a440aab26679a4d69f5a9b16964fa2a37b15c3",
 "repeat":"083cbe14ad2f7e2a9f7fd4fd565101492ffb49c03064619fa715c525c71b6016",
 "fork":"61a4e50fac97a5bef9f4a97074ca5214859c7c4b2bcf625d8124ffae2964045d",
 "same-id-conflict":"0591a1e7ea91e4f7a9ea2de97a10dcd3c9d603f434dc96625c9e151576838c6f",
 "wrong-scope":"c38a8f3f6c3d04dfdb32ef618c7a2789544e5bb9af5692a930754a7a422d0b70",
 "bad-predecessor":"c38a8f3f6c3d04dfdb32ef618c7a2789544e5bb9af5692a930754a7a422d0b70",
}
def require(ok):
    if not ok:raise ValueError("untrusted")
def digest(x):
    return hashlib.sha256(json.dumps(x,ensure_ascii=False,separators=(",",":"),sort_keys=True).encode()).hexdigest()
def raw(p):
    with p.open("rb") as f:b=f.read(128*1024+1)
    require(0<len(b)<=128*1024);return b
def load(p,pin):
    b=raw(p);require(hashlib.sha256(b).hexdigest()==pin);return json.loads(b)
def project(branch,scope,original,want_head,blank):
    if branch not in READS or (scope is not None and scope!=SCOPE) or (original is not None and original!=ORDER):return blank()
    c=load(SRC/"review-custody.json",CUSTODY);head=c["heads"][branch]
    if want_head is not None and want_head!=head:return blank()
    v=load(SRC/"views"/(branch+".json"),READS[branch])
    if v["status"]=="unavailable":return blank()  # source may carry a partially verified original!
    graw=load(SRC/"role.json","3134b916f34165a64f57090bca4a5634e3951d24c07b5a2b4c7a2f1c9105cd28")
    q=load(SRC/"query.json","521d3892f41cc7ad700219669312950c425ef65f007f16167918d78ff7dcea55")
    local=load(SRC/"native-original.json","e5863d6fdda0d78a0f20a83b004e10765bce6d3e06ae815f6c0b6657a7a50fa6")
    require(c["dbShaBefore"]==c["dbShaAfter"]==hashlib.sha256(raw(SRC/"paper.sqlite")).hexdigest())
    inputs=json.loads(raw(SRC/"cases"/(branch+".json")));kr=inputs["cut"];cut=kr["b"];g=graw["b"]
    orig=v["original"];s=q["scope"];nr=local["receipt"];n=nr["body"]
    require(local["status"]=="verified_local_original" and digest(kr)==head and digest(graw)==c["roleDigest"]==cut["roleDigest"]
            and g["operation"]=="local_source_shadow_units_replacement_only" and c["custodianSpki"]!=g["sourceSpki"]
            and g["scope"]==s==n["scope"]==v["scope"] and g["sourceSpki"]==s["sourceKeySha256"]
            and g["epoch"]==cut["epoch"] and cut["nativeHead"]==q["exactHead"]==g["nativeHead"]
            and g["clientOrderId"]==q["clientOrderId"]==n["order"]["clientId"]==ORDER
            and s["tenantId"]+"/"+s["bookId"]==SCOPE and g["actionHash"]==q["actionHash"]==n["order"]["actionHash"]
            and g["orderId"]==q["orderId"]==n["order"]["id"]==orig["orderId"] and
            g["predecessorDigest"]==orig["receiptSha256"]==digest(nr) and g["occurrenceId"]==orig["occurrenceId"]==n["executionOccurrenceId"]
            and g["predecessorRevision"]==n["revision"]==1 and orig["units"]==n["executed"]["units"] and
            orig["unit"]==g["unit"]==n["executed"]["unit"] and v["actionAuthority"] is False and v["nativeBookedCorrection"] is None)
    entries=cut["entries"];ds=inputs["deliveries"]
    require(cut["throughSeq"]==len(ds)==len(entries) and all(z["seq"]==i+1 and z["envelopeSha256"]==digest(ds[i]) for i,z in enumerate(entries)))
    rc={"asKnownAtMs":cut["asKnownAtMs"],"throughSeq":cut["throughSeq"],"head":head}
    if v.get("reviewCut") is not None:require(rc==v["reviewCut"])
    result=blank()
    result.update(review_cut=rc,review_domain="finite named local-paper inbox for this occurrence",
        original_at_cut={"scope":SCOPE,"source_generation":s["ledgerId"],"native_cut":q["exactHead"],
                         "named_order":ORDER,"native_order_id":orig["orderId"],"occurrence_id":orig["occurrenceId"],
                         "source_event_seq":n["knownBy"]["seq"],"source_event_hash":nr["eventHash"],
                         "original_receipt_sha256":orig["receiptSha256"],"source_reported_at_ms":orig["sourceReportedAtMs"],
                         "original_units":orig["units"],"symbol":n["order"]["symbol"]},
        enrolled_source_custody_sha256=CUSTODY, reviewed_output_sha256=READS[branch])
    intro=f"The native paper receipt records {orig['units']} {n['order']['symbol']} for this occurrence. "
    if v["status"]=="no_report_in_enrolled_cut":
        require(branch=="before" and not ds and v["sourceReportedReplacement"] is None)
        result.update(status="no_proposal_in_selected_shadow_cut",explanation=intro+"The named inbox contained no replacement proposal at this cut. That does not rule out a later report.")
    elif v["status"]=="disputed":
        require(branch in ("fork","same-id-conflict") and v["sourceReportedReplacement"] is None and
                v["reason"] in ("different_material_same_command","competing_successors_to_one_predecessor"))
        result.update(status="disputed_shadow_proposals",explanation=intro+"An alternative paper test cut contained conflicting source-signed submissions. No replacement quantity can be reported from that cut.")
    else:
        require(branch in ("later","repeat") and v["status"]=="verified_shadow_report_only")
        a=v["sourceReportedReplacement"];first=entries[0]
        require(a["meaning"]=="proposed_absolute_replacement_not_booked" and a["precedingOriginal"]==orig["receiptSha256"]
                and a["revision"]==2 and a["unit"]==orig["unit"] and a["firstObservedSeq"]==first["seq"]
                and a["firstObservedAtMs"]==first["observedAtMs"]<=cut["asKnownAtMs"] and
                a["effectiveAtMs"]<=a["sourceReportedAtMs"]<=a["firstObservedAtMs"] and
                v["envelopesSeen"]==len(ds) and v["duplicatesIgnored"]==len(ds)-1 and
                all(z["envelopeSha256"]==a["digest"] for z in entries) and
                ds[0]["b"]["replacementUnits"]==a["units"] and ds[0]["b"]["commandId"]==a["commandId"])
        result.update(status="verified_source_proposal_only",replacement_at_cut={
           "kind":"proposed_absolute_replacement_not_booked","proposed_units":a["units"],"unit":a["unit"],
           "original_receipt_sha256":a["precedingOriginal"],"original_occurrence_id":orig["occurrenceId"],
           "proposal_receipt_sha256":a["digest"],"proposal_revision":a["revision"],"stated_effective_at_ms":a["effectiveAtMs"],
           "source_reported_at_ms":a["sourceReportedAtMs"],"first_known_to_inbox_at_ms":a["firstObservedAtMs"],
           "first_observed_sequence":a["firstObservedSeq"],"duplicate_deliveries_ignored":v["duplicatesIgnored"]},
           explanation=intro+f"The separately enrolled paper source proposed replacing that occurrence's size with {a['units']} units. "
                       +("A repeat delivery is the same proposal, not another change. " if v["duplicatesIgnored"] else "")
                       +"The native paper record still shows the original; no change to buying power or positions follows from this report.")
    return result
