"""Generated fictional DEV benchmark and expectation writer. Does not import retrieval code."""
import hashlib,json,pathlib,random
HERE=pathlib.Path(__file__).resolve().parent
OUT=HERE/"frozen"
TYPES=("creep","topic_shift","correct_up","correct_down","abrupt","future_only")
SUBJECT=("dewline","glowline","hushline","reedline","frostline","dawnline")
# Normative expected source version for each category, assigned BEFORE running retrieval.
FINAL={"creep":(10,11,12,13),"topic_shift":(10,10,10,10),"correct_up":(10,11,12,12),"correct_down":(10,11,12,13),"abrupt":(10,10,10,13),"future_only":(10,10,10,10)}
FIX={"correct_up":13,"correct_down":12}
CASES=[("as_known_mid",45,45,(0,20,40)),("before_fix",70,67,(0,20,40,60)),("after_fix",70,85,(0,20,40,60)),("past_valid_latest_known",45,85,(0,20,40)),("future_effect_arrives",95,99,(0,20,40,60,90))]
GOLD={
"creep":("clear","gradual","gradual","clear","gradual"),
"topic_shift":("clear","clear","clear","clear","clear"),
"correct_up":("clear","clear","gradual","clear","gradual"),
"correct_down":("clear","gradual","clear","clear","clear"),
"abrupt":("clear","abrupt","abrupt","clear","abrupt"),
"future_only":("clear","clear","clear","clear","abrupt")}
def h(b):return hashlib.sha256(b).hexdigest()
def save(path,x):path.write_bytes(json.dumps(x,sort_keys=True,ensure_ascii=False,separators=(",",":")).encode()+b"\n")
def main():
    OUT.mkdir(exist_ok=False)
    docs=[];queries=[];gold={};episodes={}
    for variant,seed in enumerate((187,619)):
        for idx,typ in enumerate(TYPES):
            ep=f"dev{variant}-{idx}"; topic=SUBJECT[(idx+variant*2)%6];scope=f"s-{ep}-a";other=f"s-{ep}-b"
            rng=random.Random(seed+idx*101); episodes[ep]=typ
            src={};claims=FINAL[typ]
            def row(sc,day,slot,role,key,eff,text,value=None,occ=None,rev=1):
                c=day*10+slot
                rid=f"{ep}/{sc[-1]}/{c:04}"
                body=text.encode(); out={"id":rid,"episode":ep,"scope":sc,"source_role":role,"claim_key":key,"effective_day":eff,"observed_day":day,"commit":c,"occurrence":occ or f"memo-{day}-{slot}","revision":rev,"text":text,"source_digest":h(body)}
                if value is not None:
                    needle=f"[{value}]".encode()
                    # The framed operative number follows a UTF-8 intro and other numbers.
                    start=body.index(needle)+1; end=start+len(str(value).encode())
                    out.update(start=start,end=end)
                docs.append(out)
                return rid
            for day in range(100):
                # Records ordered by commit in each scoped stream, not arrival position in JSON.
                if day in (0,20,40,60,72) or (day==79 and typ in FIX):
                    eff=90 if day==72 else 60 if day==79 else day
                    if day==72: val=14 if typ=="future_only" else FIX.get(typ,claims[-1])
                    elif day==79:val=FIX[typ]
                    else:val=claims[(0,20,40,60).index(day)]
                    rev=2 if day==79 else 1
                    alias=(topic if (day//20+variant)%2==0 else "channel "+str(idx+11))
                    text=f"記録 {rng.choice(['brass','ivory','water'])} archive 24; {alias} accepted notch [{val}] at service epoch {eff}. Prior duplicate code {val}."
                    rid=row(scope,day,2,"registered","CAL",eff,text,val,f"accepted-{eff}",rev)
                    src[eff,rev]=rid
                    # Wrong scope deliberately collides on logical ID and topic.
                    row(other,day,2,"registered","CAL",eff,text.replace(f"[{val}]",f"[{99-val}]"),99-val,f"accepted-{eff}",rev)
                for j in range(3):
                    # Source changes subject at midstream without changing a registered value.
                    theme=("lantern lenses" if day<45 else "roof gardens") if typ=="topic_shift" else rng.choice(("roof gardens","copper boxes","painted glass","paper lamps"))
                    strong=day%7==idx or (day>40 and typ=="topic_shift")
                    body=(f"{topic} setting drift calibration trend {theme}: draft, discussion only; reading {rng.randrange(8,18)}."
                          if strong else f"{theme} {rng.choice(('routine','survey','archive','batch'))} {day+7}, nonoperative observation.")
                    row(scope,day,4+j,"conversation",None,day,body)
                if day%8==0:
                    v=20+rng.randrange(5);row(scope,day,8,"registered","COLOR",day,f"設定 {topic} setting drift calibration trend; tint [{v}].",v)
            for n,(label,valid,known,days) in enumerate(CASES):
                qid=f"{ep}/{label}"
                queries.append({"id":qid,"episode":ep,"scope":scope,"claim_key":"CAL","valid_at":valid,"known_cut":known*10+9,"query":f"{topic} setting drift calibration trend accepted notch","kind":label})
                chain=[]
                for day in days:
                    ver=2 if day==60 and typ in FIX and known>=79 else 1
                    rid=src[day,ver]; r=next(it for it in reversed(docs) if it["id"]==rid)
                    chain.append({"source_id":rid,"source_digest":r["source_digest"],"start":r["start"],"end":r["end"],"value":int(r["text"].encode()[r["start"]:r["end"]]),"effective_day":day,"revision":ver})
                gold[qid]={"label":GOLD[typ][n],"proof_chain":chain}
    save(OUT/"docs.json",docs);save(OUT/"queries.json",queries);save(OUT/"oracle.json",gold)
    save(OUT/"manifest.json",{"version":"correction-retrieval-development-v1","development_seeds":[187,619],"episodes":episodes,"schema":"scope/role/key, commit (known), effective day (valid), bytes pinned by id/revision/hash/span","count_docs":len(docs),"count_queries":len(queries),"budgets":[5,8],"methods_predeclared":["prefix-local BM25","same BM25 restricted to registered envelopes (without key)","time latest eligible typed rows (without key)","multiscale 32/8/leaf BM25 beam with/without registered-only eligibility","key + role + bitemporal exact metadata baseline (trusted key supplied)"],"primary_metric":"entire revised per-effective-day proof chain present in top k, no partial-chain credit; also mean gold-source recall","controls":["cross-scope duplicating names","topic-only churn is clear","large abrupt change is not gradual","retroactive correction changes old valid-time only after learned","future effective record remains invisible before its effective day","mutated old revision must fail proof check"],"semantics":"For this fixture only: gradual when latest value minus initial >=3 and sequence of distinct levels from earliest to current consists of >=3 contiguous +1 changes; abrupt when same threshold without that path; clear otherwise.","no_oracles_for_selection":True,"files":{k:h((OUT/k).read_bytes()) for k in ('docs.json','queries.json','oracle.json')},"generator_sha256":h(pathlib.Path(__file__).read_bytes())})
    print("FROZEN",len(docs),len(queries),h((OUT/"manifest.json").read_bytes()))
if __name__=="__main__":main()
