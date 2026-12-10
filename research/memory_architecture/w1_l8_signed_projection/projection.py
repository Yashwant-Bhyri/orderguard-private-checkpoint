"""Synthetic-only projection from a pinned local L8 verifier to a detached Memory export."""
import argparse
import base64
import asyncio
from contextlib import closing
from dataclasses import dataclass
from decimal import Decimal, InvalidOperation
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sqlite3
import sys
import tempfile

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
from cryptography.hazmat.primitives.serialization import Encoding, PublicFormat, load_pem_public_key
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from orderguard_memory.evidence_bundle import CATALOG
from orderguard_memory.store import Memory

ROOT_PIN = "e8f73de7fcec8c0bbde9464c5201b29d6ffd3785d2b8db1f84470c8438b9ad96"
RESULT = "og.read-local-original-occurrence/1"
PROJECTED = "og.memory.l8-local-original-projection/1"
ENV = "ORDERGUARD_MEMORY_EVIDENCE_"
NOT_REPRESENTED = ("execution_correction", "venue_ack", "settlement", "reserved_capacity_change")
CASES = ("held", "approved", "original")
FIXTURE_EFFECTIVE_AT = 1
ARRIVAL = {"held": 101, "approved": 103, "original": 107}
CAT_ID = "synthetic/l8-projected-originals"
class Rejected(ValueError):
    pass


def require(condition, reason):
    if not condition:
        raise Rejected(reason)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def wire(obj):
    return json.dumps(obj, sort_keys=True, ensure_ascii=False, separators=(",", ":"), allow_nan=False).encode()


def distinct(items):
    result = dict(items)
    require(len(result) == len(items), "JSON fields must be unique")
    return result


def decode(raw):
    require(0 < len(raw) <= 16384, "unexpected proof size")
    return json.loads(raw, object_pairs_hook=distinct)


def pin_blob(path, digest):
    data = path.read_bytes()
    require(sha(data) == digest, f"pinned enrollment changed: {path.name}")
    return decode(data)


def shape(value, fields):
    return type(value) is dict and set(value) == set(fields.split())


def hx(value, n=64):
    return type(value) is str and re.fullmatch(f"[0-9a-f]{{{n}}}", value) is not None


def n(value, low, high=2**53-1):
    return type(value) is int and low <= value <= high


@dataclass(frozen=True)
class Enrollment:
    name: str
    selector: dict
    image_sha256: str
    public_pem_sha256: str
    root_sha256: str = ROOT_PIN

    @property
    def memory_scope(self):
        return "fictional/l8-original/" + sha(wire(self.selector["scope"]))

    @property
    def claim_key(self):
        return "l8-original/" + self.selector["orderId"]


def enrollment(repo, name):
    require(name in CASES, "unsupported fixture")
    directory = repo / "research/order_engine/paper_corrective_lifecycle_v1/original-v1"
    manifest = pin_blob(directory / "pins.json", ROOT_PIN)
    query = f"read-{name}.json"
    expected = pin_blob(directory / query, manifest[query])
    return Enrollment(name, expected, manifest["held-cut.sqlite" if name == "held" else "paper.sqlite"],
                      manifest["source-public.pem"])


