"""Exercise shared and independent evidence closure on one pinned Memory writer.

All bodies and source enrollments are synthetic. Read via fresh stock MCP
processes, then pass canonical bytes to a separate evidence-only Path 2
consumer. This is not a maintainer decision or source authentication.
"""

import argparse
from contextlib import closing
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

from memory_export import canonical_bytes, export_memory_spans

HERE = Path(__file__).resolve().parent
MEMORY_PIN = "4a12292014385e37aa3d8d4552a2d82685e38f8e"
HELPER = "research/memory_architecture/w1_native_held_review_acceptance"
SANDBOX = ("/usr/bin/sandbox-exec", "-p", "(version 1) (allow default) (deny network*)")
SCOPE = "fictional/joined-evidence/shared-dependency"
STREAM = "fixture/shared-dependency/main-writer"
TICK = 46
A, B, S, D = "claim/a", "claim/b", "claim/sibling", "claim/shared"


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def need(ok, reason):
    if not ok:
        raise RuntimeError(reason)


def entries():
    declarations = (
        (D, "d1", None, [], "Fictional shared policy: 25 cartons."),
        (A, "a1", None, [(D, "d1")], "Fictional A interpretation: 25 cartons."),
        (B, "b1", None, [(D, "d1")], "Fictional B interpretation: 25 cartons."),
        (S, "s1", None, [], "Fictional independent sibling: 91 envelopes."),
        (D, "d2", "d1", [], "Fictional shared policy: 15 cartons."),
        (A, "a2", "a1", [(D, "d2")], "Fictional A interpretation: 15 cartons."),
        (B, "b2", "b1", [(D, "d2")], "Fictional B interpretation: 15 cartons."),
    )
    out = {}
    for seq, (key, revision, previous, deps, quote) in enumerate(declarations, 2):
        prefix = f"校訂 — {quote}\nExact reviewed occurrence: "
        body = prefix + quote + "\n"
        start = len(prefix.encode())
        desc = {"revision": revision, "source_id": "fixture/shared/" + revision, "source_sha256": sha(body.encode()),
                "start": start, "end": start + len(quote.encode()), "span_sha256": sha(quote.encode()),
                "known_from": seq, "valid_from": 40, "valid_until": 60,
                "dependencies": [{"key": k, "revision": r} for k, r in deps]}
        out[revision] = {"key": key, "previous": previous, "desc": desc, "body": body, "quote": quote}
    return out


def check_repo(repo):
    for args, expected in (
        (["rev-parse", "HEAD"], MEMORY_PIN + "\n"),
        (["status", "--porcelain", "--untracked-files=all", "--", "python", HELPER], ""),
    ):
        done = subprocess.run(["/usr/bin/git", "-C", str(repo), *args], capture_output=True, check=False,
                              encoding="utf-8", timeout=10)
        need(done.returncode == 0 and done.stdout == expected, "MEMORY_CHECKOUT_NOT_AT_PIN")


