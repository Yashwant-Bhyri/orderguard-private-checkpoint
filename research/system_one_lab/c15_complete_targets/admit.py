"""Local opt-in pre-admission for the already-public finite-JSON corpus. No model bootstrap."""
import argparse,ast,hashlib,json,sys
from collections import Counter
from pathlib import Path
HERE=Path(__file__).resolve().parent; PRIOR=HERE.parent/"c15_training_packet_preflight"
PINS={"packet.py":"84bc0c7d600fabfebfdd4c9f9676772ecf50121595d9a47975485729deac5f62",
      "preflight.py":"47ebf792f9a320aa2eba235d107ac586327440edbd8c820137a7574c6d84faee"}
def sha(b):return hashlib.sha256(b).hexdigest()
for name,pin in PINS.items():
    if sha((PRIOR/name).read_bytes())!=pin:raise ValueError("preprocessor helper changed")
sys.path.insert(0,str(PRIOR))
import packet as P
import preflight as prev
DEFAULT_DIR=Path.home()/".cache/huggingface/hub/models--Qwen--Qwen2.5-32B-Instruct/snapshots"/prev.SNAP

def reference_targets():
    # Independent of candidate inputs. Existing audited fixture derives answers from the eligible paper source bytes.
    registered,registry=P.create()
    if sha(registered)!="001c04b945fb4afe0938531e71d03114698cbdae3938b388096514645e852dc6":raise ValueError("different development enrollment")
    targets={}
    for line,meta in zip(registered.splitlines(),registry["rows"]):
        messages=json.loads(line)["messages"];key=sha(P.canon(messages[:-1]).encode())
        targets[key]=(meta["case_id"],meta["answer_sha256"])
    return targets
def native_funcs():
    ns=P.fragment(P.TRAIN,{"encode"},{})
    main=next(x for x in ast.parse(P.pinned(P.TRAIN)).body if getattr(x,"name",None)=="main")
    filters=[n.value.generators[0].ifs[0] for n in main.body if isinstance(n,ast.Assign) and isinstance(n.value,ast.ListComp)
             and isinstance(n.targets[0],ast.Name) and n.targets[0].id=="data" and n.value.generators[0].ifs]
    if len(filters)!=1: raise ValueError("native filter changed")
    predicate=compile(ast.Expression(filters[0]),str(P.TRAIN),"eval")
    return ns["encode"],lambda pair:eval(predicate,{"d":pair})
def resolve_tokenizer(path):
    # Validate tokenization graph and template bytes before parsing anything supplied at this path.
    try:
        if any(sha((path/n).read_bytes())!=pin for n,pin in prev.TPINS.items()):return None,"unknown_tokenizer_contract"
    except (FileNotFoundError,PermissionError,NotADirectoryError):return None,"unknown_tokenizer_contract"
    try:return prev.OfflineTemplate(path),None
    except (ImportError,RuntimeError,OSError) as e:return None,"offline_tokenizer_runtime_unavailable"
def judge(row,budget,tok,tok_error,targets,native):
    out={"decision":"drop","reason":None,"native_would_keep":None}
    def reject(reason):return dict(out,reason=reason)
    if tok_error:return reject(tok_error)
    if type(budget)is not int or budget<1:return reject("invalid_budget")
    if not isinstance(row,dict) or set(row)!={"messages"}:return reject("not_enrolled_input_shape")
    m=row["messages"]
    if not isinstance(m,list) or len(m)!=3 or not all(isinstance(z,dict) and set(z)=={"role","content"} and isinstance(z["content"],str) for z in m) or [z["role"] for z in m]!=["system","user","assistant"]:
        return reject("not_enrolled_input_shape")
    match=targets.get(sha(P.canon(m[:-1]).encode()))
    if not match:return reject("unknown_prompt_no_enrolled_target")
    out["case_id"],expected_hash=match; answer=m[-1]["content"]
    try:
        obj=json.loads(answer)
        if not isinstance(obj,dict):return reject("invalid_finite_json_answer")
    except ValueError:return reject("invalid_finite_json_answer")
    if sha(answer.encode())!=expected_hash:return reject("answer_differs_from_enrolled_exact_target")
    encode,keep=native
    prompt=tok.apply_chat_template(m[:-1],tokenize=False,add_generation_prompt=True,enable_thinking=False)
    prefix=tok(prompt)["input_ids"]; full=tok(prompt+answer+tok.eos_token)["input_ids"];ids,labels=encode(tok,m,budget)
    target_ids=[x for x in labels if x!=-100]
    out.update(native_would_keep=bool(keep((ids,labels))),retained_target_tokens=len(target_ids),required_target_tokens=len(full)-len(prefix),
               first_target_index=len(prefix),complete_row_length=len(full))
    if full[:len(prefix)]!=prefix:return reject("prompt_token_boundary_mismatch")
    if not target_ids:return reject("no_target_tokens")
    if ids!=full or len(labels)!=len(full):return reject("partial_target_at_cutoff")
    if labels!=[-100]*len(prefix)+full[len(prefix):] or target_ids[-1]!=tok.t.token_to_id(tok.eos_token):return reject("mask_or_eos_mismatch")
    if tok.t.decode(target_ids,skip_special_tokens=False)!=answer+tok.eos_token:return reject("decoded_target_mismatch")
    return dict(out,decision="keep",reason="complete_exact_answer_and_eos",target_sha256=expected_hash)
def read(dataset,budget,tokenizer_dir):
    targets=reference_targets();native=native_funcs();tok,error=resolve_tokenizer(tokenizer_dir);decisions=[]
    with dataset.open(encoding="utf-8") as f:
        for i,line in enumerate(f,1):
            if not line.strip():continue
            try:row=json.loads(line)
            except ValueError:row=None
            result=judge(row,budget,tok,error,targets,native) if row is not None else {"decision":"drop","reason":"invalid_jsonl_record","native_would_keep":None}
            decisions.append(dict(line=i,**result))
    return {"schema":"og.dev-complete-target-admission/v1","split":"dev_only","max_len":budget,"rows":len(decisions),
            "kept":sum(r["decision"]=="keep" for r in decisions),"dropped":sum(r["decision"]=="drop" for r in decisions),
            "by_reason":dict(Counter(r["reason"] for r in decisions)),"decisions":decisions,"training_started":False}
if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--data",type=Path,default=PRIOR/P.FILE);p.add_argument("--max-len",type=int,required=True)
    p.add_argument("--tokenizer-dir",type=Path,default=DEFAULT_DIR);p.add_argument("--require-all",action="store_true",help="exit 2 for empty input or any dropped row");a=p.parse_args()
    result=read(a.data,a.max_len,a.tokenizer_dir);print(json.dumps(result,sort_keys=True,indent=2))
    if a.require_all and (not result["rows"] or result["dropped"]):raise SystemExit(2)
