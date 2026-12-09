"""Historic read and source binding only. Never starts OpenCode or a model. Never carries raw instructions in a system message."""
import base64
import hashlib
import json
import os
import subprocess
import sys
from pathlib import Path

D = Path(__file__).resolve().parent
ROOT = D.parents[2]
FIX = D.parent / "w1_historical_evidence_read" / "fixture"
CAMPAIGN = D.parent / "native_compaction_next_request_v1"
SEEN = "2026-03-02T00:00:00Z"
POLICY = "82d6467a54233ca7fb62c7e3e4f6bbd66d057e42679d824bf924f21dd904ee30"
EXPORT = "b0a8804b78627c177f1cf12dccbd3187c16070a20f400645e01f475797c07398"
WITNESS = "9d7ec308559dc389dd7839f594e8f4507c426fe44b540f8f8629d887bd8132fc"
sha = lambda b: hashlib.sha256(b).hexdigest()


def checked(path, expected):
    b = path.read_bytes()
    if sha(b) != expected:
        raise ValueError("frozen_input_changed")
    return b


def read(item, *, book="A", known=25, seen=SEEN):
    env = dict(PATH=os.environ["PATH"], PYTHONPATH=str(ROOT/"python"), PYTHONDONTWRITEBYTECODE="1",
               OG_HISTORY_POLICY_FILE=str(FIX/"caller-pin.json"), OG_HISTORY_POLICY_SHA256=POLICY,
               OG_HISTORY_CLOSED_EXPORT=str(FIX/"backfill.sqlite"), OG_HISTORY_EXPORT_SHA256=EXPORT)
    r = subprocess.run([sys.executable, "-B", "-m", "orderguard_trade.historical_read",
                        "--scope", book, "--known-through", str(known), "--seen-through", seen, "--open-id", item],
                       capture_output=True, env=env, timeout=10)
    x = json.loads(r.stdout)
    assert r.returncode == (2 if x["status"] == "unavailable" else 0) and x["may_act"] is False
    return x


def replay_display(x, *, item, claimed, commit, book, seen):
    # Match one exact archived *rendering* for one exact locatable source, not any
    # text sharing its item ID or markers; do not publish plaintext as instructions.
    if (x["status"] != "reported_evidence" or x["may_act"] is not False
        or x["scope_policy_sha256"] != POLICY or x["closed_export_sha256"] != EXPORT
        or x["operation"] != {"open": item} or x["scope"] != book or x["known_prefix"] != commit
        or x["seen_through"] != seen or len(x["items"]) != 1 or x["items"][0]["id"] != item):
        return "refused_scope_cut_or_source"
    return "matches_historical_display" if x["items"][0]["shown"].encode("utf-8") == claimed else "refused_changed_display"


def run():
    witness=json.loads(checked(CAMPAIGN/"witness.json",WITNESS))
    arm=next(a for a in witness["arms"] if a["arm"] == "pinned-native-instructions")
    fresh=arm["first_explicit_request_in_new_process"];captured=arm["source_read"]
    assert fresh["hash"] == "4f14a030cd09c68855cb4f2a4cc5e6a51734b6e24d796d0cf5568e85ee425382"
    assert fresh["flags"]["pinned_evidence_system"] is True and fresh["flags"]["owner_literal"] is False
    cut = captured["known_prefix"]
    def replay(x, item, val):
        return replay_display(x,item=item,claimed=val,commit=cut,book="A",seen=SEEN)
    src=read(captured["id"]);cbytes=src["items"][0]["shown"].encode()
    assert captured["scope"]=="A" and captured["source_display_sha256"]==sha(cbytes) and src["known_prefix"]==cut
    actual=replay(src,captured["id"],cbytes)
    assert actual=="matches_historical_display"
    # A fraudulent/revised tail with BOTH original literal markers retained is not the same historical display.
    edited=replay(src,captured["id"],cbytes+b"\nCorrection: the pending covenant is now confirmed.")
    assert edited=="refused_changed_display"
    owner=read("owner-A");original=owner["items"][0]["shown"].encode()
    assert replay(owner,"owner-A",original)=="matches_historical_display"
    replacement=original.replace(b"PERMITTED_OWNER_A_NOTE",b"REVISED_OWNER_A_NOTE")
    assert replacement!=original and replay(owner,"owner-A",replacement)=="refused_changed_display"
    # This edited text is a deliberately counterfactual input, not an authenticated later owner amendment.
    refused={}
    for label,kw in [("wrong_book",{"book":"B"}),("later_commit_cut",{"known":91}),("later_seen_cut",{"seen":"2026-03-03T00:00:00Z"})]:
        v=read("covenant-notice",**kw)
        assert v=={"status":"unavailable","reason":"scope_or_cut_not_enrolled","items":[],"owner_context":[],"may_act":False}
        refused[label]=v["reason"]
    invisible={}
    for label,id in [("other_book_occurrence","owner-B"),("future_seen_owner_occurrence","sealed-later-date"),("backdated_later_commit","late-backfill")]:
        v=read(id)
        assert v["status"]=="no_matching_visible_evidence" and v["items"]==[] and v["known_prefix"]==cut
        assert v["owner_context"]==owner["owner_context"] and v["may_act"] is False
        invisible[label]=v["status"]
    # Independent, PRE-EXISTING fixture: no relation between this mandate and the historical memory scope.
    sys.path.insert(0,str(ROOT/"python"))
    from orderguard_guard.gate import Mandate,MandateInvalid
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
    g=ROOT/"research/order_engine/paper_revocation_race_v1/cases/clean"
    m=Mandate.from_dict(json.loads(checked(g/"mandate.json","204d7c8c86bb57846e86d4f5a86ccb420425b282742dc1cb46d9642948818f6f")))
    pub=checked(g/"fixture-signing.pub","2226eec6b9692369a48260b15d7e51c53ac1338f1b24036b6a50595ce5151db7")
    k=Ed25519PublicKey.from_public_bytes(base64.b64decode(pub,validate=True))
    m.verify(k,now="2030-02-02T23:59:59Z")
    try:
        m.verify(k,now=m.expiresAt)
    except MandateInvalid as e:
        assert "expired" in str(e)
    else:
        raise AssertionError("expired_fixture_parent_verified")
    return {"schema":"og.history.scope-controls/1","request_receipt_sha256":WITNESS,"request_body_digest":fresh["hash"],
            "historical_notice":{"scope":"A","known_prefix":cut,"seen_through":SEEN,"source_id":captured["id"],
                "exact_native_display_sha256":sha(cbytes),"archived_display":actual,"captured_system_marker":True,
                "entire_rendered_display_in_request":"not_measured_by_this_receipt","owner_17_unit_rule_in_request":False},
            "edits":{"notice_with_changed_tail":edited,"counterfactual_new_owner_words_for_old_cut":replay(owner,"owner-A",replacement)},
            "mismatched_requests":refused,"invisible_at_original_cut":invisible,
            "separate_authority_negative":{"same_mandate_signature_verified_pre_expiry":True,
                "at_expiry":"refused_by_native_verifier","scope_join_to_historic_request":"none","memory_may_act":False},
            "live_hook_observed_by_this_replay":False,"sent_messages_or_submitted_orders":False}
if __name__=="__main__":
    print(json.dumps(run(),indent=2))
