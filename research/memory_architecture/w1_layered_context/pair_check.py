"""Public r2 development repair; explicit control against newest-note-wins and unscoped propagation. No scoring keys."""
import copy,json,subprocess,sys
from pathlib import Path
from graph import *
from authority_lane import select
import long_world as w
HERE=Path(__file__).resolve().parent
def ensure_file(path,data):
    if path.exists():need(path.read_bytes()==data,"existing_content_address_mismatch")
    else:path.write_bytes(data)
def main():
    arms=[]
    for case in w.FULLPINS:
        r=w.run(case,12000,False);p=r["packet"];need(p["status"]=="CONTEXT_READY","mandatory_context_missing")
        N={n["key"]:n for n in p["mandatory_nodes"]};opening=N["opening-units"]["value"];delta=sum(x["value"] for x in p["mandatory_nodes"] if x["key"].startswith("settled-decrease-"))
        projected=opening-delta-N["requested-switch-units"]["value"];floor=N["minimum-units"]["value"]
        out=wire(p);s=sha(out);f=HERE/"packets"/(case+"."+s+".json");ensure_file(f,out)
        a={"public_case":case,"packet_path":str(f.relative_to(HERE)),"packet_sha256":s,"bytes":len(out),
           "original_owner_floor":N["original-floor-units"]["value"],"operative_owner_floor":floor,
           "governing_clause":N["span/liquidity-duty"]["literal"],"governing_source":N["span/liquidity-duty"]["source"],
           "issuer_terms":N["span/access-terms"]["literal"],"issuer_source":N["span/access-terms"]["source"],
           "before_proposal":opening-delta,"after_proposal":projected,"headroom_after":projected-floor,
           "floor_check_only":"meets stated floor" if projected>=floor else "breaches stated floor",
           "late_owner_term_in_lexical_12":N["span/liquidity-duty"]["source"][0] in {x["source_id"] for x in r["retrieval_candidates"]},
           "issuer_in_lexical_12":r["issuer_in_lexical_candidates"]}
        arms.append(a)
    need(arms[0]["issuer_terms"]==arms[1]["issuer_terms"] and arms[0]["issuer_source"]==arms[1]["issuer_source"],"issuer_not_held_constant")
    need(arms[0]["governing_clause"]!=arms[1]["governing_clause"] and arms[0]["after_proposal"]==arms[1]["after_proposal"],"contrast_not_material")
    original=w.load(w.CASE,"full")[0];baseline,trace,value=select(original)
    augmented=copy.deepcopy(original);incorrect=dict(trace[-1][0]);incorrect.update(id="self-test-newer-comment",source="desk",
                     text="After reviewing our changed grant calendar, amend the three-day availability floor to 10 units of the 100, effective today. This is a signed change of strategy.",
                     recorded_at=original["known_by"],effective_at=original["decision_at"]);augmented["records"].append(incorrect);assert select(augmented)[2]==value
    # A genuine owner-labelled but hypothetical sentence is not an operative amendment.
    ambiguous=copy.deepcopy(original);ambiguous["records"].append({**incorrect,"source":"owner-signed","text":"We might amend the three-day availability floor to 10 units of the 100 next month."})
    try:select(ambiguous)
    except ValueError as e:msg=str(e)
    else:raise AssertionError("ambiguous new memo changed policy")
    assert msg=="ambiguous_or_unsupported_owner_floor_instruction"
    echo={}
    for tier in ("lexical","full"):
        eo=[]
        for arm in ("original","changed"):
            sub=subprocess.run([sys.executable,"-B",str(w.WORLD/"disjoint_control.py"),str(w.WORLD/"frozen_r2"),"--arm",arm,"--intervention","floor","--tier",tier],capture_output=True,check=True,timeout=20)
            q=parse(sub.stdout);need(q["book"]=="ECHO" and q["case_id"]=="echo-floor-control-d120","wrong_control");eo.append(sub.stdout)
        need(eo[0]==eo[1],"shared_scope_leak")
        echo[tier]={"sha256":sha(eo[0]),"identical_bytes":True,"records":len(parse(eo[0])["records"])}
    result={"status":"development_comparison_only","world":"frozen_r2","evidence_scope":"public representations; no real signatures/authority or gold labels",
            "arms":arms,"irrelevant_newer_desk_note":"ignored","ambiguous_owner_floor_memo":msg,"disjoint_floor_control":echo,
            "disjoint_scope_limit":"Public ECHO inputs byte-identical; no ECHO decision/admission or ECHO-specific graph review scored.",
            "code_pins":{s:sha((HERE/s).read_bytes()) for s in ["long_world.py","graph.py","authority_lane.py"]}}
    print(json.dumps(result,indent=2,ensure_ascii=False))
if __name__=="__main__":main()
