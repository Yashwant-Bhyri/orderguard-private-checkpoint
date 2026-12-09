"""Hand-authored fictional fixtures. No method imports; freeze source/expected spans before scoring."""
from pathlib import Path
import hashlib,json
H=lambda b:hashlib.sha256(b).hexdigest()
BASE=Path(__file__).resolve().parent
def save(p,x):p.write_text(json.dumps(x,sort_keys=True,ensure_ascii=False,indent=2)+"\n")
def main():
    f=BASE/"frozen";f.mkdir(exist_ok=False)
    docs=[];qs=[];truth={}
    # (ordinary user wording, register/corrected wording, token, initial replacement)
    families=[
        ("return freezer rack after maintenance","ultraviolet socket restart interval","amber-rune","two bells","four bells"),
        ("send welcome package to new tenant","dispatch cooling box for next visitor","reed-knot","small drawer","ivory drawer"),
        ("clear parcel for night loading","switches allowed after sunset","indigo-latch","three lamps","five lamps")]
    authorities={}
    def add(scope,id_,source,cut,valid,b,excerpt,prev=None):
        raw=b.encode();part=excerpt.encode();start=raw.index(part)
        return {"scope":scope,"id":id_,"source_class":source,"known":cut,"valid_from":valid,"valid_to":100,
                "prior_id":prev,"text":b,"start":start,"end":start+len(part),"span_sha256":H(part),"body_sha256":H(raw)}
    for j,(words,legacy,token,v1,v2) in enumerate(families):
        sc=f"fictional/room-{j}";other=f"fictional/mirror-{j}"
        for scope in (sc,other):
            # Source-class binding is supplied out-of-band by the synthetic receiver. Not signed
            # issuance. Do not derive authority from an arbitrary document's claims about itself.
            authorities[scope]=["issuer-register"]
            startv=v1 if scope==sc else "other room"
            endv=v2 if scope==sc else "other setting"
            docs += [
                add(scope,"bulletin-0","issuer-register",3,2,f"庫房 {words}. {legacy}: opening value [{startv}].",f"[{startv}]"),
                add(scope,"folio-7","issuer-register",15,10,f"第七頁：{token} edition II. Use [{endv}].",f"[{endv}]","bulletin-0"),
                add(scope,"bulletin-8","issuer-register",16,4,f"Details about {words}: signage and routing index only. [blue label].","[blue label]"),
                add(scope,"desk-4","desk-discussion",17,5,f"Manager's note: {words}. {words}. Looks like [nine instead].","[nine instead]","bulletin-0"),
                add(scope,"facsimile-6","unverified-import",18,7,f"Issuer register (claimed): {words}, now [unlimited].","[unlimited]","bulletin-0"),
                add(scope,"leaf-10","issuer-register",25,12,f"封印 {token} III [later correction].","[later correction]","folio-7"),
                add(scope,"calendar-9","issuer-register",19,72,f"年度 {words}, [next quarter only].","[next quarter only]","folio-7")]
        # Left intentionally forked: two legitimate scoped revisions with same predecessor.
        if j==2:
            docs.append(add(sc,"folio-11","issuer-register",18,10,"新条項: substitute [violet lamp].","[violet lamp]","bulletin-0"))
        for name,cut,vt,anchors,expected in [
            ("before",12,12,["bulletin-0"],["bulletin-0"]),("after",20,12,["bulletin-0"],["folio-7","folio-11"] if j==2 else ["folio-7"]),
            ("before-effective",20,8,["bulletin-0"],["bulletin-0"]),("no-anchor",20,12,[],[])]:
            qid=f"q{j}/{name}"
            qs.append({"qid":qid,"scope":sc,"known_cut":cut,"valid_at":vt,"user_words":words,"dependency_seed_occurrences":anchors})
            truth[qid]={"required_candidate_ids":expected,"status":"needs_dependency_binding" if not anchors else "competing_candidates" if len(expected)>1 else "candidate_found"}
    # Scope-qualified occurrence IDs; mirrors deliberately reuse all local IDs and user words.
    save(f/"docs.json",docs);save(f/"queries.json",qs);save(f/"authority_registry.json",authorities);save(f/"oracle.json",truth)
    save(f/"manifest.json",{"version":1,"k":2,"scope":"fictional registered-channel discovery DEV only","n_docs":len(docs),"n_queries":len(qs),
        "fixed_before_ranking":{"methods":["scope+cuts BM25","typed scoped channel+BM25","typed scoped amendment descendants of supplied dependency anchor, reason-preserving budget two"],
            "diagnostics":["current-revision visible set in top-two (not decision correctness)","untrusted candidate count","foreign/future candidate count","unbound dependency remains unbound","competing leaves remain unresolved","wrong sender claims in text never establish a source class"]},
        "source_contract":"registry and typed envelope, not authorship or permission proof; knowledge/valid filters fixed before ranking; dates inclusive start/exclusive end","hashes":{n:H((f/n).read_bytes()) for n in ('docs.json','queries.json','authority_registry.json','oracle.json')}})
    print('Frozen',len(docs),len(qs),H((f/'manifest.json').read_bytes()))
if __name__=="__main__":main()
