"""Regression and canonical fixture emitter using the actual pinned Memory MCP server.

Examples (existing pinned repo and MCP Python environment required):
    python -B test_memory_export.py --repo /local/pinned-path1 --emit-fixture --phase corrected
    python -B test_memory_export.py --repo /local/pinned-path1 --emit-request --phase corrected
    python -B test_memory_export.py --repo /local/pinned-path1 --emit-sources --phase corrected

Request/sources come independently from the fixture declarations; neither calls
MCP. Fixture stdout is exactly canonical UTF-8 JSON, without a trailing LF.
"""

import argparse
from contextlib import closing
from copy import deepcopy
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from memory_export import InvalidPin, canonical_bytes, export_memory_spans, request_for_pin

HANDOFF = Path(__file__).resolve().parent
DEFAULT_REPO = HANDOFF.parents[1]
PIN = "80679d7093396f7fce59cd3620a67a65b6cbbb63"
HELPER = "research/memory_architecture/w1_native_held_review_acceptance"
SCOPE, STREAM, TICK = "fictional/joined-evidence/paper-work", "fixture/joined-evidence/writer", 46
ROOT, DEP = "purpose/root", "purpose/appendix"
PHASES = ("prior", "lag", "corrected")


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def declarations():
    entries = []
    specs = (
        (DEP, "appendix-r1", None, [], "Fictional appendix: limit 25 widgets."),
        (ROOT, "root-r1", None, [{"key": DEP, "revision": "appendix-r1"}], "Fictional root: scope 25 widgets."),
        (DEP, "appendix-r2", "appendix-r1", [], "Fictional appendix: limit 15 widgets."),
        (ROOT, "root-r2", "root-r1", [{"key": DEP, "revision": "appendix-r2"}], "Fictional root: scope 15 widgets."),
    )
    for known, (key, revision, previous, deps, quote) in enumerate(specs, 2):
        prefix = "資料 — decoy occurrence: " + quote + "\nDeclared span: "
        body = prefix + quote + "\n"
        start = len(prefix.encode("utf-8"))
        desc = {
            "revision": revision, "source_id": "synthetic-source/" + revision,
            "source_sha256": sha(body.encode("utf-8")), "start": start, "end": start + len(quote.encode("utf-8")),
            "span_sha256": sha(quote.encode("utf-8")), "known_from": known,
            "valid_from": 40, "valid_until": 60, "dependencies": deps,
        }
        entries.append((key, previous, desc, body))
    return entries


def enrolled(phase):
    rows = declarations()
    active = rows[:2] if phase == "prior" else rows[2:]
    request = {"scope": SCOPE, "claim_key": ROOT, "valid_at": TICK, "known_cut": 3 if phase == "prior" else 5,
               "required_keys": [DEP, ROOT]}
    return request, {desc["source_id"]: body for _, _, desc, body in active}


def pinned_repo(repo):
    repo = repo.resolve()
    result = subprocess.run(["git", "-C", str(repo), "rev-parse", "--show-toplevel"],
                            capture_output=True, check=True, timeout=10, text=True)
    if Path(result.stdout.strip()).resolve() != repo:
        raise ValueError("Choose the pinned Path 1 repository root.")
    paths = ["python", f"{HELPER}/accept.py", f"{HELPER}/synthetic_fixture.py"]
    # Candidate repo may contain the new handoff files; the Memory implementation
    # and the two imported research helpers must match the reviewed base exactly.
    subprocess.run(["git", "-C", str(repo), "diff", "--quiet", PIN, "--", *paths],
                   check=True, timeout=10, capture_output=True)
    result = subprocess.run(["git", "-C", str(repo), "ls-files", "--others", "--exclude-standard", "--", *paths],
                            capture_output=True, check=True, timeout=10)
    if result.stdout:
        raise ValueError("Pinned Memory source area contains untracked inputs.")
    return repo


