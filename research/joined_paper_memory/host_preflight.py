"""Readiness for the pinned #8 historical reproduction, not approval or a product run.

From the combined tree: python -B research/joined_paper_memory/host_preflight.py
Exit 0 = prerequisites observed. Exit 2 = blocked; public stdout contains only a
reason code. Never fetches dependencies, opens a ledger, or starts a paper server.
"""
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
JOIN = "4304f47507902267fa4277a655b8f184825c8a5e"
PAPER = "27c66b030ecaab80948161d2283b668b94d9fedd"
MEMORY = "21d4a4b8c9bc19f294b75f60be10edc6df1f22d0"
MANIFESTS = ("package-lock.json", "package.json", "pyproject.toml")
DIRS = ("python", "receiver", "packages", "research/memory_architecture/w1_native_held_review_acceptance",
        "research/joined_paper_memory")
CODE = {".py",".js",".mjs",".cjs",".ts",".mts"}
EXTRA = {"research/joined_paper_memory/" + x for x in ("host_preflight.py","test_host_preflight.py")}
SANDBOX = Path("/usr/bin/sandbox-exec")


class Blocked(Exception):
    pass


def require(ok, code):
    if not ok:
        raise Blocked(code)


def platform_check(system, executable):
    require(system == "darwin", "UNSUPPORTED_PLATFORM")
    require(executable.is_file() and os.access(executable,os.X_OK), "SANDBOX_EXEC_MISSING")


def source_receipt(repo):
    def git(*args):
        try:
            return subprocess.run(["/usr/bin/git","-C",str(repo),*args],check=True,capture_output=True,timeout=15,
                                 env={"PATH":os.defpath,"GIT_NO_REPLACE_OBJECTS":"1","GIT_CONFIG_NOSYSTEM":"1",
                                      "GIT_CONFIG_GLOBAL":os.devnull}).stdout
        except (OSError,subprocess.SubprocessError):
            raise Blocked("PINNED_GIT_HISTORY_UNAVAILABLE") from None
    for pin,tip in ((PAPER,JOIN),(MEMORY,JOIN),(JOIN,"HEAD")):
        git("merge-base","--is-ancestor",pin,tip)
    records=git("ls-tree","-r","-z",JOIN,"--",*MANIFESTS,*DIRS)
    checked=set()
    for line in records.split(b"\0"):
        if not line: continue
        meta, relative=line.split(b"\t",1); name=relative.decode(); path=repo/name
        if path.suffix not in CODE and name not in MANIFESTS: continue
        mode,kind,pin=meta.split()
        require(kind==b"blob" and mode in {b"100644",b"100755"} and path.is_file()
                and path.resolve()==path and path.stat().st_size <= 32*1024*1024,"SOURCE_FILE_UNAVAILABLE")
        raw=path.read_bytes()
        actual=hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()
        require(actual==pin.decode(),"SOURCE_BYTES_DIFFER")
        checked.add(name)
    require(set(MANIFESTS)<=checked and "research/joined_paper_memory/network_boundary.py" in checked,
            "PINNED_SOURCE_INCOMPLETE")
    # Refuse an extra importable module shadowing a pinned one in these source roots.
    for prefix in DIRS:
        for root,dirs,files in os.walk(repo/prefix):
            dirs[:]=[d for d in dirs if d not in ("node_modules","__pycache__")]
            require(not any((Path(root)/d).is_symlink() for d in dirs),"UNEXPECTED_SOURCE_DIRECTORY_LINK")
            for f in files:
                p=Path(root)/f
                if p.suffix in CODE:
                    require(p.relative_to(repo).as_posix() in checked|EXTRA, "UNPINNED_SOURCE_MODULE")
    return {"joined_pin":JOIN,"paper_pin":PAPER,"memory_pin":MEMORY,"checked_code_and_manifest_files":len(checked)}


