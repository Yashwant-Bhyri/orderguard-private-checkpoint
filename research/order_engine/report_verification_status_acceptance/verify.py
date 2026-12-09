"""Independent contract regression on before+current paired fixture; stdout only."""
from pathlib import Path
import hashlib,json
from capture import run
here=Path(__file__).parent
pin=lambda file:hashlib.sha256((here/file).read_bytes()).hexdigest()
assert pin("before.json")=="a785cfdb6fe18e44973792ce48658012ebb228dad5f31bdb9d67964274286ee3"
assert pin("EXPECTATIONS.md")=="9db06ff72d69c465e39226f9b3dd609d36e1d95d8cf85ff9909413fd808ade79"
prior=json.loads((here/"before.json").read_bytes())["out"]
now=run()["out"]
baseline={"outage_draft":("unavailable","none_decided",0,3,3),
          "positive_while_unavailable":("unavailable","none_decided",0,1,0),
          "recovered_exact":("returned_order_rows","all_decided_in_scope",1,0,0),
          "recovered_original_draft":("returned_order_rows","none_decided",0,4,4),
          "recovered_mixed":("returned_order_rows","partly_decided",1,1,1)}
for k,expected in baseline.items():
    r=now[k]["result"]; e=r["evidence"]; n=e["sentence_counts"]
    assert now[k]["draft"]==prior[k]["draft"] and "evidence" not in prior[k]["result"]
    assert e["scope"]=="reported_paper_order_state_only"
    assert r["verdict"]==prior[k]["result"]["verdict"]
    assert (e["receiver_read"],e["coverage"],n["supported"],n["unknown"],n["outside_order_state_grammar"])==expected and n["contradicted"]==0
    assert {"account_holdings","cash_balance","venue_execution","owner_delivery","whole_report_truth"}<=set(e["not_established"])
    if n["supported"]: assert [o["order_ids"] for o in r["order_state_checks"] if o["status"]=="supported"]==[["L-00001"]]
print("OK: frozen outage ≠ recovered exact ≠ mixed evidence. No order, message or model invocation.")