def _phase_data(directory, repo):
    sys.path[:0] = [str(repo / HELPER), str(repo / "python")]
    import accept
    from orderguard_memory.evidence_bundle import CATALOG
    from orderguard_memory.store import Memory
    from synthetic_fixture import CAT, STAMP, ref, writer

    records = entries()
    versions = list(records)
    events = [{"id": r["desc"]["source_id"], "key": r["key"], "text": r["body"]} for r in records.values()]
    w1, f1 = writer(directory / "writer-original.sqlite", SCOPE, STREAM, events[:4])
    w2, f2 = writer(directory / "writer-a-corrected.sqlite", SCOPE, STREAM, events[4:6], base=w1)
    w3, f3 = writer(directory / "writer-b-corrected.sqlite", SCOPE, STREAM, events[6:], base=w2)
    need([f["sequence"] for f in (f1, f2, f3)] == [5, 7, 8], "UNEXPECTED_SYNTHETIC_COMMITTED_FRONTIER")

    def publish(name, count, frontier, *, omit=None):
        output = directory / (name + ".sqlite")
        revisions = []
        with closing(Memory(output).db) as conn:
            mem = Memory(db=conn)
            for revision in versions[:count]:
                row = records[revision]
                p = row["desc"]
                if revision != omit:
                    mem.add(p["source_id"], STAMP, "memory-evidence-source-v1", SCOPE, row["key"], row["body"])
                revisions.append({"key": row["key"], "revision": revision, "previous": row["previous"],
                                  "known_from": p["known_from"], "valid_from": p["valid_from"],
                                  "valid_until": p["valid_until"], "deps": p["dependencies"],
                                  "pointer": {k: p[k] for k in ("source_id", "source_sha256", "start", "end", "span_sha256")}})
            catalog = canonical_bytes({"schema": CATALOG, "scope": SCOPE, "through_cut": frontier["sequence"],
                                       "revisions": revisions})
            mem.add(CAT, STAMP, "memory-evidence-catalog-v1", SCOPE, "catalog", catalog.decode())
            need(mem.verify(), "FIXTURE_SOURCE_LOG_NOT_SELF_CONSISTENT")
            # The missing-source negative intentionally leaves the fully reviewed
            # catalog declaration and committed writer unchanged.
            if omit is not None:
                need(mem.get(records[omit]["desc"]["source_id"]) is None, "MISSING_SOURCE_CONTROL_NOT_BUILT")
        image = ref(directory, output)
        body = {"schema": "orderguard.memory.publication/v1", "scope": SCOPE, "stream": STREAM,
                "through": frontier["sequence"], "source_head": frontier["head_sha256"], "export": output.name,
                "export_sha256": image["sha256"], "catalog_id": CAT, "catalog_sha256": sha(catalog)}
        manifest = directory / (name + ".json")
        manifest.write_bytes(canonical_bytes(body) + b"\n")
        return ref(directory, manifest), image, body

    old = publish("at-original", 4, f1)
    a_new = publish("after-a", 6, f2)
    both = publish("after-b", 7, f3)
    missing = publish("required-source-absent", 7, f3, omit="d2")
    need(missing[2]["catalog_sha256"] == both[2]["catalog_sha256"]
         and missing[2]["export_sha256"] != both[2]["export_sha256"], "COVERAGE_GAP_NOT_ISOLATED")
    stages = (
        ("original", w1, f1, old, old, ("a1", "b1", "s1"), ("RESOLVED", "RESOLVED", "RESOLVED")),
        ("lag", w2, f2, old, a_new, ("a2", "b1", "s1"), ("UNAVAILABLE", "UNAVAILABLE", "UNAVAILABLE")),
        ("a_corrected", w2, f2, a_new, a_new, ("a2", "b1", "s1"), ("RESOLVED", "CONTRADICTED", "RESOLVED")),
        ("both_corrected", w3, f3, both, both, ("a2", "b2", "s1"), ("RESOLVED", "RESOLVED", "RESOLVED")),
        ("missing_dependency", w3, f3, missing, missing, ("a2", "b2", "s1"), ("UNAVAILABLE", "UNAVAILABLE", "RESOLVED")),
    )
    for name, log, cut, observed, expected, roots, statuses in stages:
        publication, export, _ = observed
        for root_revision, status in zip(roots, statuses):
            root = records[root_revision]
            claim = root["key"]
            closure = [root_revision, *(dep["revision"] for dep in root["desc"]["dependencies"])]
            config = {"scope": SCOPE, "stream": STREAM, "valid_at": TICK, "frontier": cut,
                      "snapshot_sha256": expected[2]["export_sha256"], "catalog_sha256": expected[2]["catalog_sha256"],
                      "root": {"key": claim, "revision": root_revision},
                      "claims": {records[r]["key"]: records[r]["desc"] for r in closure}}
            source_by_id = {records[r]["desc"]["source_id"]: records[r]["body"] for r in closure}
            phase = {"scope": SCOPE, "stream": STREAM, "writer": ref(directory, log), "publication": publication,
                     "export": export, "query": {"claim_key": claim, "valid_at": TICK}}
            home = directory / f"mcp-home-{name}-{root_revision}"
            home.mkdir()
            tool_result, receipt = accept.mcp(repo, home, directory, phase)
            envelope = export_memory_spans(tool_result, pin=config,
                                           source_bytes={k: v.encode() for k, v in source_by_id.items()})
            # Independently declared expected request, never adopted from stdout.
            request = {"scope": SCOPE, "claim_key": claim, "valid_at": TICK, "known_cut": cut["sequence"],
                       "required_keys": sorted(records[r]["key"] for r in closure)}
            need(envelope["status"] == status and envelope["request"] == request, "SOURCE_CLOSURE_STATUS_DISAGREES")
            wanted = [records[r]["quote"] for r in sorted(closure, key=lambda r: records[r]["key"])]
            need([p["quote"] for p in envelope["spans"]] == (wanted if status == "RESOLVED" else []),
                 "WRONG_OR_PARTIAL_SYNTHETIC_SOURCE")
            if status != "RESOLVED":
                need(tool_result["evidence"] is None, "RAW_MCP_GAP_EXPOSED_EVIDENCE")
            yield name, claim, envelope, request, source_by_id, tool_result["status"], receipt


