"""One new dense-history tier using pinned selection, exact oracle and real local MCP."""

import argparse
import asyncio
from collections import Counter
from contextlib import closing
import ctypes
import errno
import hashlib
import importlib.metadata
import importlib.util
import json
import os
from pathlib import Path
import platform
import socket
import sqlite3
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
BASE = "b3c94bb763fbfa0b712cacf4e85b20b69730131f"
PREVIOUS = "research/memory_architecture/w1_longer_history_selection"
TIER, DAYS = 48, 181
PREVIOUS_PINS = {
    f"{PREVIOUS}/runner.py": "b1ae9037b3e0b9e5d8afa1d8ad021ce866f9e53b021c7536444d6d1d7a838580",
    f"{PREVIOUS}/fixture/make_fixture.py": "1ae7e3c55a5bb8a5d70e0298f2b80deaa91b137cc510fe4ba3cc72c3e213baab",
    f"{PREVIOUS}/fixture/oracle_plan.json": "21de8babbafde232f8304db621d5c2ef9f8ac73a0e866ac41e0a80b62259b93e",
    f"{PREVIOUS}/observed.json": "7215c2b1bd2aae776dc1b0f04a52e506c41008a845da7d69829390ab02774330",
}
FIXTURE_PINS = {
    "occurrences": "aed7422ba7fe759724b5a61e43a62eed3e8f49a5978cbd650c609a5baa166c70",
    "catalogs": "035d1296c355b8b932d3ab79163ffdc75ec73b23890f86e426f08cea2ff39731",
    "expected": "ad46897ac46605302d58c046fd5a39acd3574a122b6843b8323c7df971324ad5",
}
PRODUCT_PATHS = ("python/orderguard_mcp", "python/orderguard_memory")


def require(ok, message):
    if not ok:
        raise ValueError(message)


def sha(value):
    return hashlib.sha256(value).hexdigest()


