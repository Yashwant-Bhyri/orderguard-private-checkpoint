import json
from review import review,split_allocations
def compact(r):
    return {c["duty"]:(c["evidence_status"],c["assigned_cents"]) for c in r["cards"]}
found={n:review(n) for n in (7,8,9,10)}
before={"B1":("UNRESOLVED_ALLOCATION",None),"B2":("UNRESOLVED_ALLOCATION",None),"B3":("EVIDENCED_FULL",2500)}
assert compact(found[7])==compact(found[8])==before
assert compact(found[9])=={"B1":("EVIDENCED_FULL",6000),"B2":("EVIDENCED_FULL",4000),"B3":("EVIDENCED_FULL",2500)}
assert compact(found[10])=={"B1":("UNRESOLVED_BANK_EFFECT",None),"B2":("UNRESOLVED_BANK_EFFECT",None),"B3":("EVIDENCED_FULL",2500)}
assert review(7)==found[7]
a=found[7]["payment_groups"][0]
assert a["distinct_effects"]==1 and len(a["eligible_bank_sources"])==2 and a["final_face_cents"]==10000
assert found[8]["payment_groups"][0]["ignored_desk_sources"]==["desk/reconstruction"]
for r in found.values(): assert all(c["native_status"]=="open" for c in r["cards"]) and not r["may_close"] and not r["may_pay"]
# Two different billing IDs are not sufficient if both claim the same split effect.
dues={"B1":6000,"B2":4000}
lines=[dict(effect="same-line",duty="B1",cents=6000),dict(effect="same-line",duty="B2",cents=4000)]
assert split_allocations(lines,dues,10000) is None
assert split_allocations([lines[0],dict(effect="different",duty="B2",cents=3999)],dues,10000) is None
print(json.dumps({"outcomes":{n:compact(r) for n,r in found.items()},"cut7_shared_effect":a,
                  "cut9_issuer_split_pointer":found[9]["visible_source_pointers"]["remit/T17"],
                  "all_native_obligations_remain_open":True,"duplicate_split_effect_refused":True,"unreconciled_cent_refused":True,"no_actions":True},indent=2))