def build_mcp(repo, directory, phase):
    sys.path[:0] = [str(repo / HELPER), str(repo / "python")]
    import accept
    from orderguard_memory.evidence_bundle import CATALOG
    from orderguard_memory.store import Memory
    from synthetic_fixture import CAT, STAMP, ref, writer

    declared = declarations()
    events = [{"id": d["source_id"], "key": key, "text": body} for key, _, d, body in declared]
    old_writer, old_frontier = writer(directory / "old-writer.sqlite", SCOPE, STREAM, events[:2])
    current_writer, frontier = writer(directory / "new-writer.sqlite", SCOPE, STREAM, events[2:], base=old_writer)

    def publish(name, upto, cut):
        export = directory / (name + ".sqlite")
        revisions = []
        with closing(Memory(export).db) as conn:
            mem = Memory(db=conn)
            for key, previous, d, body in declared[:upto]:
                mem.add(d["source_id"], STAMP, "memory-evidence-source-v1", SCOPE, key, body)
                revisions.append({
                    "key": key, "revision": d["revision"], "previous": previous, "known_from": d["known_from"],
                    "valid_from": d["valid_from"], "valid_until": d["valid_until"], "deps": d["dependencies"],
                    "pointer": {k: d[k] for k in ("source_id", "source_sha256", "start", "end", "span_sha256")},
                })
            catalog = canonical_bytes({"schema": CATALOG, "scope": SCOPE, "through_cut": cut["sequence"],
                                       "revisions": revisions})
            mem.add(CAT, STAMP, "memory-evidence-catalog-v1", SCOPE, "catalog", catalog.decode("utf-8"))
            if not mem.verify():
                raise AssertionError("Fixture Memory chain did not verify.")
        export_ref = ref(directory, export)
        pin = {"schema": "orderguard.memory.publication/v1", "scope": SCOPE, "stream": STREAM,
               "through": cut["sequence"], "source_head": cut["head_sha256"], "export": export.name,
               "export_sha256": export_ref["sha256"], "catalog_id": CAT, "catalog_sha256": sha(catalog)}
        pointer = directory / (name + ".json")
        pointer.write_bytes(canonical_bytes(pin) + b"\n")
        return ref(directory, pointer), export_ref, pin

    old, new = publish("old", 2, old_frontier), publish("new", 4, frontier)
    is_old = phase == "prior"
    cursor = old_frontier if is_old else frontier
    pub, export, _ = old if phase in ("prior", "lag") else new
    _, _, expected_pub = old if is_old else new
    active = declared[:2] if is_old else declared[2:]
    pin = {
        "scope": SCOPE, "stream": STREAM, "valid_at": TICK, "frontier": cursor,
        "snapshot_sha256": expected_pub["export_sha256"], "catalog_sha256": expected_pub["catalog_sha256"],
        "root": {"key": ROOT, "revision": active[1][2]["revision"]},
        "claims": {key: desc for key, _, desc, _ in active},
    }
    request, texts = enrolled(phase)
    if request_for_pin(pin) != request:
        raise AssertionError("Fixture expectation and actual writer cut disagree.")
    current = {
        "scope": SCOPE, "stream": STREAM, "writer": ref(directory, old_writer if is_old else current_writer),
        "publication": pub, "export": export, "query": {"claim_key": ROOT, "valid_at": TICK},
    }
    home = directory / "fresh-home"
    home.mkdir()
    observed, receipt = accept.mcp(repo, home, directory, current)
    return observed, pin, {k: v.encode("utf-8") for k, v in texts.items()}, receipt


def observation(repo, phase):
    with tempfile.TemporaryDirectory(prefix="og-joined-evidence-") as work:
        return build_mcp(repo, Path(work).resolve(), phase)


