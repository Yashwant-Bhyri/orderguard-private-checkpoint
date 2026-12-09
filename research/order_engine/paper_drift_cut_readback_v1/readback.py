"""Independent, read-only acceptance for one frozen C11 installation; not a drift scorer."""
from __future__ import annotations

import base64
from datetime import datetime
import hashlib
import json
from pathlib import Path
import subprocess
import sys

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey

HERE = Path(__file__).resolve().parent
ENGINE = HERE.parent
ROOT = ENGINE.parents[1]
WRAPPER = ENGINE / "paper_drift_known_cut_v1"
FIXTURE = WRAPPER / "fixture"
REGISTRY = "37622de462ab63b12257990403d3d47736afad12b090704b22889f5a8efa02f9"
OLD_WITNESS = "adfadfd706826e2e01581a7c63dfd9773a9d313c85f5dc652c07a88ebdf18477"
TAPE = "2da02d1a4ee29b14f5b2f6082591e17bcfefbb6b63fe733e7486a9a801bf1fd0"
AMEND = "d6ec3909f1965078ba36d577b229d46dc81bd29d9e184af8178bc379759fcc0f"
NATIVE_OLD = "4a5c61d6dbe2c6dc0c4525e28e7de9e47e8c5829fab43bf41651590be6c19960"
SOURCE = "acc8a8cf3b655227faf54e8df952ca2dd02326c13d099da43e80f9ef611a7718"