def run(repo):
    check_repo(repo)
    with tempfile.TemporaryDirectory(prefix="og-multi-root-memory-") as work:
        directory = Path(work).resolve()
        enrollment = directory / "consumer-enrollment.json"
        seen, pids = {}, set()

        def consume(envelope, request, sources, expected_code=0):
            raw = canonical_bytes(envelope)
            enrollment.write_bytes(canonical_bytes({"request": request, "packet_sha256": sha(raw),
                                                    "source_text": sources}))
            done = subprocess.run([sys.executable, "-B", str(HERE / "system_one_read.py"),
                                   "--enrollment", str(enrollment)], input=raw, cwd=directory,
                                  env={"PATH": os.defpath, "HOME": str(directory), "PYTHONDONTWRITEBYTECODE": "1"},
                                  capture_output=True, check=False, timeout=10)
            need(done.returncode == expected_code, "CONSUMER_STATUS_DISAGREES")
            if expected_code:
                need(done.stdout == b"", "MISROUTED_ROOT_EXPOSED_OUTPUT")
                return
            decoded = json.loads(done.stdout)
            need(decoded["status"] == envelope["status"] and decoded["evidence_only"] is True
                 and decoded["authorizes_action"] is False
                 and decoded.get("spans", []) == envelope["spans"], "CONSUMER_CHANGED_EVIDENCE")
            if envelope["spans"]:
                need(decoded["source_byte_ranges_independently_checked"] is True, "FULL_SOURCE_CHECK_MISSING")

        for stage, claim, envelope, request, sources, reader_status, receipt in _phase_data(directory, repo):
            pid = receipt["child_pid"]
            need(pid not in pids, "FRESH_MCP_CHILD_NOT_WITNESSED")
            pids.add(pid)
            consume(envelope, request, sources)
            seen[(stage, claim)] = (envelope, request, sources, reader_status)

        original_shared = [next(p for p in seen[("original", k)][0]["spans"] if p["key"] == D) for k in (A, B)]
        corrected_shared = [next(p for p in seen[("both_corrected", k)][0]["spans"] if p["key"] == D) for k in (A, B)]
        need(original_shared[0] == original_shared[1] and corrected_shared[0] == corrected_shared[1]
             and original_shared[0] != corrected_shared[0], "SHARED_DEPENDENCY_NOT_DISCRIMINATED")
        need(seen[("a_corrected", B)][3] == "SUPERSEDED"
             and all(seen[("missing_dependency", k)][3] == "MISSING_EVIDENCE" for k in (A, B)),
             "SUPERSESSION_AND_ABSENCE_NOT_DISTINGUISHED")
        s = [v[0]["spans"] for (stage, claim), v in seen.items() if claim == S and stage != "lag"]
        need(len(s) == 4 and all(v == s[0] and len(v) == 1 for v in s), "SAME_WRITER_SIBLING_CHANGED")
        target_a, _, _, _ = seen[("both_corrected", A)]
        _, expected_b, sources_b, _ = seen[("both_corrected", B)]
        consume(target_a, expected_b, sources_b, expected_code=2)

        return {"schema": "orderguard.joined-evidence-multi-root-fixture/v1", "memory_pin": MEMORY_PIN,
                "mcp_processes": len(pids), "separate_consumer_processes": len(seen) + 1,
                "same_scope_same_writer_independent_sibling_exact_where_published": True,
                "same_cut_other_root_with_shared_dependency_emitted_nothing": True,
                "shared_occurrences": {
                    "original": original_shared[0]["span_sha256"], "corrected": corrected_shared[0]["span_sha256"]},
                "cases": [{"phase": stage, "claim": claim, "known_cut": packet["request"]["known_cut"],
                           "mcp_status": reader_status, "handoff_status": packet["status"],
                           "span_keys": [p["key"] for p in packet["spans"]]}
                          for (stage, claim), (packet, _, _, reader_status) in seen.items()],
                "authenticated_real_source": False, "authorizes_action": False,
                "proves_native_history_or_model_receipt": False, "product_default_changed": False}


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--memory-repo", required=True, type=Path)
    args = parser.parse_args()
    # There is only one fixed subprocess entry point; it accepts the pinned source
    # checkout but no runtime command, fixture data, reports, or consumer inputs.
    if sys.platform != "darwin" or not Path(SANDBOX[0]).is_file():
        raise SystemExit("Required macOS network denial is unavailable.")
    with tempfile.TemporaryDirectory(prefix="og-multi-root-host-") as work:
        clean = Path(work).resolve()
        env = {"PATH": os.defpath, "HOME": str(clean), "TMPDIR": str(clean),
               "PYTHONDONTWRITEBYTECODE": "1"}
        code = "import json,sys; from multi_root_fixture import run; from pathlib import Path; print(json.dumps(run(Path(sys.argv[1])),sort_keys=True))"
        # -I is not used because this controlled import needs its reviewed module
        # directory. No host PYTHONPATH or provider environment is inherited.
        env["PYTHONPATH"] = str(HERE)
        done = subprocess.run([*SANDBOX, sys.executable, "-B", "-c", code, str(args.memory_repo.resolve())],
                              cwd=clean, env=env, capture_output=True, check=False, timeout=100)
        if done.returncode != 0:
            # Don't echo external paths or untrusted raw process output.
            raise SystemExit("Fixed isolated multi-root fixture did not complete.")
        sys.stdout.buffer.write(done.stdout)


if __name__ == "__main__":
    main()