class MemoryExport(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        repo = pinned_repo(Path(os.environ.get("OG_PINNED_MEMORY_REPO", str(DEFAULT_REPO))))
        cls.prior, cls.lag, cls.corrected = (observation(repo, phase) for phase in PHASES)

    def validate(self, data):
        o, p, s, _ = data
        return export_memory_spans(o, pin=p, source_bytes=s)

    def test_actual_mcp_two_complete_closures_and_no_leak_at_lag(self):
        prior, lag, corrected = (self.validate(data) for data in (self.prior, self.lag, self.corrected))
        self.assertEqual([x["status"] for x in (prior, lag, corrected)], ["RESOLVED", "UNAVAILABLE", "RESOLVED"])
        self.assertEqual([x["request"]["known_cut"] for x in (prior, lag, corrected)], [3, 5, 5])
        self.assertEqual([p["key"] for p in prior["spans"]], [DEP, ROOT])
        self.assertEqual([p["revision"] for p in prior["spans"]], ["appendix-r1", "root-r1"])
        self.assertEqual([p["revision"] for p in corrected["spans"]], ["appendix-r2", "root-r2"])
        self.assertTrue(all("25" in p["quote"] for p in prior["spans"]))
        self.assertTrue(all("15" in p["quote"] for p in corrected["spans"]))
        self.assertEqual(len({data[3]["child_pid"] for data in (self.prior, self.lag, self.corrected)}), 3)
        self.assertEqual(set(corrected), {"schema", "status", "request", "spans", "authorizes_action"})
        self.assertTrue(all(x["authorizes_action"] is False for x in (prior, lag, corrected)))
        self.assertFalse(lag["spans"])
        self.assertNotIn(b"widgets", canonical_bytes(lag))
        self.assertFalse(canonical_bytes(corrected).endswith(b"\n"))

    def test_exact_scope_effective_cut_and_digests_are_independent(self):
        for mutate in (
            lambda o: o.update(scope="fictional/other-book"),
            lambda o: o["evidence"].update(valid_at=47),
            lambda o: o["sampled_writer_frontier"].update(head_sha256="0" * 64),
            lambda o: o["evidence"].update(known_cut=3),
            lambda o: o["evidence"].update(catalog_sha256="0" * 64),
            lambda o: o["evidence"].update(snapshot_sha256="0" * 64),
        ):
            with self.subTest(mutate=mutate):
                o, p, s, r = deepcopy(self.corrected)
                mutate(o)
                result = self.validate((o, p, s, r))
                self.assertEqual((result["status"], result["spans"]), ("CONTRADICTED", []))

    def test_omission_cycle_and_false_pass_do_not_mint_spans(self):
        o, p, s, r = deepcopy(self.corrected)
        o["evidence"]["proofs"] = o["evidence"]["proofs"][1:]
        self.assertEqual(self.validate((o, p, s, r))["status"], "CONTRADICTED")
        o, p, s, r = deepcopy(self.corrected)
        p["claims"][DEP]["dependencies"] = [p["root"]]
        with self.assertRaises(InvalidPin):
            self.validate((o, p, s, r))
        o, p, s, r = deepcopy(self.corrected)
        self.assertEqual(self.validate(({"status": "EVIDENCE_RESOLVED"}, p, s, r))["status"], "CONTRADICTED")

    def test_repeated_equal_literal_does_not_replace_reviewed_occurrence(self):
        o, p, s, r = deepcopy(self.prior)
        proof = o["evidence"]["proofs"][0]
        literal = proof["quote"].encode("utf-8")
        offset = s[proof["source_id"]].index(literal)
        self.assertLess(offset, proof["start"])
        proof.update(start=offset, end=offset + len(literal))
        self.assertEqual(self.validate((o, p, s, r))["status"], "CONTRADICTED")

    def test_missing_source_is_incomplete_and_modified_source_is_contradiction(self):
        o, p, s, r = deepcopy(self.corrected)
        source_id = p["claims"][DEP]["source_id"]
        original = s.pop(source_id)
        result = self.validate((o, p, s, r))
        self.assertEqual((result["status"], result["spans"]), ("UNAVAILABLE", []))
        s[source_id] = original + b"new byte"
        result = self.validate((o, p, s, r))
        self.assertEqual((result["status"], result["spans"]), ("CONTRADICTED", []))

    def test_nonresolved_cannot_attach_a_plausible_payload(self):
        o, p, s, r = deepcopy(self.lag)
        o["evidence"] = deepcopy(self.corrected[0]["evidence"])
        self.assertEqual(self.validate((o, p, s, r))["status"], "CONTRADICTED")


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--repo", type=Path, default=Path(os.environ.get("OG_PINNED_MEMORY_REPO", str(DEFAULT_REPO))))
    parser.add_argument("--phase", choices=PHASES, default="corrected")
    kind = parser.add_mutually_exclusive_group()
    kind.add_argument("--emit-fixture", action="store_true")
    kind.add_argument("--emit-request", action="store_true")
    kind.add_argument("--emit-sources", action="store_true")
    args = parser.parse_args()
    repo = pinned_repo(args.repo)
    if args.emit_request or args.emit_sources:
        request, sources = enrolled(args.phase)
        sys.stdout.buffer.write(canonical_bytes(request if args.emit_request else sources))
    elif args.emit_fixture:
        o, p, s, _ = observation(repo, args.phase)
        result = export_memory_spans(o, pin=p, source_bytes=s)
        expected = "UNAVAILABLE" if args.phase == "lag" else "RESOLVED"
        if result["status"] != expected:
            raise SystemExit("Fresh Memory observation did not match the enrolled fixture.")
        sys.stdout.buffer.write(canonical_bytes(result))
    else:
        os.environ["OG_PINNED_MEMORY_REPO"] = str(repo)
        unittest.main(argv=[__file__])


if __name__ == "__main__":
    main()
