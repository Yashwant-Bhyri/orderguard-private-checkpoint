"""Development perturbations are applied to copies, never to the public frozen world."""
import copy, importlib.util, json
from review import load, run, summarize, sha, HERE
from long_world import WORLD

def baseline():
    s=importlib.util.spec_from_file_location("world_reference_reader",WORLD/"baseline.py")
    m=importlib.util.module_from_spec(s);s.loader.exec_module(m)
    return m.decide

def main():
    expected={"23592bbf077096":"KEEP_RESERVED","7250077d91ba9c":"DISCHARGE_EVIDENCED","4ea6952cf548a4":"KEEP_RESERVED"}
    runs=[run(c) for c in expected]
    assert all(r["status"]==expected[r["case"]] and r["reallocatable_units"] is None and r["notify_if_reallocated"] for r in runs)
    posted=next(r for r in runs if r["status"]=="DISCHARGE_EVIDENCED")
    doc,_=load(posted["case"],"full")
    selected=next(i for i,r in enumerate(doc["records"]) if r["id"]==next(e["record_id"] for e in posted["evidence"] if e["kind"]=="posted"))
    ref=baseline();cases={}
    def try_one(label,change,want):
        d=copy.deepcopy(doc);row=d["records"][selected];change(row)
        b=row["text"].encode();row.update(sha256=sha(b),byte_span=[0,len(b)])
        x=summarize(d);assert x["status"]==want,(label,x)
        cases[label]={"new_status":want,"old_reference":ref(d,True)["verdict"],"reason":x.get("reason",x.get("next"))}
    def edit(a,b):
        return lambda r:r.update(text=r["text"].replace(a,b))
    try_one("custodian_only_posted_39_of_scheduled_40",edit("40-unit","39-unit"),"INTERPRET_OR_RECONCILE")
    try_one("settled_receipt_for_another_voucher",edit("Q-17:","Q-18:"),"INTERPRET_OR_RECONCILE")
    try_one("same_settled_words_from_expense_custody",lambda r:r.update(source="ops-custody"),"KEEP_RESERVED")
    try_one("custodian_unenrolled_finality",edit("payment settled.","payment provisionally settled."),"INTERPRET_OR_RECONCILE")
    try_one("later_recorded_settlement_not_known_at_cut",lambda r:r.update(recorded_at="2025-06-01T09:00:00Z"),"KEEP_RESERVED")
    d=copy.deepcopy(doc);d["records"][selected]["text"]+="!"
    assert summarize(d)["status"]=="INTERPRET_OR_RECONCILE"
    for x in runs:
        p,_=load(x["case"],"full")
        by_id={d["id"]:d for d in p["records"]}
        for e in x["evidence"]:
            raw=by_id[e["record_id"]]["text"].encode();a,b=e["span"];assert raw[a:b].decode()==e["literal"] and sha(raw[a:b])==e["span_sha256"]
    print(json.dumps({"public_development_reviews":runs,"perturbed_copies_not_benchmark":cases,"literal_spans_and_tamper_control":"verified"},ensure_ascii=False,indent=2))

if __name__=="__main__":main()
