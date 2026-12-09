"""Scripted read in the real study writer/scorer. No previous world, model, broker or feed."""
import builtins
import contextlib
import datetime
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[5]
ALONE = ROOT/"research/system_one/experiments/alone.py"
spec = importlib.util.spec_from_file_location("fresh_shelf_study", ALONE)
study = importlib.util.module_from_spec(spec); spec.loader.exec_module(study)
from orderguard_memory import Memory
from orderguard_trade.look import Look
from orderguard_trade.look_advisory import read_advisory

NOW = datetime.datetime(2026,3,17,12,tzinfo=datetime.timezone.utc).timestamp()
SOURCE = "paper-shelf-original"
TEXT = "The museum's blue shelf is closed for inventory this Tuesday."
CASES = [
    ("A", "go", []),
    ("B", "stop: Tuesday inventory closes this shelf.", [SOURCE]),
    ("C", "stop: Tuesday inventory closes this shelf.", []),
    ("D", "The record is insufficient.", []),
    ("E", None, []), # no memory records
    ("F", "stop: staff needs to review this shelf.", ["unopened-paper-source"]),
    ("G", None, []), # backend unavailable
]

def fixture(code):
    mem=Memory()
    if code!="E":mem.add(SOURCE, "2026-03-16T09:00:00Z", "archive","museum desk","shelf inventory",TEXT)
    return mem


def reader(answer, ids, calls):
    def ask(p):
        calls.append(p)
        if answer is None: raise RuntimeError("synthetic unreached reader")
        if len(calls)==1: return json.dumps({"open":SOURCE})
        if len(calls)==2:
            assert TEXT in p
            return json.dumps({"answer":answer, "sources":ids})
        raise AssertionError("unexpected repeated read")
    return ask


def run():
    quote="Inspect this Tuesday's archive shelf plan."
    before=[];after=[];calls=[]; real_import = builtins.__import__
    def forbid(*a,**k): raise AssertionError("external transport disabled")
    def local_import(name,*args,**kwargs):
        if name.split(".")[0] in {"forward","selforg","rsworld","experiments"}:
            raise AssertionError("held corpus/provider module unavailable")
        return real_import(name,*args,**kwargs)
    with tempfile.TemporaryDirectory() as tmp, contextlib.ExitStack() as s:
        for fn in ("socket.socket.connect","httpx.get","httpx.post","httpx.Client.send"):
            s.enter_context(patch(fn,side_effect=forbid))
        s.enter_context(patch("builtins.__import__", side_effect=local_import))
        dbs={code:fixture(code) for code,_,_ in CASES}
        for db in dbs.values():s.callback(db.db.close)
        chosen = {}
        callbacks = {}
        def requests():
            for code,reply,ids in CASES:
                callbacks[code] = []
                chosen["reader"] = reader(reply, ids, callbacks[code])
                yield ("paper-museum",0,code,dbs[code],quote,NOW)
        for code,reply,ids in CASES:
            capture = []
            try: v=Look(dbs[code],reader(reply,ids,capture)).check(quote,NOW)
            except RuntimeError: v="CHECK_UNAVAILABLE_OR_UNCLEAR"
            before.append({"case":code,"returned":v})
        f=Path(tmp)/"fresh.jsonl"
        study.strict_run("fresh", requests=requests(), ask=lambda p: chosen["reader"](p), path=f)
        for line in f.read_text().splitlines():
            r=json.loads(line); a=r["advisory"]; c=a["citations"]
            after.append({"case":r["item"],"outcome":a["status"],"basis":a["basis"],"reason":a["reason_as_given"],
                          "claimed_source_exposure":None if c is None else
                          [[i["claimed"],i["exposure"]] for i in c["claims"]],"permission":a["permission"]})
        counts=study.strict_score("fresh",path=f)
        cli=subprocess.run([sys.executable,"-B",str(ALONE),"fresh","strict-score",str(f)],capture_output=True,text=True,check=True)
        assert json.loads(cli.stdout)==counts
        calls=[len(callbacks[code]) for code,_,_ in CASES]
    return {"before_native_look":before,"after_actual_study_writer":after,"strict_score_cli":counts,
            "scripted_turns_per_new_read":calls,"scope":"Seven fresh script paths; not a model or an accuracy benchmark."}

if __name__=="__main__":print(json.dumps(run(),sort_keys=True,indent=2))