NODE = """
import fs from 'node:fs';
import {DatabaseSync} from 'node:sqlite';
import {register} from 'tsx/esm/api';
import {pathToFileURL} from 'node:url';
const root=process.cwd(), pkg=f=>JSON.parse(fs.readFileSync(root+'/'+f,'utf8'));
const l=pkg('package-lock.json'), ts=pkg('node_modules/tsx/package.json').version;
const web=pkg('node_modules/@simplewebauthn/server/package.json').version;
if(l.packages['node_modules/tsx'].version!==ts || l.packages['node_modules/@simplewebauthn/server'].version!==web)process.exit(2);
const {nodeProblem}=await import('./receiver/bridge/preflight.mjs');
if(nodeProblem())process.exit(2);
await import('@simplewebauthn/server');
if(!fs.existsSync(root+'/node_modules/tsx/dist/loader.mjs'))process.exit(2);
const unreg=register();
try{
  const m=await import(pathToFileURL(root+'/receiver/core/paper-held-review.ts'));
  if(typeof m.readHeldReview!=='function')process.exit(2);
  const db=new DatabaseSync(':memory:'); if(db.prepare('select 1 as n').get().n!==1)process.exit(2); db.close();
}finally{unreg();}
console.log(JSON.stringify({node:process.versions.node,tsx:ts,webauthn:web,sqlite:'in-memory',stock_module_imported:true}));
"""
PY = """
import sys,json,asyncio
from pathlib import Path
sys.path.insert(0,str(Path(sys.argv[1])/'python'))
from importlib.metadata import version
import re
from orderguard_mcp.server import build_server
from orderguard_memory.current_evidence import Enrollment
from mcp.client.stdio import stdio_client
v=version('mcp')
names={t.name for t in asyncio.run(build_server().list_tools())}
parts=re.fullmatch(r'1[.]([0-9]+)[.]([0-9]+)',v)
if not parts or int(parts[1])<9 or 'read_current_memory_evidence' not in names: sys.exit(2)
print(json.dumps({'python':sys.version.split()[0],'mcp':v,'current_memory_tool_listed':True}))
"""


def dependency_run(prefix, argv, cwd, env, code):
    try:
        r=subprocess.run([*prefix,*argv],cwd=cwd,env=env,stdin=subprocess.DEVNULL,
                         capture_output=True,timeout=25,close_fds=True)
        require(r.returncode==0, code)
        return json.loads(r.stdout)
    except (OSError,subprocess.SubprocessError,ValueError):
        raise Blocked(code) from None


def main():
    platform_check(sys.platform,SANDBOX)
    require(sys.version_info >= (3,11) and not sys.flags.optimize,"PYTHON_VERSION_UNSUPPORTED")
    src=source_receipt(ROOT)
    # Load this helper only after checking its on-disk blob against the actual #8 pin.
    spec=importlib.util.spec_from_file_location("joined_network",HERE/"network_boundary.py")
    boundary=importlib.util.module_from_spec(spec); spec.loader.exec_module(boundary)
    try:
        command,network=boundary.verify_and_wrap([sys.executable],python_executable=sys.executable)
    except boundary.NetworkBoundaryError:
        raise Blocked("NETWORK_DENIAL_NOT_DEMONSTRATED") from None
    node=shutil.which("node")
    require(node is not None,"NODE_MISSING")
    with tempfile.TemporaryDirectory(prefix="og-joined-readiness-") as temp:
        env={"HOME":temp,"TMPDIR":temp,"PATH":os.defpath,"NO_COLOR":"1","OG_LLM":"replay",
             "ORDERGUARD_DISABLE_LOCAL_ENV":"1","ORDERGUARD_HOME":temp,
             "ORDERGUARD_MEMORY_EVIDENCE_WRITER_DB":str(Path(temp)/"absent-writer"),
             "ORDERGUARD_MEMORY_EVIDENCE_WRITER_STREAM":"preflight","ORDERGUARD_MEMORY_EVIDENCE_SCOPE":"fixture",
             "ORDERGUARD_MEMORY_EVIDENCE_PUBLICATION":str(Path(temp)/"absent-publication")}
        n=dependency_run(command[:-1],[node,"--input-type=module","-e",NODE],ROOT,env,"NODE_DEPENDENCIES_UNAVAILABLE")
        p=dependency_run(command[:-1],[sys.executable,"-I","-B","-c",PY,str(ROOT)],temp,env,"PYTHON_MCP_UNAVAILABLE")
    return {"schema":"orderguard.joined-host-preflight.v1","status":"HOST_PREREQUISITES_OBSERVED",
            "sources":src,"network_control":network,"node_stack":n,"python_stack":p,
            "paper_workflow_run":False,"approval_granted":False}


if __name__=="__main__":
    try:
        print(json.dumps(main(),sort_keys=True))
    except (Blocked,OSError,subprocess.SubprocessError) as e:
        print(json.dumps({"schema":"orderguard.joined-host-preflight.v1","status":"BLOCKED",
                          "reason":str(e) if isinstance(e,Blocked) else "PREFLIGHT_IO_UNAVAILABLE",
                          "paper_workflow_run":False,"approval_granted":False},sort_keys=True))
        sys.exit(2)
