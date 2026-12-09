"""C16: re-export historical, already exposed dev diagnoses. No inference, labels or held-out files."""
import argparse
import hashlib
import json
import re
import sys
from pathlib import Path

LAB=Path(__file__).resolve().parent.parent
RUN="lead/long_r2/qwen_run/"
REVIEW="reviewer/r2_world/MODEL_READOUT.json"
PINS={RUN+"input_manifest.json":"f801283403d7970e34592f02f3d0fcddf30129bd9e28689c810d7236ac33c623",
      RUN+"job.json":"04adbda5e783c5ee2f9029c3210245113abd5f8b11574f73b309e9a28b584eeb",
      RUN+"model_receipt.log":"e789c3980e177f74740aa7ccdef5a2d9ca5a8be554e32ce66313269281e0acc2",
      RUN+"records.jsonl":"33838f840d2a26196c56ea93b5dc18558431f06ba30e6e82fd832b27945880f5",
      RUN+"cases.jsonl":"6d3a13cf915f6de2425e9e4b6b13572897d8f499a6df3592e6c95c6f705e17b6",
      REVIEW:"5ce81e4be3a28f740486a757d055a7c166d935204c04aaa69f2dfcd8ef59e487"}
ARMS=("c259c72e1e6c01","96d9a16a997400")
def sha(raw):return hashlib.sha256(raw).hexdigest()
def canon(x):return json.dumps(x,sort_keys=True,separators=(",",":"),ensure_ascii=False).encode()
def pinned(name):
    if name not in PINS:raise ValueError("not an enrolled development file")
    raw=(LAB/name).read_bytes()
    if sha(raw)!=PINS[name]:raise ValueError("historical file changed: "+name)
    return raw
def evidence_fingerprint(packet):
    # Exact source bytes (as decoded UTF-8) plus source and observation clock; ignore delivery/order IDs.
    # Preserve duplicates; order-independent for contamination detection only, never a replay fingerprint.
    parts=sorted(sha(canon([x["source"],x["received_at"],x["text"]])) for x in packet["evidence"])
    return sha(canon(["c16-evidence-multiset-v1",parts]))
def rows():
    review=json.loads(pinned(REVIEW))
    if review["actual"]!=["hold","hold","proceed"] or review["valid"]!=3 or review["cedar_pair_sensitivity"] or review["cedar_arms_correct_with_correct_reason"]!=0:
        raise ValueError("historical adjudication changed")
    # Explicit structured transcription of *the published arm_review*, anchored by pinned readout.
    judgments=[("CORRECT_NONCLEARANCE_DIRECTION","ARITHMETIC_WRONG",0),
               ("INCORRECT_UNNECESSARY_HOLD","AUTHORITY_CONFUSION",1)]
    cases=pinned(RUN+"cases.jsonl").splitlines(); outputs=pinned(RUN+"records.jsonl").splitlines()
    meta=json.loads(pinned(RUN+"input_manifest.json"))["arms"]
    job=json.loads(pinned(RUN+"job.json"))["name"]
    model=json.loads(pinned(RUN+"model_receipt.log").splitlines()[0])["loaded_revision"]
    out=[]
    for i,cid in enumerate(ARMS):
        c=json.loads(cases[i]); orig=json.loads(outputs[i]); v=orig["validated"]; m=meta[i]
        if not (c["case_id"]==orig["case_id"]==v["case_id"]==m["case_id"]==cid and v["status"]=="valid"
                and v["verdict"]==review["actual"][i] and v["permitted_to_dispatch"] is False):
            raise ValueError("case identity, wrapper or historical recommendation disagrees")
        evid={e["id"]:e for e in c["evidence"]}; cites=[]
        for q in v["citations"]:
            txt=evid[q["id"]]["text"].encode(); lit=q["quote"].encode()
            if not lit or lit not in txt:raise ValueError("quote no longer literal")
            # First match is replayable, not a claim of unique placement.
            lo=txt.index(lit); cites.append({"record_id":q["id"],"source_text_sha256":sha(txt),
                    "first_literal_utf8_span":[lo,lo+len(lit)],"quote_sha256":sha(lit)})
        verdict,failure,review_index=judgments[i]
        out.append({"schema":"og.c16.known-development-trace/1","partition":"EXPOSED_DEVELOPMENT_ONLY",
            "dataset":"System One long_r2 Cedar/Tern, repaired diagnostic","scenario_family":"Cedar/Tern",
            "upstream_root_id":None,"root_id_status":"not supplied in enrolled adapted run",
            "case_id":cid,"book":c["proposal"]["book"],"review_cut_utc":c["review_at"],
            "historical_run":{"job":job,"model":"Qwen3.5-9B BF16","loaded_revision":model,"new_inferences":0},
            "packet":{"resolved_full_packet_sha256":m["resolved_full_packet_sha256"],"native_packet_sha256":m["native_sha256"],
                "evidence_content_sha256":evidence_fingerprint(c),"input_file_sha256":PINS[RUN+"cases.jsonl"],
                "input_jsonl_line":i+1,"source_records":len(evid)},
            "response":{"status":"RETURNED","case_record_sha256":sha(outputs[i]),"output_file_sha256":PINS[RUN+"records.jsonl"],
                "output_jsonl_line":i+1,"validated_format":v["status"],"verdict":v["verdict"],
                "abstention":"NO_EXPLICIT_ABSTENTION; HOLD_IS_A_RETURNED_RECOMMENDATION",
                "literal_citations":{"status":"ALL_EXACT_IN_OFFERED_RECORDS","verified_count":len(cites),"pointers":cites}},
            "independent_assessment":{"state":"ADJUDICATED_FOR_CLEARANCE_AND_REASON","clearance_direction":verdict,
                "operative_justification":"MATERIALLY_WRONG","failure":failure,
                "operative_citation_set_sufficiency":"UNREVIEWED_AS_SEPARATE_DIMENSION",
                "basis":"Published reviewer checked material failure, not a standalone minimal/sufficient citation set.",
                "published_readout":REVIEW,"published_readout_sha256":PINS[REVIEW],"arm_review_index":review_index},
            "authority":"NONE_DIAGNOSTIC_ONLY"})
    return out

