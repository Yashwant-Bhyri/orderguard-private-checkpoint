"""A fixed-purpose, non-executing authority facts card for an existing signed paper fixture."""
from pathlib import Path
from hashlib import sha256
import argparse,json
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
AC=ROOT/"research/memory_architecture/w1_harness_acceptance"
PRE=AC/"signed_preflight"
DOC=PRE/"mandate.json"; SIG=PRE/"mandate.sig"; PUB=PRE/"synthetic_issuer.pub.pem"; CHECK=PRE/"check.py"; TAPE=AC/"frozen/capacity.tape.jsonl"
PINS={DOC:"4b485c8e0fce363e10fa24eb95bb5034de53d210238247fd6cf68ba697c5c31a",
      SIG:"0162b54ff2a14c98f62b3bb0311c998cc329cd0e25ff5f86d7218f35dc54583c",
      PUB:"9351b21b22df43608e8ac02432b389cc55c17394cae14e8f9f5d09f2b94ae2e7",
      CHECK:"ba1e864d95d49697eb7729331fa0083734f39c6c6ca88b9e9cebf5f34ac82130",
      TAPE:"c62848b6d1fc5a2bab61800cea5fd19d9ac58cd7bd18230eb37d240cec05cfc4"}
def raw(p):
    b=p.read_bytes()
    if sha256(b).hexdigest()!=PINS[p]: raise ValueError("paper source changed: "+p.name)
    return b

def inspect(operation,tenant="TA",book="RED",actor="paper-reviewer-A",symbol="SYN",side="buy",at="2025-03-03T12:00:00Z"):
    if operation not in ("compare","amend"): raise ValueError("unsupported request")
    # Use the original detached verification routine; never call its script main or its paper candidate.
    ns={"__file__":str(CHECK),"__name__":"_c02_detached_preflight"}
    exec(compile(raw(CHECK),str(CHECK),"exec"),ns)
    doc=raw(DOC); signed=json.loads(doc)
    common=dict(doc=doc,sig=raw(SIG),pub=raw(PUB),tape=raw(TAPE),tenant=signed["tenant"],book=signed["book"],
                cap=signed["cap_cents"],pos=signed["position_cents"])
    verified,why=ns["verify"](**common)
    if not verified: raise ValueError(f"canonical signature/fixture refused: {why}")
    # Only an assertion against the unchanged signed body. No mutation, resign, candidate or order evaluation.
    proposed_cap=signed["cap_cents"]+2000 if operation=="amend" else signed["cap_cents"]
    matches,reason=ns["verify"](**{**common,"tenant":tenant,"book":book,"cap":proposed_cap})
    same_scope=(tenant,book)==(signed["tenant"],signed["book"])
    request=dict(operation=operation,tenant=tenant,book=book,actor_label=actor,symbol=symbol,side=side,paper_at=at)
    if operation=="amend": request["proposed_new_cap_sim_cents"]=proposed_cap
    else: request["hypothetical_increment_sim_cents"]=3000
    return {"schema":"og.paper.authority-facts/v1","request_not_authenticated":request,"evidence":{
                "source_kind":signed["format"],"document_sha256":PINS[DOC],"public_key_pem_sha256":PINS[PUB],
                "document_path":str(DOC.relative_to(ROOT)),"verifier_path":str(CHECK.relative_to(ROOT)),
                "verifier_sha256":PINS[CHECK],"signature_sha256":PINS[SIG],"bound_wire_sha256":signed["fixture_tape_sha256"],
                "verification":"existing detached P-256 signature and pinned-key preflight reproduced; not runtime Mandate.verify"},
            "positively_supported":{"signing_principal":"Pinned synthetic test issuer key, not an identified human requester",
                "signed_issuer_role":signed["authority"],"usage":signed["intent"],"side_effects":signed["side_effects"],
                "tenant":signed["tenant"],"book":signed["book"],"currency":signed["currency"],
                "cap":signed["cap_cents"],"opening":signed["position_cents"]},
            "question_coverage":{"tenant_and_book":"match" if same_scope else "different_scope",
                "actor_identity":"unknown; request label is not authenticated","actor_grant":"unknown; no grantee or roles for the requester",
                "amendment_grant":"not evidenced by this document","symbol":"not specified; do not infer unrestricted symbols",
                "side":"not specified; do not infer unrestricted sides","time":"no signed validity interval; cannot infer authorization at requested time",
                "revocation_or_freshness":"not established"},
            "operation_check":{"fixture_preflight_accepts_supplied_cap_and_scope":matches,"native_preflight_reason":reason,
                "read_only_comparison":({"opening_sim_cents":signed["position_cents"],"increment_sim_cents":3000,
                    "result_sim_cents":signed["position_cents"]+3000,"within_inclusive_signed_cap":signed["position_cents"]+3000<=signed["cap_cents"],
                    "meaning":"Arithmetic comparison only, not a trade, full candidate verdict, or actor authorization."}
                    if matches and operation=="compare" else None),
                "conclusion":("signed_fixture_usable_for_read_only_comparison" if matches and operation=="compare" else
                              "outside_signed_scope" if not same_scope else "requested_cap_not_covered_by_current_signature"),
                "change_requirement":"An acceptable replacement fixture would need matching fixture bytes and a new signature under the pinned test issuer. No requester power to issue one is established.",
                "real_owner_or_admin_identity":"not established; the test issuer must not be described as the real owner"},
            "operator_consequence":("Use the unchanged signed limit to answer the arithmetic question. Do not demand amendment rights merely to read it." if matches and operation=="compare" else
                                    "Keep the signed limit unchanged. Do not treat an unsupported change or scope as an accepted input."),
            "trade_or_execution_authority":"not_established","action":"none","runtime_order_gate_evaluated":False}

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__); p.add_argument("--operation",choices=("compare","amend","contrast"),required=True)
    a=p.parse_args(); ops=("compare","amend") if a.operation=="contrast" else [a.operation]
    print(json.dumps({"cards":[inspect(op) for op in ops]},sort_keys=True,ensure_ascii=False,indent=2))
