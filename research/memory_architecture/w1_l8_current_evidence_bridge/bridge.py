"""Local host-only bridge from pinned fictional L8 originals to current Memory MCP evidence."""

import argparse
import asyncio
from contextlib import closing
from dataclasses import replace
import importlib.util
import json
import os
from pathlib import Path
import sqlite3
import subprocess
import sys
import tempfile

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

from orderguard_memory import current_evidence as current
from orderguard_memory.store import Memory

ENV = "ORDERGUARD_MEMORY_EVIDENCE_"
WRITER = "writer.sqlite"
ACTIVE = "active.json"
STREAM = "fixture/l8-memory-originals/v1"
KIND = "l8-verified-original-import-v1"
STAMP = "2027-01-01T00:00:00Z"
MAX_ORIGINALS = 16
MAIN_REPO = Path(__file__).resolve().parents[3]


def load_projection(path):
    spec = importlib.util.spec_from_file_location("l8_signed_projection", path)
    if spec is None or spec.loader is None:
        raise ValueError("trusted host must provide the checked-in signed projection adapter")
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def sync_directory(path):
    fd = os.open(path, os.O_RDONLY | os.O_DIRECTORY)
    try:
        os.fsync(fd)
    finally:
        os.close(fd)


def activate(root, manifest, projection):
    with tempfile.NamedTemporaryFile(dir=root, prefix=".manifest-", delete=False) as file:
        pending = Path(file.name)
        file.write(projection.wire(manifest))
        file.flush()
        os.fsync(file.fileno())
    os.replace(pending, root / ACTIVE)
    sync_directory(root)


