"""Synthetic transport comparison; run with PYTHONPATH=$PWD/python python -B <this-file>."""
import hashlib
import json
from orderguard_memory.librarian import answer
from orderguard_memory.store import Memory

A,B="paper.alpha","paper.other"
CUT="2026-01-03"
LINE="Synthetic inventory: 37 blue counters."
HEADER={sid:f"[{sid} | 2026-01-01 | note | {scope}]" for sid,scope in ((A,"synthetic/alpha"),(B,"synthetic/other"))}
digest=lambda s:hashlib.sha256(s.encode("utf-8")).hexdigest()

def run():
    db=Memory()
    db.add(A,"2026-01-01","note","synthetic/alpha","inventory",("Padding. "*130)+"\n"+LINE)
    db.add(B,"2026-01-01","note","synthetic/other","inventory",LINE)
    retained=digest(db.get(A)["body"])
    def has_attested_line(prompt,sid):
        # Synthetic header parser only; neither general prompt provenance nor security boundary.
        head=HEADER[sid]
        if head not in prompt: return False
        section=prompt.split(head,1)[1].split("\n> ",1)[0]
        other=HEADER[B if sid==A else A]
        return LINE in section.split(other,1)[0].splitlines()
    outcomes=[]
    for arm in ("opened","relay-omits-alpha","search-excerpts"):
        sender=[]; receiver=[]
        calls=([{"search":"inventory"}] if arm=="search-excerpts" else [{"open":A},{"open":B}])
        def ask(prompt):
            sender.append(prompt)
            if arm=="relay-omits-alpha":
                marker=HEADER[A]
                if marker in prompt:
                    prefix,rest=prompt.split(marker,1)
                    before,sep,after=rest.partition("\n> ")
                    prompt=prefix+marker+before.replace(LINE,"[synthetic relay omission]")+sep+after
            receiver.append(prompt)
            i=len(receiver)-1
            # Fixed probe/citation is intentionally NOT a semantic evaluator.
            return json.dumps(calls[i] if i<len(calls) else {"answer":None,"sources":[A,B]})
        out=answer(ask,db,"Read the synthetic inventory record.","2026-01-03",turns=4,use_tables=False)
        assert retained==digest(db.get(A)["body"]) and db.verify()
        assert [e["exposure"] for e in out["citation_exposure"]["claims"]]==["source_content_shown"]*2
        result={"arm":arm,"alpha_retained":True,"alpha_selected":HEADER[A] in sender[-1],"alpha_exact_rendered":has_attested_line(sender[-1],A),"alpha_exact_received":has_attested_line(receiver[-1],A),"other_exact_received":has_attested_line(receiver[-1],B),"literal_anywhere_received":LINE in receiver[-1],"exposure_label_alpha":out["citation_exposure"]["claims"][0]["exposure"],"sender_sha256":digest(sender[-1]),"receiver_sha256":digest(receiver[-1]),"alpha_body_sha256":retained}
        outcomes.append(result)
    assert [o["alpha_exact_rendered"] for o in outcomes]==[True,True,False]
    assert [o["alpha_exact_received"] for o in outcomes]==[True,False,False]
    assert all(o["alpha_selected"] and o["other_exact_received"] and o["literal_anywhere_received"] for o in outcomes)
    assert outcomes[0]["sender_sha256"]==outcomes[1]["sender_sha256"]
    print(json.dumps(outcomes,indent=2))
if __name__=="__main__": run()