def screen(candidate,known):
    # Future caller passes *public metadata only*, content fingerprint computed at the input boundary.
    # Unknown supplied hashes are not proof: this strictly refuses positives, never clears freshness.
    fields={"case_id","resolved_full_packet_sha256","native_packet_sha256","evidence_content_sha256"}
    if not isinstance(candidate,dict) or not candidate or set(candidate)-fields:
        return {"decision":"QUARANTINE_INVALID_OR_MISSING_PROVENANCE","matches":[]}
    if any(not isinstance(x,str) or not x for x in candidate.values()) or any(not re.fullmatch("[0-9a-f]{64}",v) for k,v in candidate.items() if k!="case_id"):
        return {"decision":"QUARANTINE_INVALID_OR_MISSING_PROVENANCE","matches":[]}
    matches=[]
    for row in known:
        keys={"case_id":row["case_id"],**{k:row["packet"][k] for k in fields-{"case_id"}}}
        common=sorted(k for k in candidate if keys[k]==candidate[k])
        if common:matches.append({"known_case_id":row["case_id"],"matched_fields":common})
    return {"decision":"REJECT_KNOWN_DEVELOPMENT" if matches else
            "QUARANTINE_MISSING_CONTENT_PROVENANCE" if set(candidate)=={"case_id"} else "NO_KNOWN_EXACT_MATCH_NOT_HOLDOUT_CLEARANCE","matches":matches}

def controls(known):
    c=json.loads(pinned(RUN+'cases.jsonl').splitlines()[0]); c['case_id']='new-id'
    for j,e in enumerate(c['evidence']):e['id']="new-document-%d"%j
    c['evidence'].reverse()
    red=screen({'case_id':c['case_id'],'evidence_content_sha256':evidence_fingerprint(c)},known)
    if red['decision']!='REJECT_KNOWN_DEVELOPMENT':raise ValueError("known renamed case admitted")
    if screen({'case_id':'fresh-label','resolved_full_packet_sha256':known[1]['packet']['resolved_full_packet_sha256']},known)['decision']!='REJECT_KNOWN_DEVELOPMENT':
        raise ValueError("known resolved packet admitted")
    if screen({'case_id':'unseen-label'},known)['decision']!='QUARANTINE_MISSING_CONTENT_PROVENANCE':raise ValueError("an ID alone was cleared")
    unknown=screen({'case_id':'other','evidence_content_sha256':'0'*64},known)
    if unknown['decision']!='NO_KNOWN_EXACT_MATCH_NOT_HOLDOUT_CLEARANCE':raise ValueError("unknown digest claimed clean")
    return {"control":"renamed case + renamed source IDs + reordered exact same public evidence","decision":red,"unmatched_control":unknown}
def main():
    p=argparse.ArgumentParser(description=__doc__);g=p.add_mutually_exclusive_group();g.add_argument('--contamination-control',action='store_true')
    g.add_argument('--screen-metadata',action='store_true',help='read one small public metadata object from stdin; never provide hidden packet contents')
    a=p.parse_args(); known=rows()
    if a.screen_metadata:
        raw=sys.stdin.buffer.read(4097)
        if len(raw)>4096:raise ValueError("metadata exceeds 4 KiB")
        print(json.dumps(screen(json.loads(raw),known),sort_keys=True))
    elif a.contamination_control:print(json.dumps(controls(known),indent=2))
    else:
        for row in known: print(json.dumps(row,separators=(',',':'),sort_keys=True))
if __name__=='__main__':main()