class Bridge:
    """Bounded, single host writer; construction grants no economic authority."""

    def __init__(self, root, repo, projection):
        self.root, self.repo, self.projection = root, repo, projection
        self.scope = projection.enrollment(repo, "original").memory_scope

    def initialize(self):
        require(not (self.root / WRITER).exists(), "fixture writer already exists")
        with closing(Memory(self.root / WRITER).db) as conn:
            Memory(db=conn).add(current.HEADER_ID, STAMP, current.HEADER_KIND, self.scope, "enrollment",
                                self.projection.wire({"scope": self.scope, "stream": STREAM}).decode("utf-8"))

    def frontier(self):
        return current.Enrollment(self.root / WRITER, self.root / ACTIVE, self.scope, STREAM).sample_writer()

    def import_original(self, name, *, fixture_enrollment=None):
        # No user-supplied DTO or raw text: resolve only via the host-enrolled actual verifier.
        enrolled = fixture_enrollment or self.projection.enrollment(self.repo, name)
        require(enrolled.name == name and enrolled.memory_scope == self.scope, "wrong host enrollment")
        native, projected, raw = self.projection.read_source(self.repo, self.root, enrolled)
        if projected is None:
            return {"status": "NOT_IMPORTED", "verified_source_status": native["status"],
                    "reason": native["reason"], "memory_after": self.frontier().seq}
        expected = {k: v for k, v in projected.items() if k != "memory_arrival_seq"}
        return self._append_verified(expected, raw)

    def _append_verified(self, receipt, raw):
        # Internal seam: only call after the signed-source adapter returns verified evidence.
        p = self.projection
        occ = receipt["native_occurrence"]["id"]
        require(p.hx(occ, 32) and receipt["paper_only"] is True and receipt["authorizes_action"] is False
                and "memory_arrival_seq" not in receipt and isinstance(raw, bytes)
                and 0 < len(raw) <= 4096 and p.sha(raw) == receipt["native_occurrence"]["signed_body_sha256"]
                and "fictional/l8-original/" + p.sha(p.wire(receipt["native_scope"])) == self.scope,
                "unbound verified import")
        sid = "l8-import/" + occ
        body = p.wire({"receipt": receipt, "canonical_signed_body": raw.decode("utf-8")}).decode("utf-8")
        writer = Memory(self.root / WRITER)
        with closing(writer.db):
            prior = writer.get(sid)
            before = self.frontier().seq
            if prior is None:
                require(before <= MAX_ORIGINALS, "synthetic import bound")
                require(not writer.db.execute("SELECT 1 FROM log WHERE kind=? AND title=?",
                                              (KIND, receipt["claim_key"])).fetchone(),
                        "different occurrence already owns this original key")
            # Native idempotency: same bytes are a no-op; same identity with different bytes is refused.
            writer.add(sid, STAMP, KIND, self.scope, receipt["claim_key"], body)
            after = self.frontier().seq
            require(after == before + (prior is None), "unexpected native Memory commit sequence")
        return {"status": "IMPORTED" if prior is None else "DUPLICATE",
                "claim_key": receipt["claim_key"], "occurrence": occ, "memory_after": after,
                "native_event": receipt["native_occurrence"]["source_event_seq"],
                "native_head": receipt["native_source_cut"]["native_head"]}

    def publish(self):
        p = self.projection
        writer = self.root / WRITER
        head = self.frontier()
        with closing(sqlite3.connect(writer.as_uri() + "?mode=ro", uri=True, isolation_level=None)) as conn:
            conn.execute("PRAGMA query_only=ON")
            conn.execute("BEGIN")
            memory = Memory(db=conn)
            require(memory.verify() and 1 <= head.seq <= MAX_ORIGINALS + 1, "writer prefix not verified")
            rows = conn.execute("SELECT n,id,kind,origin,title,body,hash FROM log WHERE n <= ? ORDER BY n",
                                (head.seq,)).fetchall()
        require(len(rows) == head.seq and rows[-1][-1] == head.head and rows[0][1:4] ==
                (current.HEADER_ID, current.HEADER_KIND, self.scope), "captured writer prefix shifted")
        current_pointer = self.root / ACTIVE
        if current_pointer.exists():
            old = current.Enrollment(writer, current_pointer, self.scope, STREAM).read_publication()
            require(old.frontier.seq <= head.seq and rows[old.frontier.seq - 1][-1] == old.frontier.head,
                    "previous publication is not a prefix of the captured writer")
        receipts, bodies = [], {}
        for n, sid, kind, scope, key, body, _ in rows[1:]:
            pack = p.decode(body.encode("utf-8"))
            require(set(pack) == {"receipt", "canonical_signed_body"}, "unexpected import envelope")
            receipt = pack["receipt"]
            occ = receipt["native_occurrence"]["id"]
            raw = pack["canonical_signed_body"].encode("utf-8")
            require(kind == KIND and scope == self.scope and sid == "l8-import/" + occ and
                    key == receipt["claim_key"] and receipt["authorizes_action"] is False and
                    p.sha(raw) == receipt["native_occurrence"]["signed_body_sha256"], "retained import not bound")
            receipts.append({**receipt, "memory_arrival_seq": n})
            bodies[occ] = raw
        fd, name = tempfile.mkstemp(prefix=".closed-", suffix=".sqlite", dir=self.root)
        os.close(fd)
        temporary = Path(name)
        config = p.build_export(temporary, self.scope, receipts, bodies, head.seq)
        digest = config[ENV + "EXPORT_SHA256"]
        immutable = self.root / f"export_{head.seq}_{digest[:16]}.sqlite"
        with temporary.open("rb") as data:
            os.fsync(data.fileno())
        if immutable.exists():
            require(p.sha(immutable.read_bytes()) == digest, "existing generation differs")
            temporary.unlink()
        else:
            temporary.rename(immutable)
        sync_directory(self.root)
        manifest = {"schema": current.PUBLICATION_SCHEMA, "scope": self.scope, "stream": STREAM,
                    "through": head.seq, "source_head": head.head, "export": immutable.name,
                    "export_sha256": digest, "catalog_id": config[ENV + "CATALOG_ID"],
                    "catalog_sha256": config[ENV + "CATALOG_SHA256"]}
        activate(self.root, manifest, p)
        return manifest

    def mcp_config(self, old):
        return {
            "PYTHONPATH": str(self.repo / "python"), "ORDERGUARD_HOME": str(self.root),
            "OG_LLM": "replay", "ORDERGUARD_RECEIVER_URL": "", ENV + "SCOPE": self.scope,
            ENV + "WRITER_DB": str(self.root / WRITER), ENV + "WRITER_STREAM": STREAM,
            ENV + "PUBLICATION": str(self.root / ACTIVE),
            ENV + "EXPORT": str(self.root / old["export"]), ENV + "EXPORT_SHA256": old["export_sha256"],
            ENV + "CATALOG_ID": old["catalog_id"], ENV + "CATALOG_SHA256": old["catalog_sha256"],
        }