def from_trusted_verifier(result, enrolled, arrival):
    """Internal typed conversion only: authentic provenance comes from pinned verifier invocation."""
    require(n(arrival, 1), "invalid host arrival sequence")
    require(shape(result, "schema status reason scope original source_cut occurrence execution_correction "
                          "venue_ack settlement reserved_capacity_change may_act") and result["schema"] == RESULT,
            "unsupported verifier result shape")
    require(result["may_act"] is False and all(result[k] is None for k in NOT_REPRESENTED),
            "authority or unsupported effect supplied")
    if result["status"] == "unknown":
        require(all(result[k] is None for k in ("scope", "original", "source_cut", "occurrence"))
                and type(result["reason"]) is str and bool(result["reason"]), "unknown carried effect material")
        return None
    require(result["status"] == "verified_local_original_occurrence" and result["reason"] is None,
            "unverified original result")
    expect = enrolled.selector
    original, cut, occ = (result[x] for x in ("original", "source_cut", "occurrence"))
    require(result["scope"] == expect["scope"], "wrong native scope or publisher")
    require(shape(original, "id clientId actionHash symbol side")
            and (original["id"], original["clientId"], original["actionHash"]) ==
            (expect["orderId"], expect["clientOrderId"], expect["actionHash"])
            and original["side"] in {"buy", "sell"} and type(original["symbol"]) is str,
            "wrong enrolled order instance")
    require(shape(cut, "physical_sha256 native_head order_creation_seq order_creation_hash")
            and cut["physical_sha256"] == enrolled.image_sha256 and cut["native_head"] == expect["exactHead"]
            and hx(cut["order_creation_hash"]), "wrong physical source or native head")
    require(shape(occ, "id revision source_event_type source_event_seq source_event_hash executed "
                       "source_reported_at_ms signed_body_sha256 publisher_public_key_spki_sha256 signature_verified"),
            "wrong signed occurrence shape")
    head = cut["native_head"]
    created, executed = cut["order_creation_seq"], occ["source_event_seq"]
    require(n(created, 1, head["seq"]) and n(executed, created, head["seq"])
            and hx(occ["source_event_hash"]) and hx(occ["signed_body_sha256"])
            and hx(occ["id"], 32) and type(occ["revision"]) is int and occ["revision"] == 1
            and n(occ["source_reported_at_ms"], 0) and occ["signature_verified"] is True
            and occ["publisher_public_key_spki_sha256"] == expect["scope"]["sourceKeySha256"],
            "unbound occurrence/signature provenance")
    require((occ["source_event_type"] == "filled" and executed == created and
             occ["source_event_hash"] == cut["order_creation_hash"])
            or (occ["source_event_type"] == "approved" and executed > created), "not an original filled/approved lifecycle")
    require(executed != head["seq"] or occ["source_event_hash"] == head["hash"], "event at head differs from pinned head")
    number = occ["executed"]
    require(shape(number, "units unit priceUsdPerUnit notionalUsdCents") and number["unit"] == "instrument_units"
            and n(number["units"], 1) and n(number["notionalUsdCents"], 1)
            and type(number["priceUsdPerUnit"]) is str
            and re.fullmatch(r"[1-9][0-9]{0,7}(?:\.[0-9]{1,2})?|0\.[0-9]{1,2}", number["priceUsdPerUnit"]),
            "unsupported source quantity/price shape")
    try:
        price = Decimal(number["priceUsdPerUnit"])
        require(price > 0 and number["units"] * price * 100 == number["notionalUsdCents"],
                "source amount inconsistent")
    except InvalidOperation as exc:
        raise Rejected("source amount inconsistent") from exc
    return {
        "schema": PROJECTED, "paper_only": True, "authorizes_action": False,
        "native_scope": result["scope"], "claim_key": enrolled.claim_key,
        "memory_arrival_seq": arrival, "original_order": original,
        "native_source_cut": cut, "native_occurrence": occ,
        "source_provenance": {"fixture_enrollment_sha256": enrolled.root_sha256,
                              "accepted_readback_dto_sha256": sha(wire(result)),
                              "basis": "trusted_local_verifier_returned_signed_original"},
        "unsupported": list(NOT_REPRESENTED),
    }


