"""Exercise real librarian SQL+default returned citations; independently validate bytes and refusal controls."""
from cell import D,cell,enrolled,closing,sqlite3,Memory,sha
from build import A,B
from orderguard_memory import librarian as L
import json
scope="paper/estuary";sel=("bills",2,"amount",B)
raw,_=enrolled("carried",scope)
with closing(sqlite3.connect(":memory:")) as db:
    db.deserialize(raw);db.execute("PRAGMA query_only=ON");m=Memory(db=db)
    asked=[]
    def scripted(prompt):
        asked.append(prompt)
        return ('{"sql":"SELECT row_id, amount, source FROM bills"}' if len(asked)==1
                else '{"answer":680,"sources":["amendment/02"]}')
    baseline=L.answer(scripted,m,"What source supports the open bill amount?",B)
    assert '[2, 680.0, "amendment/02"]' in asked[1] and baseline["sources"]==["amendment/02"]
    w=m.why(2);assert w["row"]["source"]=="amendment/02" and w["quotes"]["amount"]=="USD 680.00"
    assert "680" not in m.get("amendment/02")["body"]
    positive=cell("carried",scope,*sel);p=positive["proof"]
    assert positive["status"]=="ONE_COMPATIBLE_EXACT_SOURCE" and p["source_id"]=="invoice/01"
    sid=p["source_id"];field=p["field"];assert field=="body";b=db.execute("SELECT body FROM log WHERE id=?",(sid,)).fetchone()[0].encode()
    lo,hi=p["utf8_bytes"];assert sha(b)==p["field_sha256"] and b[lo:hi]==b"USD 680.00" and sha(b[lo:hi])==p["quote_sha256"]
older=cell("carried",scope,"bills",1,"amount",A)
assert older["proof"]["source_id"]=="invoice/01" and cell("carried",scope,"bills",2,"amount",A)["status"]=="ROW_NOT_VISIBLE"
assert cell("carried",scope,"bills",1,"amount",B)["status"]=="ROW_NOT_VISIBLE"
amend=cell("carried",scope,"bills",2,"due",B);assert amend["proof"]["source_id"]=="amendment/02"
image,_=enrolled("ambiguous",scope)
assert (D/"fixture/ambiguous-explicit.sqlite").read_bytes()==image
assert sha(image)=="300db44cd20ef822ae6887e3566edd740f085addb6969143d0c21bd46ff699e8"
amb=cell("ambiguous",scope,*sel);assert amb["status"]=="AMBIGUOUS_COMPATIBLE_SOURCE" and amb["proof"] is None
norm=cell("normalized",scope,*sel);assert norm["status"]=="NO_EXACT_SOURCE_BYTES" and norm["proof"] is None
try:cell("carried","another/book",*sel)
except ValueError as e:assert str(e)=="SCOPE_NOT_ENROLLED"
else:raise AssertionError("cross scope")
print(json.dumps({"native_default_scripted_response":baseline,"default_sql_exposed":[2,680,"amendment/02"],
    "positive":positive,"actual_new_due_date_proof":amend["proof"],
    "ambiguous_hypotheses_identical_image_sha256":sha(image),"ambiguous":amb["status"],
    "normalized_only":norm["status"],"older_and_superseded_visibility":"checked","cross_scope":"refused"},indent=2))
