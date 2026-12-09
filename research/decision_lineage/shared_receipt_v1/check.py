"""Focused local regression for the two enrolled real domain evaluations; no external input."""
from copy import deepcopy
from demo import *
from binding import cid
def must_refuse(fn,err):
    try:fn()
    except ValueError as e:assert err in str(e),str(e);return
    raise AssertionError("expected refusal: "+err)
def main():
    for name in ("order","plan"):
        c,original,n=read(name);w,computed=build(c,original["inputs"],n);raw=enc(w)
        assert enc(original)==enc(computed)
        assert reopen(raw,CONTRACTS,n,expected_type=c.result[0],expected_unit=c.result[1])==w
        stale=deepcopy(n);stale[original["inputs"][0]]["value"]+=1
        original_domain_value=c.calculate([stale[i] for i in original["inputs"]])["value"]
        assert original_domain_value!=original["value"] # domain functions alone do not promise version binding
        must_refuse(lambda:build(c,original["inputs"],stale),"ID does not match")
        # Valid freshly hashed input, incompatible scope. Binding isn't only a digest comparison.
        refs=list(original["inputs"]);r=deepcopy(n[refs[0]]);r["scope"]={**r["scope"],"other_enrolled_scope":"different"}
        r["id"]=cid({k:v for k,v in r.items() if k!="id"});refs[0]=r["id"];nn={**n,r["id"]:r}
        must_refuse(lambda:build(c,refs,nn),"scope mismatch")
        bad={**w,"value":w["value"]+1};bad["id"]=cid({k:v for k,v in bad.items() if k!="id"})
        must_refuse(lambda:reopen(enc(bad),CONTRACTS,n,expected_type=c.result[0],expected_unit=c.result[1]),"re-evaluated result")
        z=scenario(name);assert z["wrong_requested_measure"]!=c.result[0]
        assert w["explicit_assumptions"]==([original["inputs"][1]] if name=="plan" else [])
        print(name+": canonical original parity; stale operand, newly hashed wrong scope, recomputed wrong result and semantic misuse refused.")
if __name__=="__main__":main()