def signed_body(repo, enrolled, projected):
    """Independently bind the exact canonical signed bytes to the validated native event."""
    directory = repo / "research/order_engine/paper_corrective_lifecycle_v1/original-v1"
    image = directory / "paper.sqlite"  # Held material never enters this route.
    def image_check():
        require(image.is_file() and not image.is_symlink() and 0 < image.stat().st_size <= (32 << 20)
                and not any(Path(str(image)+suffix).exists() for suffix in ("-wal", "-shm", "-journal"))
                and sha(image.read_bytes()) == enrolled.image_sha256, "native image no longer matches its pin")
    image_check()
    native = projected["native_occurrence"]
    with closing(sqlite3.connect(image.as_uri()+"?mode=ro&immutable=1", uri=True)) as conn:
        conn.execute("PRAGMA query_only=ON")
        row = conn.execute("SELECT seq,type,order_id,payload,prev_hash,hash FROM events WHERE seq=?",
                           (native["source_event_seq"],)).fetchone()
    require(row is not None, "native occurrence event missing")
    seq, kind, oid, payload, prev, digest = row
    require(kind == native["source_event_type"] and oid == projected["original_order"]["id"]
            and digest == native["source_event_hash"]
            and sha("|".join((prev,str(seq),kind,oid,payload)).encode()) == digest,
            "native event binding failed")
    envelope = decode(payload)["paperExecutionOriginalV1"]
    require(shape(envelope, "body signature"), "unsupported signed body envelope")
    body = envelope["body"]
    require(body["scope"] == projected["native_scope"] and body["order"] == projected["original_order"]
            and body["executed"] == native["executed"] and body["executionOccurrenceId"] == native["id"]
            and body["revision"] == native["revision"] and body["sourceReportedAtMs"] == native["source_reported_at_ms"]
            and body["knownBy"] == {"eventType": kind, "seq": seq, "previousHash": prev},
            "signed body differs from typed receipt")
    raw = wire(body)
    require(sha(raw) == native["signed_body_sha256"], "native signed body hash mismatch")
    pem = (directory / "source-public.pem").read_bytes()
    require(len(pem) <= 4096 and sha(pem) == enrolled.public_pem_sha256, "wrong enrolled public key")
    pub = load_pem_public_key(pem)
    require(isinstance(pub, Ed25519PublicKey) and sha(pub.public_bytes(Encoding.DER, PublicFormat.SubjectPublicKeyInfo))
            == native["publisher_public_key_spki_sha256"], "wrong native publisher")
    sig = envelope["signature"]
    require(type(sig) is str and re.fullmatch("[A-Za-z0-9_-]{86}",sig), "invalid detached publisher signature")
    sig_bytes = base64.urlsafe_b64decode(sig+"==")
    require(base64.urlsafe_b64encode(sig_bytes).decode().rstrip("=") == sig, "noncanonical signature")
    pub.verify(sig_bytes, raw)
    image_check()
    return raw


def read_source(repo, scratch, enrolled):
    verifier = repo / "research/order_engine/paper_original_effect_readback_v1/verify_source.py"
    settings = {"HOME": str(scratch), "PATH": os.environ.get("PATH", os.defpath)}
    raw = subprocess.check_output([sys.executable, "-B", str(verifier), enrolled.name],
                                  cwd=scratch, env=settings, timeout=8)
    result = decode(raw)
    projected = from_trusted_verifier(result, enrolled, ARRIVAL[enrolled.name])
    return result, projected, signed_body(repo, enrolled, projected) if projected is not None else None


def build_export(path, mem_scope, records, native_bodies, through):
    records = sorted(records, key=lambda record: record["memory_arrival_seq"])
    arrivals = [r["memory_arrival_seq"] for r in records]
    require(len(set(arrivals)) == len(arrivals) and all(n(x, 1, through) for x in arrivals), "invalid arrival order")
    require(all("fictional/l8-original/" + sha(wire(r["native_scope"])) == mem_scope for r in records), "cross-scope evidence")
    require(len({r["claim_key"] for r in records}) == len(records), "duplicate original order")
    require(len({r["native_occurrence"]["id"] for r in records}) == len(records), "duplicate native occurrence")
    mem = Memory(path)
    rows = []
    with closing(mem.db):
        for r in records:
            key, occ = r["claim_key"], r["native_occurrence"]["id"]
            native_key = "l8-signed-body/" + occ
            native_raw = native_bodies[occ]
            require(sha(native_raw) == r["native_occurrence"]["signed_body_sha256"], "wrong retained native body")
            for k, sid, raw, deps in ((native_key, "l8-native/" + occ, native_raw, []),
                                      (key, "l8-projection/" + occ, wire(r),
                                       [{"key": native_key, "revision": "original-v1"}])):
                mem.add(sid, "2027-01-01T00:00:00Z", "memory-evidence-source-v1", mem_scope, k, raw.decode())
                rows.append({"key": k, "revision": "original-v1", "previous": None,
                             "known_from": r["memory_arrival_seq"], "valid_from": FIXTURE_EFFECTIVE_AT,
                             "valid_until": FIXTURE_EFFECTIVE_AT + 1, "deps": deps,
                             "pointer": {"source_id": sid, "source_sha256": sha(raw), "start": 0,
                                         "end": len(raw), "span_sha256": sha(raw)}})
        catalog = wire({"schema": CATALOG, "scope": mem_scope, "through_cut": through, "revisions": rows})
        mem.add(CAT_ID, "2027-01-01T00:00:00Z", "memory-evidence-catalog-v1", mem_scope, "catalog", catalog.decode())
        require(mem.verify(), "Memory projection failed verification")
    return {ENV + k: v for k, v in (("EXPORT", str(path)), ("SCOPE", mem_scope), ("EXPORT_SHA256", sha(path.read_bytes())),
                                   ("CATALOG_ID", CAT_ID), ("CATALOG_SHA256", sha(catalog)))}


