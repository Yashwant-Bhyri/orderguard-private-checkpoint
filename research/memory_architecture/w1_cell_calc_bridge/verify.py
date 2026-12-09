from bridge import b,R,RULE,U,contract,make,show,D
from hashlib import sha256
import json,subprocess,sys
def v(job,d):return show(make("tracked",job,d)[0],"tracked",job,d)
def brief(x):
    return [x["value_cents"],x["operands"][1]["read"]["original_source"],x["operands"][1]["read"]["mode"],x["receipt_id"]]
alpha=[v("Alpha",d) for d in (5,7,8)];beta=[v("Beta",d) for d in (5,7,8)]
assert [x["value_cents"] for x in alpha]==[15000,15000,19200]
assert [x["operands"][1]["read"]["original_source"] for x in alpha]==["quote/A-initial","quote/A-renewed","quote/A-correction"]
assert [x["operands"][1]["read"]["mode"] for x in alpha]==["inherited","inherited","changed"]
assert [x["operands"][1]["source"]["span"]["quote"] for x in alpha]==["125 US cents per copy","125 US cents per copy","160 US cents per copy"]
assert len({x["operands"][0]["id"] for x in alpha})==1 and len({x["operands"][1]["id"] for x in alpha})==3
assert all(x["value_cents"]==15000 for x in beta) and len({x["computed_node_id"] for x in beta})==1
# Fabricate a mathematically valid receipt for the right job, requested day and price,
# but anchored to the earlier (genuine, same integer) supplier for this cell.
wrong_nodes=make("tracked","Alpha",5)[0]["nodes"];ids=list(wrong_nodes)
wrong_receipt,_=b.build(contract(7),ids,wrong_nodes);p={"receipt":wrong_receipt,"nodes":wrong_nodes}
assert b.reopen(b.enc(wrong_receipt),{RULE:contract(7)},wrong_nodes,expected_type=R,expected_unit=U)["value"]==15000
try:show(p,"tracked","Alpha",7)
except ValueError as e:assert "DOES_NOT_MATCH_ENROLLED" in str(e);refusal=str(e)
else:raise AssertionError("equal-number wrong supplier accepted")
cache=(D/"fixture/cache-alpha-day7.json").read_bytes()
got=subprocess.run([sys.executable,"-B",str(D/"bridge.py"),"Alpha","--day","7","--cached",str(D/"fixture/cache-alpha-day7.json")],capture_output=True)
assert got.returncode==0 and json.loads(got.stdout)==alpha[1]
neg=subprocess.run([sys.executable,"-B",str(D/"bridge.py"),"Alpha","--day","7","--image","legacy"],capture_output=True)
g=json.loads(neg.stdout);assert neg.returncode==2 and g["value_cents"] is None and "legacy" in g["reason"]
print(json.dumps({"alpha_days_5_7_8":list(map(brief,alpha)),"unrelated_beta_amount_and_computation_unchanged":[15000,beta[0]["computed_node_id"]],
       "independent_alpha_copies_operand_unchanged":alpha[0]["operands"][0]["id"],
       "same_number_old_supplier_at_same_cut_refused":refusal,"current_cache_reopened_sha256":sha256(cache).hexdigest(),
       "legacy_missing_origin":g},indent=2))
