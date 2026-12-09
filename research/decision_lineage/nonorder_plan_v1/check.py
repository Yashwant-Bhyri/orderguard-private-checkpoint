"""Consequence checks on the small enclosed, typed filing and planning example."""
import copy,json,subprocess,sys
from review import HERE,H,wire,leaves,annualize,planning,run,OLD,NEW
def main():
    o=json.loads(subprocess.check_output([sys.executable,"-B",str(HERE/"review.py"),"--json"]));old,new=o["previous"],o["current"]
    assert [old["rate"]["value"],new["rate"]["value"]]==[120000000,108000000] and o["updated_plan"]["result"]=="BELOW_REVIEW_MARKER"
    assert old["rate"]["recognized_fiscal_period"] is None and o["current_FY2025_recognized_revenue"] is None
    assert old["fy24"]==new["fy24"] and o["consumer_calls"]==[{"consumer":"planning-threshold","cut":OLD},{"consumer":"planning-threshold","cut":NEW}]
    raw=(HERE/"sources.jsonl").read_bytes()
    for cut,s in [(OLD,old),(NEW,new)]:
        for n in s["nodes"].values():
            assert n["known_since"]<=cut
            if n["kind"]=="source":
                ref=n["source_ref"];a,b=ref["bytes"];assert H(raw[a:b])==ref["row_sha256"] and json.loads(raw[a:b])["id"]==ref["row"]
    assert all(n.get("source_ref",{}).get("row")!="March-correction" for n in old["nodes"].values())
    m=leaves(OLD);mth=m["March-file"];assume=m["pace-assumption"];rate=annualize(mth,assume);th=m["threshold"]
    refused=0
    for f in [
        lambda:annualize(m["FY24-file"],assume),
        lambda:annualize(dict(mth,period=["2025-02-01","2025-03-01"]),assume),
        lambda:annualize(dict(mth,scope=dict(mth["scope"],currency="EUR")),assume),
        lambda:annualize(mth,dict(assume,value=11)),
        lambda:planning(rate,dict(th,reference_metric="actual_fy_revenue"),[],OLD),
        lambda:planning(rate,dict(th,unit="currency_minor_units"),[],OLD),
        lambda:planning(rate,dict(th,scope=dict(th["scope"],currency="EUR")),[],OLD),
        lambda:annualize(dict(mth,value=2**53-1),assume),
    ]:
        try:f()
        except ValueError:refused+=1
    assert refused==8 and not o["financial_effects"]
    print("Checked public reader, two filings, plan trigger change, retained actual/unknown, source spans and eight typed refusals.")
if __name__=="__main__":main()