async def mcp_reads(repo, scratch, config, plan):
    settings = dict(config, PYTHONPATH=str(repo / "python"), HOME=str(scratch), ORDERGUARD_HOME=str(scratch),
                    OG_LLM="replay", ORDERGUARD_RECEIVER_URL="")
    params = StdioServerParameters(command=sys.executable, args=["-B", "-m", "orderguard_mcp"],
                                  cwd=scratch, env=settings)
    replies = {}
    async with stdio_client(params) as streams:
        async with ClientSession(*streams) as client:
            await client.initialize()
            for label, key, first, last in plan:
                res = await client.call_tool("compare_memory_evidence",
                                             dict(claim_key=key, valid_at=FIXTURE_EFFECTIVE_AT,
                                                  earlier_known_cut=first, later_known_cut=last))
                require(not res.isError and len(res.content) == 1 and res.content[0].type == "text",
                        "unexpected actual MCP result")
                reply = res.structuredContent
                require(reply == json.loads(res.content[0].text) and reply["authorizes_action"] is False,
                        "unexpected MCP structured evidence")
                for cut, requested in (("earlier", first), ("later", last)):
                    require(reply[cut]["scope"] == config[ENV+"SCOPE"] and reply[cut]["known_cut"] == requested,
                            "MCP moved the independently requested scope or arrival cut")
                replies[label] = reply
    return replies


def proof(cut, expected, status, native_bodies):
    require(cut["status"] == status and cut["authorizes_action"] is False, "wrong proof status")
    if expected is None:
        require(cut["proofs"] == [], "gap exposed original or unsupported proof")
        return {"known_cut": cut["known_cut"], "status": cut["status"], "proofs": 0}
    body_proof, receipt_proof = cut["proofs"]
    occ = expected["native_occurrence"]["id"]
    native_raw = native_bodies[occ]
    native_key = "l8-signed-body/" + occ
    def verify(p, key, sid, raw, deps):
        require(p["source_id"] == sid and p["key"] == key and p["revision"] == "original-v1"
                and p["dependencies"] == deps and p["start"] == 0 and p["end"] == len(raw)
                and p["quote"].encode() == raw and p["span_sha256"] == p["source_sha256"] == sha(raw),
                "MCP projected original bytes differ")
    verify(body_proof, native_key, "l8-native/" + occ, native_raw, [])
    raw = wire(expected)
    verify(receipt_proof, expected["claim_key"], "l8-projection/" + occ, raw,
           [{"key": native_key,"revision":"original-v1"}])
    return {"known_cut": cut["known_cut"], "status": status, "proofs": 2,
            "native_signed_body_bytes": [0, len(native_raw)], "native_signed_body_span_sha256": sha(native_raw),
            "projected_record_bytes": [0, len(raw)], "projected_record_sha256": sha(raw), "projected_claim": expected}


