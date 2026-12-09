"""Paper declaration reviewing a single fictional journal. Source coverage precedes scoped interpretation."""
import argparse,base64,importlib.util,json
from enroll import HERE,H,SOURCE,SCOPE,CLOCK
def module(path,name):
    s=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
progress=module(HERE.parent/"w1_source_progress_receipt/progress.py","typed_source_progress")
diff=module(HERE.parent/"w1_decision_context_diff/diff.py","source_decision_diff")
PINS={6:"06a1fb822e49861e1e8e8c8682d52ae412781a98aade0d305608a6170397b4ee",
      7:"de423411ebca0330d4ddb7525950e2d8049d3f99142788bee64d0ce226268f55",
      8:"729d2520f15e9a2e4ff0de9ca3552f7831db4d60504394b0538c32bcd74ae2ed"}
VIEWS={"citable":(6,"6"),"withdrawn":(7,"7"),"short-crawl":(7,"short"),"interior-gap":(8,"interior-gap")}
def verify(cut,label):
    root=HERE/"inputs";raw=(root/f"envelopes-{label}.jsonl").read_bytes().splitlines(keepends=True)
    rows=[json.loads(b) for b in raw]
    r=progress.check_coverage((root/f"frontier-{cut}.json").read_bytes(),PINS[cut],source=SOURCE,clock_id=CLOCK,envelope_scope=SCOPE,
                              cutoff_seq=cut,cutoff_label=f"journal ingress {cut}",observed=[(row["seq"],b) for row,b in zip(rows,raw)])
    if r["coverage"]!="COMPLETE_FOR_PINNED_CUT":
        return {"coverage":r,"semantic_reader_invoked":False,"recommendation":"UNKNOWN_CRAWL_GAP",
                "reason":"The capture is incomplete. It does not establish whether the declaration is still current or why it might have changed."}
    # Scope-A bytes are opened only AFTER a complete global envelope receipt.
    # Other books only have opaque slot commitments; do not decode or coerce them to A.
    material=json.loads((root/f"book-a-bytes-{cut}.json").read_bytes());events=[]
    for row in rows:
        if row["audience"]=="outside_selected_book":continue
        if row["audience"]!="selected_book" or row["book"]!="A":raise ValueError("wrong semantic enrollment")
        body=base64.b64decode(material[str(row["seq"])],validate=True)
        if H(body)!=row["sha256"]:raise ValueError("delivered payload disagrees with bound slot")
        events.append(diff.shadow.Event(row["seq"],"A",row["id"],row["ref"],row["role"],row["kind"],body,row["sha256"]))
    answer=diff.receipt_view(events,cut)
    if answer["coverage"]["status"]!="PINNED_FIXTURE_PREFIX" or answer["recommendation"]=="UNKNOWN":raise ValueError("semantic source coverage or reading not established")
    return {"coverage":r,"semantic_reader_invoked":True,"semantic_scope":"A/S17","read":answer,"recommendation":answer["recommendation"]}
def review(label):
    prior=verify(6,"6");cut,tape=VIEWS[label];now=verify(cut,tape)
    if now["recommendation"]=="REOPEN_SOURCE_CONFIRMATION":
        n=now["read"];p=prior["read"]
        if n["supersedes"]!=p["evidence"]["source_id"] or n["basis_occurrence"]!=p["basis_occurrence"]:raise ValueError("no bound withdrawal")
        summary="The custodian withdrew C1 in C2. Stop citing the declaration as current and seek confirmation. No cash reversal is implied."
    elif now["recommendation"]=="MAY_CITE_DECLARATION":
        summary="The capture through 6 is complete. C1 remains citable as a custodian declaration. The intervening copied chat notice is not a withdrawal or proof of settlement."
    else:
        cov=now["coverage"];m=",".join(str(n) for n in cov["missing_sequences"])
        summary=f"C1 was last verified at 6. The crawl needs position {m} (highest present: {cov['highest_present_seq']}). Whether the declaration changed is unknown; no reason for a change is inferred."
    return {"scenario":label,"scope":"A/S17","last_verified_as_of_6":prior["read"],"current":now,"summary":summary,
            "economic_effective_time":"NOT_REPRESENTED","authorizes_action":False}
def main():
    a=argparse.ArgumentParser(description=__doc__);a.add_argument("--case",choices=["all",*VIEWS],default="all");a.add_argument("--json",action="store_true");p=a.parse_args()
    rows=[]
    for label in VIEWS if p.case=="all" else [p.case]:
        try:rows.append(review(label))
        except (ValueError,TypeError,KeyError,OSError) as ex:
            rows.append({"scenario":label,"current":{"recommendation":"UNKNOWN_UNVERIFIED_INPUT"},"summary":"The enrolled source or source bytes could not be verified; no current citation is available.","diagnostic":str(ex),"authorizes_action":False})
    if p.json:print(json.dumps({"schema":"og.review-progress-join/1","views":rows},indent=2));return
    print("Book A / S17: can the report still cite the custodian's declaration?")
    for r in rows:print(f"  {r['scenario']}: {r['summary']}")
    print("Fictional source coverage and declaration history only. No real-world finality, notification, or order.")
if __name__=="__main__":main()
