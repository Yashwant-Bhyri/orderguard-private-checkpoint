"""Non-author controls on two actual stock-driver runs, not hand-populated SQLite.

python test_verify_economics.py FIRST_MANIFEST SECOND_MANIFEST
Both manifests must point to stopped, disposable ledgers. This only exercises
stock accounting; the caller of the joined journey must bracket its own reads.
"""
from __future__ import annotations
from copy import deepcopy
import sys
from pathlib import Path
import tempfile
from verify_economics import Unverified, capture_manifest, compare, load_json


def refusals(fn, reason):
    try:
        fn()
    except Unverified as err:
        assert str(err) == reason, (str(err), reason)
    else:
        raise AssertionError(reason+" was accepted")


def run(path1, path2):
    m1, m2 = [load_json(Path(p).read_text()) for p in (path1,path2)]
    before = capture_manifest(m1)
    # Deliberately false producer-side summary cannot cause a pass. Observer recomputes.
    no_summary = deepcopy(m1)
    for item in no_summary["books"].values():
        item["preState"] = {"incorrect": "ignore", "heldCents": 0}
    after = capture_manifest(no_summary)
    result = compare(before, after)
    assert result["unchanged"] and result["receiverSends"] == "unobserved"
    r=result["books"]
    assert r["target"]["target"] == {"status":"held","notionalUsdCents":20000}
    assert r["sibling"]["target"] == {"status":"held","notionalUsdCents":30000}
    assert r["target"]["grossNotionalUsdCents"]==r["sibling"]["grossNotionalUsdCents"]=={"held":50000,"filled":0,"cancelled":0}
    assert r["foreign"]["grossNotionalUsdCents"]=={"held":20000,"filled":0,"cancelled":0}
    # Valid witnesses from another fresh run have the same amounts, not the same review/ledger.
    second = capture_manifest(m2)
    assert r["target"]["grossNotionalUsdCents"]==second["books"]["target"]["grossNotionalUsdCents"]
    refusals(lambda: compare(before,second),"stopped_images_or_economics_changed")
    swapped=deepcopy(m1); swapped["books"]["target"]["ledger"]=m2["books"]["target"]["ledger"]
    refusals(lambda:capture_manifest(swapped),"wrong_enrollment")
    sibling=deepcopy(m1); sibling["books"]["target"]["identity"]["reviewId"]=sibling["books"]["sibling"]["identity"]["reviewId"]
    refusals(lambda:capture_manifest(sibling),"wrong_held_binding")
    stale=deepcopy(m1); ident=stale["books"]["target"]["identity"]
    assert ident["heldEvent"]["seq"] < ident["exactNativeHead"]["seq"]
    ident["exactNativeHead"]=ident["heldEvent"]
    stale["books"]["target"]["exactHead"]=f"{ident['heldEvent']['seq']}:{ident['heldEvent']['hash']}"
    refusals(lambda:capture_manifest(stale),"head_not_exact")
    pinned=deepcopy(m1); pinned["books"]["target"]["exactHead"]="0:"+("0"*64)
    refusals(lambda:capture_manifest(pinned),"separate_head_mismatch")
    one=deepcopy(m1); del one["books"]["foreign"]
    refusals(lambda:capture_manifest(one),"distinct_generation_control_required")
    # A clean reference is not evidence while a writer is active. Use only a disposable copy.
    with tempfile.TemporaryDirectory() as d:
        from shutil import copyfile
        closed_copy=Path(d)/"paper.sqlite"
        copyfile(m1["books"]["target"]["ledger"],closed_copy)
        closed_copy.with_suffix(".sqlite.lock").touch()
        active=deepcopy(m1); active["books"]["target"]["ledger"]=str(closed_copy)
        refusals(lambda:capture_manifest(active),"image_not_closed")
    print("PASS: independently replayed two healthy stock lifecycles, ignored false summaries; refused cross-run, "
          "cross-sibling, stale head, separate-pin mismatch, missing foreign book and active-writer marker.")


if __name__ == "__main__":
    if len(sys.argv)!=3: raise SystemExit(__doc__)
    run(*sys.argv[1:])
