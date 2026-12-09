"""Independent O(2) fresh-native-writer test; never invents/edits cell_sources_v1 metadata."""
from datetime import datetime,timezone
from cell import explain_closed,sha
from build import build,B
import json
scope="paper/estuary"
def ask(raw,col):
    # Independent deterministic synthetic custodian with exactly one closed scoped book.
    pin={"scope":scope,"sha256":sha(raw),"closed_single_book":True,"through_n":2}
    return explain_closed(raw,pin,scope,"bills",2,col,B)
def main():
    omitted=build("ambiguous",explicit=False);repeated=build("ambiguous",explicit=True)
    old=ask(omitted,"amount");again=ask(repeated,"amount")
    assert omitted!=repeated, "Writer did not record the distinction; do not claim the new integration passed"
    assert old["status"]==again["status"]=="RECORDED_CELL_SOURCE_EXACT",(old,again)
    assert old["native_supplier_receipt"]["mode"]=="inherited" and old["native_supplier_receipt"]["attesting_row_id"]==1
    assert again["native_supplier_receipt"]["mode"]=="reattested" and again["native_supplier_receipt"]["attesting_row_id"]==2
    assert old["proof"]["source_id"]=="invoice/01" and again["proof"]["source_id"]=="amendment/02"
    for r in (old,again): assert r["row_version_source"]=="amendment/02" and r["value"]==680 and r["proof"]["quote_sha256"]==sha(b"USD 680.00")
    normalized=ask(build("normalized"),"amount")
    assert normalized["status"]=="RECORDED_SOURCE_NO_EXACT_SPAN" and normalized["proof"] is None and normalized["native_supplier_receipt"]["source_id"]=="invoice/01"
    return {"omitted":{"image_sha256":sha(omitted),"card":old},"reasserted":{"image_sha256":sha(repeated),"card":again},
            "normalized_only":{"proof":normalized["proof"],"native_supplier_receipt":normalized["native_supplier_receipt"]}}
if __name__=="__main__":print(json.dumps(main(),indent=2))
