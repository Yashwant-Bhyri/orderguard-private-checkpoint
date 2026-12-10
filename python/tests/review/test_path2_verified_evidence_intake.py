"""Verify real handoff/receiver pipelines against pinned public fiction only."""
from copy import deepcopy
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys

import pytest

ROOT = Path(__file__).resolve().parents[3]
DIR = ROOT / "research/system_one/path2_slice/long_coverage"
HANDOFF, INTAKE = "review_handoff.py", "receive_evidence.py"
BROAD, NARROW = "broad", "reported-scorecard-scope"
SCOPE, CUT = "mina-incident-review", "2026-11-23T12:00:00Z"
SHARED_CAP = 4127


def _canonical(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")


def _offer(route, budget=SHARED_CAP, directory=DIR):
    return subprocess.check_output([sys.executable, str(directory / HANDOFF), "--route", route, "--budget-bytes", str(budget)],
                                   cwd=ROOT)


def _receive(raw, *, route=BROAD, scope=SCOPE, cut=CUT, budget=SHARED_CAP, directory=DIR, extra=()):
    return subprocess.run([
        sys.executable, str(directory / INTAKE), "--expect-route", route, "--expect-scope", scope,
        "--expect-known-cut", cut, "--budget-bytes", str(budget), *extra,
    ], input=raw, cwd=ROOT, capture_output=True, check=False)


def _reject(process, reason=None):
    assert process.returncode == 2 and not process.stdout
    assert process.stderr.startswith(b"receive-evidence:")
    if reason:
        assert reason.encode() in process.stderr
    assert b"162d76e5" not in process.stderr and b'd9e54654' not in process.stderr


def _verify_packet(raw, received, route):
    offer = json.loads(raw)
    assert received.returncode == 0 and not received.stderr
    verified = json.loads(received.stdout)
    assert set(verified) == {"packet", "receipt"}
    assert verified["packet"] == offer["packet"]
    packet_bytes = _canonical(offer["packet"])
    assert packet_bytes in received.stdout
    assert received.stdout == _canonical(verified) + b"\n"
    receipt = verified["receipt"]
    assert receipt["route"] == route and receipt["scope"] == SCOPE and receipt["knowledge_cut"] == CUT
    assert receipt["canonical_packet_bytes"] == len(packet_bytes)
    assert receipt["packet_sha256"] == hashlib.sha256(packet_bytes).hexdigest() == offer["packet_sha256"]
    assert receipt["budget_bytes"] == offer["capacity"]["budget_bytes"]
    assert receipt["status"] == "verified_pinned_evidence_only"
    assert receipt["read_only"] is True and receipt["grants_authority"] is False and receipt["new_effect"] is False
    return verified


def _rehash(offer):
    raw = _canonical(offer["packet"])
    offer["packet_sha256"] = hashlib.sha256(raw).hexdigest()
    offer["capacity"]["published_packet_bytes"] = len(raw)
    offer["capacity"]["required_packet_bytes"] = len(raw)
    return _canonical(offer)


def _stage(tmp_path):
    for name in (HANDOFF, INTAKE, "compile_review.py"):
        shutil.copyfile(DIR / name, tmp_path / name)
    shutil.copytree(DIR / "fixture", tmp_path / "fixture")
    return tmp_path


@pytest.mark.parametrize(("route", "expected"), [
    (BROAD, ["P01", "P02", "P03", "P04", "P05", "P06", "P07"]), (NARROW, ["P04", "P06"]),
])
def test_valid_actual_routes_keep_exact_packet_and_source_fields_at_shared_cap(route, expected):
    raw = _offer(route)
    assert json.loads(raw)["capacity"]["budget_bytes"] == SHARED_CAP
    received = _receive(raw, route=route)
    out = _verify_packet(raw, received, route)
    assert [row["id"] for row in out["packet"]["evidence"]] == expected
    assert all("source" in row for row in out["packet"]["evidence"])
    assert set(out["packet"]) == {"case_id", "scope", "as_of", "as_of_clock", "question", "evidence"}
    if route == NARROW:
        assert out["receipt"]["broad_question_status"] == "not_evaluated_by_this_route"
        assert out["receipt"]["scope_note"] == json.loads(raw)["scope_note"]
        assert b'"P05"' not in received.stdout
    else:
        assert "broad_question_status" not in out["receipt"]


@pytest.mark.parametrize(("source_route", "expected_route"), [(NARROW, BROAD), (BROAD, NARROW)])
def test_valid_other_route_at_same_real_scope_cut_and_cap_cannot_substitute(source_route, expected_route):
    raw = _offer(source_route)
    offer = json.loads(raw)
    assert offer["packet"]["scope"] == SCOPE and offer["packet"]["as_of"] == CUT
    assert offer["capacity"]["budget_bytes"] == SHARED_CAP
    _reject(_receive(raw, route=expected_route), "expected route")


def test_broad_shaped_narrow_with_recomputed_hash_still_fails_pinned_closure():
    narrow = json.loads(_offer(NARROW))
    genuine_broad = json.loads(_offer(BROAD))
    forged = deepcopy(genuine_broad)
    forged["packet"]["evidence"] = narrow["packet"]["evidence"]
    # Every non-evidence shape/field and the expected selectors are broad, but
    # a valid SHA-256 of the reduced evidence is not proof of the broad closure.
    assert forged["route"] == BROAD and forged["packet"]["case_id"] == genuine_broad["packet"]["case_id"]
    assert forged["packet"]["scope"] == SCOPE and forged["packet"]["as_of"] == CUT
    assert forged["capacity"]["budget_bytes"] == SHARED_CAP
    _reject(_receive(_rehash(forged)), "independently resolved pinned evidence")


def test_dropping_late_p07_and_rehashing_does_not_restore_broad_proof():
    forged = json.loads(_offer(BROAD))
    removed = forged["packet"]["evidence"].pop()
    assert removed["id"] == "P07"
    _reject(_receive(_rehash(forged)), "independently resolved pinned evidence")


@pytest.mark.parametrize("change", ["literal", "path", "no_source", "advice", "source_root", "effect", "digest"])
def test_content_metadata_or_untrusted_advice_cannot_pass_self_reported_proof(change):
    offer = json.loads(_offer(BROAD))
    first = offer["packet"]["evidence"][0]
    if change == "literal":
        first["text"] += " fabricated"
    elif change == "path":
        first["source"]["path"] = "/private-marker"
    elif change == "no_source":
        first.pop("source")
    elif change == "advice":
        offer["advice"] = "invented model answer"
    elif change == "source_root":
        offer["source_root"] = "/private-marker"
    elif change == "effect":
        offer["new_effect"] = True
    elif change == "digest":
        offer["packet_sha256"] = "0" * 64
    process = _receive(_canonical(offer) if change == "digest" else _rehash(offer))
    _reject(process)
    assert b"private-marker" not in process.stderr


def test_equivalent_offset_is_accepted_without_rewriting_source_clock():
    raw = _offer(NARROW)
    verified = _verify_packet(raw, _receive(raw, route=NARROW, cut="2026-11-23T20:00:00+08:00"), NARROW)
    assert verified["packet"]["as_of"] == verified["receipt"]["knowledge_cut"] == CUT


@pytest.mark.parametrize(("kwargs", "reason"), [
    ({"scope": "stranger-scope"}, "expected scope"),
    ({"cut": "2026-11-23T20:00:00.000001+08:00"}, "expected knowledge cut"),
    ({"cut": "2026-11-23T12:00:00"}, "independent evidence knowledge cut"),
    ({"budget": 4126}, "expected canonical byte cap"),
    ({"budget": 4128}, "independent byte request"),
])
def test_scope_cut_and_cap_must_be_independent_and_exact(kwargs, reason):
    _reject(_receive(_offer(BROAD), **kwargs), reason)


@pytest.mark.parametrize(("route", "cap"), [(BROAD, 4200), (NARROW, SHARED_CAP)])
def test_rehashed_equivalent_clock_spelling_on_offer_is_not_original_pinned_bytes(route, cap):
    offer = json.loads(_offer(route, cap))
    offer["packet"]["as_of"] = "2026-11-23T20:00:00+08:00"
    raw = _rehash(offer)
    assert offer["capacity"]["published_packet_bytes"] < cap
    _reject(_receive(raw, route=route, budget=cap), "independently resolved pinned evidence")


@pytest.mark.parametrize("raw", [b"", b"{}", b'{"route":"broad","route":"reported-scorecard-scope"}',
                                 b'{"packet":NaN}', b"x" * (64 * 1024 + 1)])
def test_empty_invalid_duplicate_or_overlong_wire_never_emits_partial_output(raw):
    _reject(_receive(raw))


def test_blocked_unavailable_or_stale_pinned_route_cannot_route_around_missing_data(tmp_path):
    blocked = _offer(BROAD, 2000)
    _reject(_receive(blocked, budget=2000), "no complete evidence packet")
    directory = _stage(tmp_path)
    offer = _offer(BROAD, directory=directory)
    (directory / "fixture/chapter-c.txt").unlink()
    unavailable = _offer(BROAD, directory=directory)
    _reject(_receive(unavailable, directory=directory), "no complete evidence packet")
    _reject(_receive(offer, directory=directory), "pinned selection unavailable")
    narrow = _offer(NARROW, directory=directory)
    _reject(_receive(narrow, directory=directory), "expected route")
    _verify_packet(narrow, _receive(narrow, route=NARROW, directory=directory), NARROW)


def test_route_repins_never_consult_either_wrong_route_manifest(tmp_path):
    directory = _stage(tmp_path)
    broad = _offer(BROAD, directory=directory)
    narrow = _offer(NARROW, directory=directory)
    narrow_manifest = directory / "fixture/case-reported-scorecard-scope.json"
    prior_narrow = narrow_manifest.read_bytes()
    narrow_manifest.unlink()
    _verify_packet(broad, _receive(broad, directory=directory), BROAD)
    narrow_manifest.write_bytes(prior_narrow)
    (directory / "fixture/case-027.json").unlink()
    _verify_packet(narrow, _receive(narrow, route=NARROW, directory=directory), NARROW)


def test_all_four_expected_selectors_required_and_caller_source_roots_unsupported():
    args = ["--expect-route", BROAD, "--expect-scope", SCOPE,
            "--expect-known-cut", CUT, "--budget-bytes", str(SHARED_CAP)]
    for index in range(0, len(args), 2):
        result = subprocess.run([sys.executable, str(DIR / INTAKE), *(args[:index] + args[index+2:])],
                                input=_offer(BROAD), capture_output=True, check=False, cwd=ROOT)
        _reject(result)
    _reject(_receive(_offer(BROAD), extra=("--source-root", "private-marker")))
