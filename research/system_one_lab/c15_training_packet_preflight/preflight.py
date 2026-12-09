"""Execute the frozen trainer's dataset expressions and encode() only, with a cached real Qwen vocabulary."""
import argparse,ast,hashlib,json,os,sys
from pathlib import Path
from types import SimpleNamespace
import packet as P

SNAP="5ede1c97bbab6ce5cda5812749b4c0bdf79b18dd"
TPINS={"tokenizer.json":"c0382117ea329cdf097041132f6d735924b697924d6f6fc3945713e96ce87539","tokenizer_config.json":"5b5d4f65d0acd3b2d56a35b56d374a36cbc1c8fa5cf3b3febbbfabf22f359583"}
def libs():
    # Use pre-existing distributions only. No installs, model libraries, weights, network, or mutable cache writes.
    from importlib.util import find_spec
    root=Path.home()/".cache/uv/archive-v0"
    for mod,version in (("markupsafe","3.0.3"),("jinja2","3.1.6"),("tokenizers","0.22.2")):
        if not find_spec(mod):
            opts=sorted(root.glob("*/"+mod+"-"+version+".dist-info"))
            if not opts:raise RuntimeError(f"offline dependency unavailable: {mod}")
            if mod=="markupsafe":
                abi=f"cpython-{sys.version_info.major}{sys.version_info.minor}-"
                opts=sorted(opts,key=lambda v: not any(abi in n.name for n in (v.parent/mod).glob("*.so")))
            sys.path.append(str(opts[0].parent))
    from tokenizers import Tokenizer
    from jinja2.sandbox import ImmutableSandboxedEnvironment
    return Tokenizer,ImmutableSandboxedEnvironment
class OfflineTemplate:
    def __init__(self,directory):
        Tokenizer,Env=libs()
        for n,pin in TPINS.items():
            if P.h((directory/n).read_bytes())!=pin:raise ValueError(f"unrecognized tokenizer artifact: {n}")
        config=json.loads((directory/"tokenizer_config.json").read_bytes())
        self.t=Tokenizer.from_file(str(directory/"tokenizer.json"))
        self.eos_token=config["eos_token"]; self.template=Env(trim_blocks=True,lstrip_blocks=True).from_string(config["chat_template"])
    def __call__(self,text,add_special_tokens=False):
        return {"input_ids":self.t.encode(text,add_special_tokens=add_special_tokens).ids}
    def apply_chat_template(self,messages,tokenize,add_generation_prompt,enable_thinking):
        assert not tokenize and not enable_thinking and add_generation_prompt
        return self.template.render(messages=messages,add_generation_prompt=True,enable_thinking=False,tools=None)
def native(tok,max_len):
    tree=ast.parse(P.pinned(P.TRAIN)); main=next(n for n in tree.body if getattr(n,"name",None)=="main")
    # Extract the actual rows/encoded examples/filter assignments verbatim; trainer main loads model *before* these.
    assigns=[n for n in main.body if isinstance(n,ast.Assign) and len(n.targets)==1 and isinstance(n.targets[0],ast.Name) and n.targets[0].id in {"rows","data"}]
    if [n.targets[0].id for n in assigns]!=["rows","data","data"]:raise ValueError("trainer data path changed")
    ns=P.fragment(P.TRAIN,{"encode"},{"a":SimpleNamespace(data=str(P.HERE/P.FILE),max_len=max_len),"tok":tok,"json":json})
    exec(compile(ast.Module(body=assigns,type_ignores=[]),str(P.TRAIN),"exec"),ns)
    return ns["rows"],ns["data"]
def inspect(directory):
    b,m=P.create()
    if (P.HERE/P.FILE).read_bytes()!=b or json.loads((P.HERE/"split_manifest.json").read_bytes())!=m:raise ValueError("packet or manifest mismatch")
    tok=OfflineTemplate(directory);rows,examples=native(tok,4096)
    if len(examples)!=len(rows):raise ValueError("trainer discarded a development row")
    results=[]
    for row,(ids,labels) in zip(rows,examples):
        msgs=row["messages"]; target=msgs[-1]["content"]
        prefix=tok.apply_chat_template(msgs[:-1],tokenize=False,add_generation_prompt=True,enable_thinking=False)
        pids=tok(prefix)["input_ids"]; targetids=ids[len(pids):]
        if (ids[:len(pids)]!=pids or labels!=[-100]*len(pids)+targetids or tok.t.decode(targetids,skip_special_tokens=False)!=target+tok.eos_token
            or targetids[-1]!=tok.t.token_to_id(tok.eos_token)):raise ValueError("loss spans do not exactly match the assistant text and EOS")
        # This specific template branch has no tools or extra roles. Check its rendered prompt independently.
        exact="".join("<|im_start|>"+z["role"]+"\n"+z["content"]+"<|im_end|>\n" for z in msgs[:-1])+"<|im_start|>assistant\n"
        if prefix!=exact:raise ValueError("unexpected chat framing")
        results.append({"input_tokens":len(ids),"prompt_tokens_masked":len(pids),"assistant_plus_eos_tokens":len(targetids),
                        "first_target_mask_index":len(pids),"ids_sha256":P.h(P.canon(ids).encode()),"labels_sha256":P.h(P.canon(labels).encode()),
                        "decoded_target_exactly_assistant_and_eos":True,"last_target_id":targetids[-1]})
    renamed={"case_id":"renamed-paper-pair","evidence_content_sha256":m["rows"][0]["packet"]["evidence_content_sha256"]}
    return {"schema":"og.sft-offline-preflight/v1","rows":len(rows),"roots":1,"split":"dev_only","trainer_sha256":P.PINS[P.TRAIN],
            "preprocessor":"native train_lora.py row loader, encode and empty-target filter, AST-isolated; no trainer main or AutoTokenizer bootstrap",
            "tokenizer":"locally cached Qwen2.5-32B-Instruct tokenizer.json + its exact saved Jinja template via minimal wrapper, not target production model validation",
            "tokenizer_snapshot":SNAP,"tokenizer_pins":TPINS,"max_len":4096,"masks":results,
            "max_len_8_rows_survive_native_filter":len(native(tok,8)[1]),"holdout_same_root":P.holdout_screen({"root_id":P.ROOT_ID},m["rows"]),
            "holdout_renamed_exact_evidence":P.holdout_screen(renamed,m["rows"]),"unknown_holdout":"not cleared",
            "training_performed":False,"model_quality_measured":False}
if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--tokenizer-dir",type=Path,default=Path.home()/".cache/huggingface/hub/models--Qwen--Qwen2.5-32B-Instruct/snapshots"/SNAP)
    a=p.parse_args();print(json.dumps(inspect(a.tokenizer_dir),sort_keys=True,indent=2))