async def run(repo):
    with tempfile.TemporaryDirectory(prefix="og-l8-memory-projection-") as tmp:
        scratch = Path(tmp)
        enrolled = {name: enrollment(repo, name) for name in CASES}
        received = {name: read_source(repo, scratch, enrolled[name]) for name in CASES}
        held, approved, original = (received[name][1] for name in CASES)
        require(held is None and received["held"][0]["reason"] == "no_completed_local_effect_at_pinned_cut",
                "held snapshot must not show a completed occurrence")
        require(approved["native_occurrence"]["executed"]["units"] == 60
                and original["native_occurrence"]["executed"]["units"] == 40
                and approved["claim_key"] != original["claim_key"]
                and approved["native_occurrence"]["source_event_seq"] > original["native_occurrence"]["source_event_seq"]
                and approved["memory_arrival_seq"] < original["memory_arrival_seq"],
                "distinct original effects or independent arrival order not demonstrated")
        export = scratch / "projection.sqlite"
        native_bodies = {received[name][1]["native_occurrence"]["id"]: received[name][2]
                         for name in ("approved", "original")}
        config = build_export(export, enrolled["original"].memory_scope, (approved, original), native_bodies, ARRIVAL["original"])
        archive_key = enrolled["original"].claim_key
        approval_key = enrolled["approved"].claim_key
        replies = await mcp_reads(repo, scratch, config, (
            ("held_before_approval", approval_key, ARRIVAL["held"], ARRIVAL["held"] + 1),
            ("approved_at_arrival", approval_key, ARRIVAL["held"], ARRIVAL["approved"]),
            ("late_original_arrival", archive_key, ARRIVAL["approved"], ARRIVAL["original"]),
            ("approval_unchanged_by_distinct_original", approval_key, ARRIVAL["approved"], ARRIVAL["original"]),
            ("unsupported_correction", "l8-correction/" + enrolled["original"].selector["orderId"],
             ARRIVAL["approved"], ARRIVAL["original"]),
        ))
        lost, fresh, none = "NOT_YET_KNOWN", "EVIDENCE_RESOLVED", "MISSING_EVIDENCE"
        expected = {
            "held_before_approval": [(None, lost), (None, lost)],
            "approved_at_arrival": [(None, lost), (approved, fresh)],
            "late_original_arrival": [(None, lost), (original, fresh)],
            "approval_unchanged_by_distinct_original": [(approved, fresh), (approved, fresh)],
            "unsupported_correction": [(None, none), (None, none)],
        }
        report = {label: {cut: proof(reply[cut], value, status, native_bodies)
                          for cut, (value, status) in zip(("earlier", "later"), expected[label], strict=True)}
                  for label, reply in replies.items()}
        require(replies["approval_unchanged_by_distinct_original"]["status"] == "UNCHANGED"
                and replies["approval_unchanged_by_distinct_original"]["delta"] == [], "distinct order rewrote approval")
        require(sha(export.read_bytes()) == config[ENV+"EXPORT_SHA256"], "MCP altered the closed projection")
        return {"schema": "og.synthetic-l8-memory-projection-witness/1", "status": "PASS",
                "held_native_readback": {"status": received["held"][0]["status"], "reason": received["held"][0]["reason"],
                                         "native_head_expected": enrolled["held"].selector["exactHead"], "projected": False},
                "scope": config[ENV+"SCOPE"], "observed_mcp": report, "host_arrivals": ARRIVAL,
                "export_sha256": config[ENV+"EXPORT_SHA256"], "catalog_sha256": config[ENV+"CATALOG_SHA256"],
                "limits": "Offline signed fictional L8 verifier -> detached projected records -> existing MCP; "
                          "canonical signed native body bytes, not the surrounding physical event JSON, live receiver/currentness, "
                          "runtime compaction, or action authority."}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("repo", type=Path)
    args = parser.parse_args()
    print(json.dumps(asyncio.run(asyncio.wait_for(run(args.repo.resolve()), timeout=30)),
                     indent=2, sort_keys=True, ensure_ascii=True))
