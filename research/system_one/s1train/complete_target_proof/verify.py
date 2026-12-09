"""Exercise the real trainer CLI on published development bytes only, offline; guard against model-library imports."""
import argparse,hashlib,json,os,subprocess,sys,tempfile
from pathlib import Path
HERE=Path(__file__).resolve().parent; TRAIN=HERE.parent/"train_lora.py"; ROOT=HERE.parents[3]
DATA=ROOT/"research/system_one_lab/c15_training_packet_preflight/dev_only.messages.jsonl"
DIGEST="001c04b945fb4afe0938531e71d03114698cbdae3938b388096514645e852dc6"
SNAP="5ede1c97bbab6ce5cda5812749b4c0bdf79b18dd"
BASE=Path.home()/".cache/huggingface/hub/models--Qwen--Qwen2.5-32B-Instruct/snapshots"/SNAP
def sha(raw):return hashlib.sha256(raw).hexdigest()
def environment(sentinel):
    # Use installed distributions or already-cached unpacked wheels. No installation or downloads.
    from importlib.util import find_spec
    paths=[str(sentinel),os.environ.get("PYTHONPATH","")]
    for m,v in (("markupsafe","3.0.3"),("jinja2","3.1.6"),("tokenizers","0.22.2")):
        if find_spec(m):continue
        opts=sorted((Path.home()/".cache/uv/archive-v0").glob("*/"+m+"-"+v+".dist-info"))
        if not opts:raise RuntimeError("offline verification dependency unavailable: "+m)
        if m=="markupsafe":
            tag=f"cpython-{sys.version_info.major}{sys.version_info.minor}-"
            opts=sorted(opts,key=lambda p:not any(tag in f.name for f in (p.parent/m).glob("*.so")))
        paths.append(str(opts[0].parent))
    return {**os.environ,"HF_HUB_OFFLINE":"1","TRANSFORMERS_OFFLINE":"1","PYTHONPATH":os.pathsep.join(paths),"PYTHONDONTWRITEBYTECODE":"1"}
def run(base=BASE):
    raw=DATA.read_bytes()
    if sha(raw)!=DIGEST:raise ValueError("fixture changed")
    with tempfile.TemporaryDirectory() as d:
        tmp=Path(d); guard=tmp/"guard";guard.mkdir();out=tmp/"not_created"; env=environment(guard)
        for lib in ("torch","transformers","peft"):
            (guard/(lib+".py")).write_text("raise AssertionError('model library imported on a pre-model path')\n")
        rows=list(map(json.loads,raw.splitlines()))
        broken=tmp/"broken.jsonl"; rows[0]["messages"][-1]["content"]='{"premature":'
        rows[1]["messages"][-1]["content"]='{"duplicate":1,"duplicate":2}'
        broken.write_bytes(b'not-json\n'+b'\n'.join(json.dumps(r).encode() for r in rows)+b'\n')
        empty=tmp/"empty.jsonl";empty.write_bytes(b"\n")
        def call(limit,expected,*,doc=DATA,directory=base,strict_train=False,pin=None):
            args=[sys.executable,"-B",str(TRAIN),"--base",str(directory),"--data",str(doc),"--max-len",str(limit),
                  *(["--require-complete-targets","--out",str(out)] if strict_train else ["--preflight-only"])]
            if pin is not None:args+=["--expected-data-sha256",pin]
            p=subprocess.run(args,env=env,capture_output=True)
            if p.returncode!=expected:raise AssertionError((expected,p.returncode,p.stderr.decode()[-400:]))
            if out.exists():raise AssertionError("output created before admission")
            return json.loads(p.stdout)
        runs={"partial_preflight":call(525,2),"exact_first_boundary":call(533,2),"complete_preflight":call(665,0,pin=DIGEST),
              "bad_json":call(665,2,doc=broken),"unknown_tokenizer":call(665,2,directory=tmp/"missing"),
              "strict_training_zero_accepted":call(525,2,strict_train=True),"strict_training_empty":call(665,2,strict_train=True,doc=empty),
              "wrong_source_digest":call(665,2,pin="0"*64)}
        assert runs["partial_preflight"]["decisions"][0]["target_tokens_present"]==7
        assert runs["partial_preflight"]["decisions"][0]["target_tokens_required"]==15
        assert runs["exact_first_boundary"]["kept"]==1 and runs["exact_first_boundary"]["dropped"]==1
        assert runs["complete_preflight"]["kept"]==2 and runs["complete_preflight"]["dropped"]==0
        assert runs["bad_json"]["by_reason"]=={"invalid_dataset_json":1,"invalid_assistant_json_object":2}
        assert runs["strict_training_zero_accepted"]["kept"]==0 and runs["strict_training_empty"]["dataset_error"]=="empty_dataset"
        assert runs["unknown_tokenizer"]["dataset_error"]=="unknown_tokenizer_contract" and runs["wrong_source_digest"]["dataset_error"]=="dataset_digest_mismatch"
        return {"calls":runs,"real_trainer_sha256":sha(TRAIN.read_bytes()),"helper_sha256":sha((TRAIN.parent/"complete_targets.py").read_bytes()),
                "fixture_sha256":DIGEST,"model_imports_attempted":False,"training_or_weights_loaded":False,"output_directory_created":False}
if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--base",type=Path,default=BASE);a=p.parse_args()
    print(json.dumps(run(a.base),sort_keys=True,indent=2))
