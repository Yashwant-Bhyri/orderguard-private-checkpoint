"""No network, accelerators, model assets or real queues. Exercises actual job.py in child processes."""
import hashlib
import importlib.util
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

JOB = Path(__file__).resolve().parents[1] / "job.py"

def run(td, env_value, *, mode="queue", cpu=False, cmd=None, bad=None, behind=False, stopped=False):
    w = Path(td)
    t = w / "inputs/s1train"; t.mkdir(parents=True)
    q = w / "queue"; pend = q/"pending"; pend.mkdir(parents=True)
    marker = w / "ran"
    command = cmd if cmd else [sys.executable, "-c",
                                "from pathlib import Path; import os,sys; Path(sys.argv[1]).write_text('visible='+os.environ['CUDA_VISIBLE_DEVICES'])", str(marker)]
    task = pend/"00.json"; data = {"name":"control", "cmds":[command]}
    task.write_text(json.dumps(data) if bad is None else bad)
    initial = task.read_bytes()
    if behind: (pend/"01.json").write_text(json.dumps({"name":"subsequent", "cmds":[[sys.executable,"-c","pass"]]}))
    if stopped: (q/"STOP").touch()
    plan = w/"plan.json"; plan.write_text(json.dumps({"lanes":[[command]]}))
    env = {"ORDERGUARD_WORKSPACE":str(w), "PATH":os.defpath}
    if env_value is not None: env["CUDA_VISIBLE_DEVICES"] = env_value
    args = [sys.executable, "-B", str(JOB), "--"+mode, str(q if mode=="queue" else plan), "--idle-min", "0"]
    if cpu: args.append("--cpu-only")
    out = subprocess.run(args,env=env,capture_output=True,text=True,timeout=8)
    return dict(exit=out.returncode, marker=marker.read_text() if marker.is_file() else None,
                pending_untouched=task.is_file() and task.read_bytes()==initial,
                pending=sorted(p.name for p in pend.glob("*.json")), running=sorted(p.name for p in (q/"running").glob("*.json")),
                failed=sorted(p.name for p in (q/"failed").glob("*.json")), done=sorted(p.name for p in (q/"done").glob("*.json")),
                output_tree_created=(w/"outputs").exists(), stdout=out.stdout, stderr=out.stderr)


def observe():
    # Header parsing only: no device, worker, output directory or scheduler is opened.
    with tempfile.TemporaryDirectory() as td:
        old = os.environ.get("ORDERGUARD_WORKSPACE")
        try:
            os.environ["ORDERGUARD_WORKSPACE"] = td
            spec = importlib.util.spec_from_file_location("runner_admission_check", JOB)
            module = importlib.util.module_from_spec(spec); spec.loader.exec_module(module)
            parse = module.assigned_cards
            uuid = "GPU-cafecafe-0000-1111-2222-deadbeefcafe"
            assert parse("0") == ["0"] and parse("3,7") == ["3","7"] and parse(uuid) == [uuid]
            assert parse(uuid+",7") is None and parse("0,1,2") is None and parse("garbled") is None
        finally:
            if old is None: del os.environ["ORDERGUARD_WORKSPACE"]
            else: os.environ["ORDERGUARD_WORKSPACE"] = old
    checks=[]
    for case, env, options in [
        ("empty", "", {}), ("unset", None, {}), ("partial_assignment", "0,", {}),
        ("same_device_twice", "0,0", {}), ("disabled", "-1", {}), ("none_plan", None, {"mode":"plan"}),
        ("explicit_cpu", "", {"cpu":True}), ("explicit_cpu_with_inherited_device_hidden", "2", {"cpu":True}),
        ("failed_child_then_successful_task", "", {"cpu":True,"cmd":[sys.executable,"-c","raise SystemExit(7)"],"behind":True}),
        ("bad_json", "", {"cpu":True,"bad":"{"}), ("no_commands", "", {"cpu":True,"bad":'{"name":"empty","cmds":[]}'}),
        ("missing_executable", "", {"cpu":True,"cmd":["/not-an-enrolled-control-executable"]}),
        ("stop", None, {"cpu":True,"stopped":True}), ("explicit_cpu_plan", None, {"cpu":True,"mode":"plan"}),
        ("missing_executable_plan", None, {"cpu":True,"mode":"plan","cmd":["/not-an-enrolled-control-executable"]})]:
        with tempfile.TemporaryDirectory() as td:
            o=run(td,env,**options)
        assert not o["running"]
        if not options.get("cpu"):
            assert o["exit"]==75 and o["pending_untouched"] and o["marker"] is None and not o["output_tree_created"]
        elif case in ("explicit_cpu","explicit_cpu_with_inherited_device_hidden","explicit_cpu_plan"):
            assert o["exit"]==0 and o["marker"]=="visible="
            if options.get("mode")!="plan":
                assert o["done"]==["00.lane0.json"] and not o["failed"] and not o["pending"]
        elif case=="stop":
            assert o["exit"]==0 and o["pending_untouched"] and not o["done"] and o["marker"] is None
        else:
            assert o["exit"]==1
            if options.get("mode")!="plan":
                assert not o["pending"] and o["failed"]==["00.lane0.json"]
            if options.get("behind"):
                assert o["done"]==["01.lane0.json"] and "queue runner finished; 1 failed commands" in o["stdout"]
        checks.append({k:o[k] for k in ("exit","pending_untouched","failed","done","marker")} | {"case":case})
    return {"runner_sha256":hashlib.sha256(JOB.read_bytes()).hexdigest(),"checks":checks,"provider_calls":0,"model_outputs":0,"remote_jobs":0}


if __name__=="__main__":
    print(json.dumps(observe(),indent=2,sort_keys=True))