def wire(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")


def git(*args):
    return subprocess.check_output(["git",*args],cwd=ROOT).decode("utf-8").strip()


def inspect_files():
    for name, digest in PREVIOUS_PINS.items():
        require(sha((ROOT/name).read_bytes()) == digest, f"changed pinned fixture/runner: {name}")
    require(subprocess.run(["git","diff","--quiet",BASE,"--",*PRODUCT_PATHS],cwd=ROOT).returncode == 0,
            "working product trees differ from the nominated published base")
    require(not git("ls-files","--others","--exclude-standard","--",*PRODUCT_PATHS),
            "untracked code in a tested product tree")
    return {path:git("rev-parse",f"{BASE}:{path}") for path in PRODUCT_PATHS}


def load(relative, name):
    spec = importlib.util.spec_from_file_location(name, ROOT/relative)
    require(spec is not None and spec.loader is not None, "pinned module unavailable")
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


def seccomp_count():
    line = next((line for line in Path("/proc/self/status").read_text().splitlines()
                 if line.startswith("Seccomp_filters:")), None)
    require(line is not None,"cannot verify installed kernel filter")
    return int(line.split()[1])


def socket_policy_witness():
    # No connected socket may enter this bounded runner through inherited descriptors.
    for fd in os.listdir("/proc/self/fd"):
        try:
            link = os.readlink(f"/proc/self/fd/{fd}")
        except FileNotFoundError:
            continue  # the descriptor used to list this directory is already closed
        require(not link.startswith("socket:["), "unexpected inherited socket descriptor")
    blocked = {}
    for domain in (socket.AF_INET,socket.AF_INET6,socket.AF_NETLINK):
        for api in ("socket","socketpair"):
            try:
                result = getattr(socket,api)(domain,socket.SOCK_STREAM)
            except OSError as exc:
                require(exc.errno == errno.EPERM, "socket did not encounter the enrolled EPERM policy")
                blocked[f"{api}:{domain.name}"] = True
            else:
                if isinstance(result,tuple):
                    for fd in result:
                        fd.close()
                else:
                    result.close()
                raise ValueError("non-Unix socket policy did not hold")
    a,b = socket.socketpair(socket.AF_UNIX,socket.SOCK_STREAM)
    try:
        a.sendall(b"x")
        require(b.recv(1) == b"x", "local Unix IPC did not round-trip")
    finally:
        a.close()
        b.close()
    return {"blocked":blocked,"unix_ipc":True,"starts_without_inherited_socket_descriptors":True}


def offline():
    """Install an inherited Linux kernel socket filter before starting the fixture or MCP."""
    require(sys.platform.startswith("linux") and platform.machine()=="x86_64", "offline filter needs Linux x86_64")
    prior = seccomp_count()
    sec = ctypes.CDLL("libseccomp.so.2")

    class Comparison(ctypes.Structure):
        _fields_ = [("arg",ctypes.c_uint),("op",ctypes.c_uint),
                    ("datum_a",ctypes.c_uint64),("datum_b",ctypes.c_uint64)]

    sec.seccomp_init.argtypes = [ctypes.c_uint32]
    sec.seccomp_init.restype = ctypes.c_void_p
    sec.seccomp_release.argtypes = [ctypes.c_void_p]
    sec.seccomp_syscall_resolve_name.argtypes = [ctypes.c_char_p]
    sec.seccomp_syscall_resolve_name.restype = ctypes.c_int
    sec.seccomp_rule_add_array.argtypes = [ctypes.c_void_p,ctypes.c_uint32,ctypes.c_int,
                                           ctypes.c_uint,ctypes.POINTER(Comparison)]
    sec.seccomp_rule_add_array.restype = ctypes.c_int
    sec.seccomp_load.argtypes = [ctypes.c_void_p]
    sec.seccomp_load.restype = ctypes.c_int
    allow, deny = 0x7FFF0000, 0x00050000 | errno.EPERM
    filter_context = sec.seccomp_init(allow)
    require(filter_context, "cannot initialize offline seccomp filter")
    try:
        af_unix_only = Comparison(0,1,socket.AF_UNIX,0)  # SCMP_CMP_NE
        for name in (b"socket",b"socketpair",b"io_uring_setup"):
            sysno = sec.seccomp_syscall_resolve_name(name)
            require(sysno >= 0, f"cannot resolve kernel call {name!r}")
            rule = sec.seccomp_rule_add_array(filter_context,deny,sysno,int(name != b"io_uring_setup"),
                                              None if name == b"io_uring_setup" else ctypes.byref(af_unix_only))
            require(rule == 0, f"cannot add offline seccomp filter for {name!r}")
        require(sec.seccomp_load(filter_context) == 0, "cannot load offline seccomp filter")
    finally:
        sec.seccomp_release(filter_context)
    require(seccomp_count() == prior+1, "kernel did not record the extra offline filter")
    # Execute the same system-call checks in this process and a clean child. The actual
    # MCP server descendants inherit this filter across exec, with only local stdio.
    local = socket_policy_witness()
    child_check = ('import json,runpy,sys; probe=runpy.run_path(sys.argv[1]); '
                   'print(json.dumps(probe["socket_policy_witness"](),sort_keys=True))')
    child = json.loads(subprocess.check_output([sys.executable,"-B","-c",child_check,str(Path(__file__).resolve())],
                                               cwd=ROOT,timeout=4))
    require(local == child, "offline isolation differs after exec")
    return {"backend":"inherited_linux_seccomp", "extra_filters_installed":1,
            "checked_in_parent_and_fresh_exec":child,"io_uring_setup_filtered":True,
            "provider_environment":"allowlisted_process_environment_no_receiver"}


def restrict_env(home):
    # Local-only harness, no inherited provider or receiver configuration.
    allow = {"PATH","LANG","LC_ALL","LC_CTYPE","TZ","PYTHONPATH"}
    for key in tuple(os.environ):
        if key not in allow:
            os.environ.pop(key,None)
    os.environ.update(HOME=str(home),OG_LLM="replay",ORDERGUARD_OFFLINE="1",ORDERGUARD_RECEIVER_URL="")


def dense_fixture(gen):
    require(gen.DAYS == DAYS and gen.BOOKS == ("north","south"),"frozen fixture scope changed")
    catalogs, anchors = gen.make_anchors()
    events = list(gen.tier_rows(TIER,anchors))
    require(len(events)==len({event["id"] for event in events})==8688 and
            Counter(event["day"] for event in events)=={day:TIER for day in range(1,DAYS+1)},
            "dense tier count/day shape changed")
    require(dict(Counter(event["scope"].rsplit("/",1)[-1] for event in events)) ==
            {"north":4362,"south":4326}, "dense scope counts changed")
    queries = gen.oracle(catalogs,events)
    pins = {
        "occurrences":sha(b"".join(gen.wire(event)+b"\n" for event in events)),
        "catalogs":sha(gen.wire(catalogs)+b"\n"),"expected":sha(gen.wire(queries)+b"\n"),
    }
    require(pins == FIXTURE_PINS and len(queries)==21,"dense corpus/frozen oracle pins differ")
    return events,catalogs,queries


def case_status(payload):
    return payload["later"]["status"] if "later" in payload else payload["status"]


async def calibrate(runner, root, events, catalogs, query_oracle):
    report, writers = {}, {}
    for book in runner.BOOKS:
        directory = root/book
        directory.mkdir()
        writer = writers[book] = directory/"writer.sqlite"
        catalog = catalogs[book]
        scope = catalog["scope"]
        queries = [q for q in query_oracle if q["scope"]==scope]
        start = runner.clock()
        counts = runner.seed_writer(writer,scope,events,catalog,DAYS)
        ingest_ms = runner.elapsed(start)
        with closing(runner.Memory(writer).db) as conn:
            conn.execute("PRAGMA query_only=ON")
            conn.execute("BEGIN")
            mem = runner.Memory(db=conn)
            _,head,setup_verify = runner.verified(mem,scope,DAYS)
            side,setup_ms,setup_bytes = runner.make_index(mem,head)
        phase = {}
        with closing(side):
            for stage, order in (("warmup",runner.ARMS),("measured",tuple(reversed(runner.ARMS)))):
                pair = {}
                for arm in order:
                    pair[arm] = await runner.trial(ROOT,directory/f"{stage}-{arm}",writer,scope,queries,DAYS,arm,
                                                   (side,head) if arm=="indexed" else None)
                require(pair["scan"][:2] == pair["indexed"][:2],"arm output/status/pin parity failed")
                phase[stage] = pair
        require(phase["warmup"]["scan"][:2] == phase["measured"]["scan"][:2],
                "full correctness/pins changed between checked warmup and measured run")
        payloads,pub,_ = phase["measured"]["scan"]
        require(len(payloads)==len(queries),"some frozen oracle cases were not sent through MCP")
        actual_status = {case:case_status(payload) for case,payload in payloads.items()}
        require(actual_status == {q["case"]:q["expected_status"] for q in queries},"frozen status matrix changed")
        report[book] = {
            "raw_occurrences":counts.get(runner.SOURCE,0)+counts.get("memory-background-v1",0),
            "committed_writer_rows":sum(counts.values()),"row_kind_counts":counts,"writer_file_bytes":writer.stat().st_size,
            "scope":scope,"verified_frontier":pub["through"],"verified_source_head":pub["source_head"],
            "catalog_revisions_available":len(catalog["revisions"]),
            "setup":{"ingest_ms":ingest_ms,"index_build_ms":setup_ms,"setup_verify_ms":setup_verify,
                     "index_allocated_bytes":setup_bytes},
            "during_trial":{"scan":phase["measured"]["scan"][2],"indexed":phase["measured"]["indexed"][2]},
            "outputs":{"snapshot_sha256":pub["export_sha256"],"catalog_sha256":pub["catalog_sha256"],
                       "full_mcp_payload_sha256":sha(wire(payloads)),"status_by_case":actual_status,
                       "payload_sha256_by_case":{case:sha(wire(payload)) for case,payload in payloads.items()}},
        }
    neg = next(q for q in query_oracle if q["case"]=="old_unrelated_scope")
    falsifier = await runner.missing_index_witness(ROOT,root/"negative-control",writers["south"],
                                                  catalogs["south"]["scope"],neg,DAYS)
    require(falsifier["status"]=="ORACLE_REJECTED_MISSING_INDEX_DECLARATION",
            "missing index falsifier did not reach actual MCP")
    return report,falsifier


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--report",type=Path,required=True)
    args=p.parse_args()
    with tempfile.TemporaryDirectory(prefix="og-path1-dense-mcp-") as tmp:
        root=Path(tmp)
        restrict_env(root)
        isolation=offline()
        product=inspect_files()
        gen=load(f"{PREVIOUS}/fixture/make_fixture.py","dense_pinned_fixture")
        runner=load(f"{PREVIOUS}/runner.py","dense_pinned_runner")
        events,catalogs,queries=dense_fixture(gen)
        scopes,control=asyncio.run(asyncio.wait_for(calibrate(runner,root,events,catalogs,queries),timeout=90))
        require({b:scopes[b]["raw_occurrences"] for b in scopes}=={"north":4362,"south":4326},
                "raw scoped counts do not match source")
        from orderguard_memory import evidence_bundle as bounds
        primary=sum(len(calls) for scope in scopes.values() for arm in scope["during_trial"].values()
                    for calls in arm["primary_mcp_calls_ms"].values())
        require(primary==42,"wrong measured primary query count")
        current_gaps=sum(q["known_cut"]==DAYS and q["expected_status"]!="EVIDENCE_RESOLVED" for q in queries)
        result = {
            "schema":"og.path1.dense-history-mcp-calibration/v1","status":"PASS","published_base":BASE,
            "checked_out_head":git("rev-parse","HEAD"),"product_trees":product,"reviewed_logic_sha256":PREVIOUS_PINS,
            "fixture_sha256":FIXTURE_PINS,"raw_occurrences":len(events),"days":DAYS,"occurrences_per_day":TIER,
            "committed_writer_rows":sum(scope["committed_writer_rows"] for scope in scopes.values()),
            "runtime":{"python":platform.python_version(),"sqlite":sqlite3.sqlite_version,"mcp":importlib.metadata.version("mcp"),
                       "pydantic":importlib.metadata.version("pydantic"),"platform":platform.system(),
                       "architecture":platform.machine(),"reported_cpu_count":os.cpu_count()},
            "offline_controls":isolation,"scopes":scopes,
            "product_bounds":{"export_max_bytes":bounds.MAX_SNAPSHOT,"catalog_revision_cap":bounds.MAX_VERSIONS,
                              "document_max_bytes":bounds.MAX_DOCUMENT,"span_max_bytes":bounds.MAX_SPAN,
                              "bundle_max_bytes":bounds.MAX_BUNDLE,"claim_cap":bounds.MAX_CLAIMS,
                              "direct_dependencies_cap":bounds.MAX_DEPS},
            "sample":{"measured_repeats_per_scope_arm":1,"warmups_per_scope_arm":1,
                      "order":{"warmup":list(runner.ARMS),"measured":list(reversed(runner.ARMS))},
                      "primary_queries_measured":primary,"primary_queries_warmup":42,
                      "auxiliary_archive_reason_checks_each_phase":2*current_gaps,"negative_control_separate":True},
            "negative_control":control,
            "limits":"Single-host, warm side index, one measured sample per arm/scope; no cold, burst, concurrent "
                     "or service-scale tests. Timing includes local stdio startup/teardown; scan materializes all rows. "
                     "MCP evidence only; no model, provider, economics or production throughput claim.",
        }
        args.report.write_bytes(wire(result)+b"\n")
    print("PASS: new 8,688-occurrence synthetic tier matched the frozen oracle over real offline MCP.")


if __name__ == "__main__":
    main()