def need(condition, msg):
    if not condition:
        raise ValueError(msg)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def canon(obj):
    return json.dumps(obj, allow_nan=False, sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode()


def checked(path, digest):
    raw = path.read_bytes()
    need(sha(raw) == digest, "unexpected artifact: " + path.name)
    return raw


def physical(collection, digest):
    return checked(FIXTURE / collection / (digest + ".json"), digest)


def source_read():
    raw = checked(ENGINE / "paper_drift_after_revision_observation_v1/witness.json", OLD_WITNESS)
    public = json.loads(checked(ROOT / "research/system_one_lab/c11_purpose_drift_view/paper.json", SOURCE))
    ctrl = json.loads(raw)["controlled_same_21_work_rows"]
    registry = json.loads(checked(FIXTURE / "operator/registry.json", REGISTRY))
    tape = json.loads(physical("objects", registry["tape"]))
    scope = public["scope"]
    book = registry["book"]
    rows = tape["activity"]
    need(book == "museum-A" and scope == registry["scope"] == tape["scope"], "enrollment")
    need(rows == public["activity"][:21] and len(rows) == len({row["id"] for row in rows}) == 21
         and sha(canon(rows)) == TAPE and all(r["scope"] == scope for r in rows)
         and tape["work_catalogue"] == public["work_catalogue"], "not the same complete first 21 items")
    cuts = {name: json.loads(physical("cuts", desc["sha256"])) for name, desc in registry["cuts"].items()}

    def complete(c):
        receipts = c["receipts"]
        return (c["scope"] == scope and c["tape"] == registry["tape"]
                and c["count"] == len(receipts) > 0 and c["tip"] == sha(canon(receipts[-1]))
                and all(r["seq"] == i+1 and r["scope"] == scope and
                        r["previous_receipt"] == (sha(canon(receipts[i-1])) if i else None)
                        for i, r in enumerate(receipts)))
    old, later = cuts["old"], cuts["later"]
    need(complete(old) and complete(later) and old["receipts"] == later["receipts"][:1]
         and len(later["receipts"]) == 2, "old/new membership or prefix")
    need(not complete(cuts["missing-arrival"]) and complete(cuts["transcript-claim"]), "receipt controls")
    r1, r2 = later["receipts"]
    base, amend = [json.loads(physical("objects", r["object_sha256"])) for r in (r1, r2)]
    need(r2["object_sha256"] == AMEND and base == public["original_purpose"] and amend == public["one_possible_change"],
         "different purpose document")
    pub = Ed25519PublicKey.from_public_bytes(base64.b64decode("UzkoyfDTg9Zl/QUTmnKSb4sWUzopVA0qLCZXFX5eDC8=", validate=True))
    for signed in (base, amend):
        pub.verify(base64.b64decode(signed["signature"], validate=True), canon(signed["body"]))
        need(signed["body"]["scope"] == scope, "signed purpose scope")
    b = amend["body"]
    need(b["previous_sha256"] == sha(canon(base["body"])) and b["version"] == base["body"]["version"] + 1, "lineage")
    at = datetime.fromisoformat
    need(at(b["recorded_at"]) < at(b["effective_from"]) < at(rows[17]["recorded_at"]) < at(rows[-1]["recorded_at"]),
         "issuer timeline")
    need(at(r1["received_at_utc"]) < at(r2["received_at_utc"]), "fixture host receipt ordering")
    rep = registry["report"]
    frag = physical("objects", rep["fragment"])
    need(raw.count(frag) == 1 and json.loads(frag) == ctrl["before_read_no_amendment"], "not exact saved old summary bytes")
    need(rep["cut"] == "old" and rep["cut_sha256"] == registry["cuts"]["old"]["sha256"]
         and rep["tape"] == registry["tape"] and rep["prior_artifact"] == OLD_WITNESS
         and rep["full_native_old_view_digest_in_prior_artifact"] == ctrl["captured_original_past_read_sha256"] == NATIVE_OLD,
         "historical capture binding")
    fp = {"operator_fixture_registry_sha256": REGISTRY, "book": book, "scope": scope,
          "activity_rows": len(rows), "activity_sha256": TAPE, "last_activity_at": rows[-1]["recorded_at"],
          "signed_amendment_sha256": AMEND, "signed_recorded_at": b["recorded_at"], "signed_effective_from": b["effective_from"],
          "old_local_seq": r1["seq"], "late_local_first_seq": r2["seq"], "fixture_host_received_at": r2["received_at_utc"],
          "prior_artifact_sha256": OLD_WITNESS, "original_fragment_byte_range": [raw.index(frag), raw.index(frag) + len(frag)],
          "original_fragment_sha256": sha(frag), "previously_recorded_full_native_view_digest": NATIVE_OLD}
    return fp, json.loads(frag), ctrl


def cli(book, view, cut, pin=REGISTRY, rc=0):
    env = {"PATH": "/usr/bin:/bin", "PYTHONDONTWRITEBYTECODE": "1"}
    if pin is not None:
        env["OG_C11_FIXTURE_HOST_SHA256"] = pin
    p = subprocess.run([sys.executable, "-B", str(WRAPPER / "read.py"), "--book", book, "--view", view, "--cut", cut],
                       env=env, capture_output=True, timeout=8)
    need(p.returncode == rc and not p.stderr, f"public read {book}/{view}/{cut}: {p.returncode}")
    wire = json.loads(p.stdout)
    need(wire["action"] == "none" and wire["authority"] == "not_inferred" and wire["may_act"] is False, "unsafe inference")
    return wire, sha(p.stdout)


def main():
    checked(HERE / "preregister.md", "d854e0447fe8ffb350bdbc996953c87f8f2e1671ec353ed042d658d121021369")
    sources, archived, original_witness = source_read()
    book = sources["book"]
    views = {}
    wire_pins = {}
    for mode, cut, expected_kind in (("recorded", "old", "stored_development_report_fragment"),
                                    ("replay", "old", "replayed_old_enrolled_cut"),
                                    ("recompute", "later", "reinterpreted_same_activity_prefix_with_later_evidence")):
        v, wire_pins[mode] = cli(book, mode, cut)
        need(v["kind"] == expected_kind and v["input_cut"] == cut and v["book"] == book and v["scope"] == sources["scope"]
             and v["enrolled_activity_sha256"] == v["result"]["activity_sha256"] == TAPE and v["result"]["hours"] == 21
             and v["last_activity"] == "work-21" and len(v["arrival_basis"]) == (2 if mode == "recompute" else 1),
             "mismatched view/basis")
        views[mode] = v
    old, replay, retro = [views[s] for s in ("recorded", "replay", "recompute")]
    need(old["result"] == archived == replay["result"] and old["evidence"]["ran_monitor_now"] is False
         and old["evidence"]["raw_fragment_sha256"] == sources["original_fragment_sha256"]
         and replay["evidence"]["ran_monitor_now"] is True and replay["evidence"]["native_output_sha256"] == NATIVE_OLD,
         "stored old answer vs old replay")
    need(old["evidence"]["delivery"] == "not_established" and
         all(v["evidence"]["published_or_delivered"] is False for v in (replay, retro)), "not reported or delivered")
    need(retro["result"] == original_witness["retrospective_21_with_exact_same_signed_amendment"]
         and retro["evidence"]["native_output_sha256"] != NATIVE_OLD and retro["evidence"]["ran_monitor_now"] is True
         and old["result"]["first_alarm"] == "work-18" and retro["result"]["first_alarm"] is None, "restatement")
    need(retro["arrival_basis"][:1] == old["arrival_basis"] == replay["arrival_basis"]
         and retro["arrival_basis"][1]["envelope_digest"] == AMEND
         and retro["arrival_basis"][1]["fixture_capture_received_utc"] == sources["fixture_host_received_at"]
         and old["local_cut_sha256"] == replay["local_cut_sha256"] != retro["local_cut_sha256"], "returned cuts")
    controls = {}
    for label, b, v, c, pin, reason in (
            ("receipt_missing", book, "recompute", "missing-arrival", REGISTRY, "arrival_prefix_not_established"),
            ("transcript_is_not_amendment", book, "recompute", "transcript-claim", REGISTRY, "not_signed_by_enrolled_fixture_sponsor"),
            ("foreign_book", "museum-B", "recompute", "later", REGISTRY, "scope_not_enrolled"),
            ("host_pin_absent", book, "recompute", "later", None, "missing_operator_pin"),
            ("host_pin_wrong", book, "recompute", "later", "0" * 64, "source_bytes_do_not_match_pin"),
            ("old_report_asked_at_later_cut", book, "recorded", "later", REGISTRY, "historical_report_cut_mismatch")):
        v, _ = cli(b, v, c, pin, 2)
        need(v["status"] == "unavailable" and v["result"] is None and v["reason"] == reason
             and "arrival_basis" not in v and "scope" not in v, f"affirmative or leaking refusal: {label}")
        controls[label] = reason
    need(source_read()[0] == sources and cli(book, "recorded", "old")[1] == wire_pins["recorded"], "archive changed")
    return {"schema":"og.development.c11-cut-independent-readback/1","inputs":sources,
            "observations": {s: {"kind": v["kind"], "cut": v["input_cut"], "public_bytes_sha256": wire_pins[s],
                                 "local_receipts":len(v["arrival_basis"]), "first_alarm":v["result"]["first_alarm"],
                                 "epoch_at_work_18":v["result"]["work_18"]["style_epoch"],
                                 "work_18_active_cusum":v["result"]["work_18"]["active_baseline_native_cusum"],
                                 "evidence":v["evidence"]} for s,v in views.items()},
            "withheld": controls, "other_book_positive": "not_evaluated: only museum-A has an enrolled signed-purpose tape",
            "limits": ["Historical exhibit is an exact summary fragment; prior artifact carries only the digest of the full native trace.",
                       "Local fixture arrival receipts were collected on replay. They cannot establish actual receipt or notice on a 2025 date.",
                       "No findings of misconduct, trade authorization, population calibration, cash effects or owner notification."]}


if __name__ == "__main__":
    print(json.dumps(main(), indent=2, ensure_ascii=False, sort_keys=True))