async def call(client, key, tool="read_current_memory_evidence", **fields):
    result = await client.call_tool(tool, {"claim_key": key, "valid_at": 1, **fields})
    require(not result.isError and len(result.content) == 1 and result.content[0].type == "text",
            "actual stdio tool did not respond")
    body = result.structuredContent
    require(body == json.loads(result.content[0].text) and body["authorizes_action"] is False,
            "MCP text and structured outputs differ or imply authority")
    return body


def cut(result, expected_status, expected_seq):
    require(result["status"] == expected_status and result["sampled_writer_frontier"]["sequence"] == expected_seq,
            "unexpected tool status or writer sequence")
    require((result["evidence"] is None) == (expected_status != "EVIDENCE_RESOLVED"),
            "unsuccessful current read exposed source evidence")
    return result["evidence"]


async def observe(repo, adapter, projection):
    p = projection
    with tempfile.TemporaryDirectory(prefix="og-l8-current-bridge-") as tmp:
        root = Path(tmp)
        bridge = Bridge(root, repo, p)
        bridge.initialize()
        held = bridge.import_original("held")
        require(held["status"] == "NOT_IMPORTED" and held["memory_after"] == 1 and
                held["reason"] == "no_completed_local_effect_at_pinned_cut", "held original filed an effect")
        bad = replace(p.enrollment(repo, "approved"), image_sha256="0" * 64)
        try:
            bridge.import_original("approved", fixture_enrollment=bad)
        except p.Rejected:
            require(bridge.frontier().seq == 1, "unverified source advanced the writer")
        else:
            raise ValueError("wrong host enrollment was accepted")
        approved = bridge.import_original("approved")
        require(approved["status"] == "IMPORTED" and approved["memory_after"] == 2, "first arrival not committed")
        require(bridge.import_original("approved") == {**approved, "status": "DUPLICATE"}, "duplication changed arrival")
        old = bridge.publish()
        claims = {name: p.enrollment(repo, name).claim_key for name in ("approved", "original")}
        # Independent exact byte oracle from the signed-source reader, not from the publisher export.
        received = {name: p.read_source(repo, root, p.enrollment(repo, name)) for name in claims}
        records = {name: {**received[name][1], "memory_arrival_seq": seq}
                   for name, seq in (("approved", 2), ("original", 3))}
        native_bodies = {records[name]["native_occurrence"]["id"]: received[name][2] for name in claims}
        _, original_receipt, original_body = received["approved"]
        collision = {k: v for k, v in original_receipt.items() if k != "memory_arrival_seq"}
        collision["source_provenance"] = {**collision["source_provenance"], "basis": "synthetic-conflict-test"}
        try:
            bridge._append_verified(collision, original_body)
        except ValueError as error:
            require("different content" in str(error) and bridge.frontier().seq == 2,
                    "conflicting identity did not fail through native Memory")
        else:
            raise ValueError("same identity with changed receipt was accepted")

        witness = {}
        params = StdioServerParameters(command=sys.executable, args=["-B", "-m", "orderguard_mcp"],
                                       cwd=str(root), env=bridge.mcp_config(old))
        async with stdio_client(params) as streams:
            async with ClientSession(*streams) as client:
                await client.initialize()
                before = cut(await call(client, claims["approved"]), "EVIDENCE_RESOLVED", 2)
                witness["approved_before"] = p.proof(before, records["approved"], "EVIDENCE_RESOLVED", native_bodies)
                cut(await call(client, claims["original"]), "MISSING_EVIDENCE", 2)
                original = bridge.import_original("original")
                require(original["status"] == "IMPORTED" and original["memory_after"] == 3 and
                        original["occurrence"] != approved["occurrence"] and
                        original["native_event"] < approved["native_event"], "independent reverse-spaced arrival required")
                witness["pending"] = {}
                for label, key in claims.items():
                    gap = await call(client, key)
                    cut(gap, "PUBLICATION_LAG", 3)
                    witness["pending"][label] = gap
                archived = await call(client, claims["approved"], "compare_memory_evidence",
                                      earlier_known_cut=1, later_known_cut=2)
                require(archived["later"]["proofs"] == before["proofs"], "static historical proof changed")
                witness["archived_during_lag"] = p.proof(archived["later"], records["approved"],
                                                         "EVIDENCE_RESOLVED", native_bodies)
                # Replay in a fresh process, rather than passing importer objects to the projector.
                publication = json.loads(subprocess.check_output(
                    [sys.executable, "-B", str(Path(__file__).resolve()), "publish", "--repo", str(repo),
                     "--adapter", str(adapter), "--store", str(root)],
                    env={"PYTHONPATH": str(repo / "python"), "PATH": os.environ.get("PATH", os.defpath)},
                    text=True, timeout=12))
                after = cut(await call(client, claims["approved"]), "EVIDENCE_RESOLVED", 3)
                require(after["proofs"] == before["proofs"], "distinct native arrival rewrote the 60-unit proof")
                witness["approved_after"] = p.proof(after, records["approved"], "EVIDENCE_RESOLVED", native_bodies)
                witness["original_after"] = p.proof(cut(await call(client, claims["original"]), "EVIDENCE_RESOLVED", 3),
                                                      records["original"], "EVIDENCE_RESOLVED", native_bodies)
                cut(await call(client, "unsupported/correction"), "MISSING_EVIDENCE", 3)
        require(bridge.import_original("original") == {**original, "status": "DUPLICATE"},
                "original duplicate changed writer after publication")
        require(p.sha((root / old["export"]).read_bytes()) == old["export_sha256"], "old export mutated")
        return {"schema": "og.synthetic-l8-current-evidence-bridge/1", "status": "PASS",
                "product_commit": subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=repo, text=True).strip(),
                "product_reader_tree": subprocess.check_output(
                    ["git", "rev-parse", "HEAD:python/orderguard_memory"], cwd=repo, text=True).strip(),
                "adapter_sha256": p.sha(adapter.read_bytes()), "held": held,
                "imports": {"approved": approved, "original": original},
                "controls": {"bad_pin": "refused_no_writer_commit", "same_identity_changed": "refused_no_writer_commit",
                             "exact_reimport": "no_commit", "approved_proofs_unchanged": True},
                "publications": {"old": old, "replayed": publication}, "stdio": witness,
                "limits": "Trusted scoped single writer, synthetic pinned native source, no native currentness or "
                          "complete durable native delivery claim. No correction or economic operation."}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("observe", "publish"))
    parser.add_argument("--repo", type=Path, default=MAIN_REPO)
    parser.add_argument("--adapter", type=Path, help="trusted host adapter path; defaults to checked-in sibling")
    parser.add_argument("--store", type=Path)
    args = parser.parse_args()
    repo = args.repo.resolve()
    default_adapter = repo / "research/memory_architecture/w1_l8_signed_projection/projection.py"
    adapter = args.adapter.resolve() if args.adapter else default_adapter
    projection = load_projection(adapter)
    if args.mode == "publish":
        require(args.store is not None, "host store path required to publish")
        result = Bridge(args.store.resolve(), repo, projection).publish()
    else:
        result = asyncio.run(asyncio.wait_for(observe(repo, adapter, projection), timeout=45))
    print(projection.wire(result).decode("utf-8"))


if __name__ == "__main__":
    main()
