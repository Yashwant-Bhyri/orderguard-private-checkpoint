"""Native scope result records the read path, not an assumed model; offline only."""
import concurrent.futures
import hashlib
import json
from pathlib import Path

import pytest

from orderguard_guard import decisions as D
from orderguard_guard.llm import ReplayMiss
from orderguard_review import advice
from orderguard_review.labelled_scope import MANDATE, SET
from orderguard_review.scope import scope_check
from review_helpers import Fake

REL = "516d64c7f53ace273618d3bf122d60a0.json"
PIN = "d72879ef8a5b453c6057cf6bfdc0f8708636791b69df8024fe0524d806fdd352"


@pytest.fixture(autouse=True)
def no_network(monkeypatch):
    def forbidden(*args, **kwargs):
        pytest.fail("offline-only origin test attempted provider access")
    monkeypatch.setattr(D, "_key", forbidden)
    monkeypatch.setattr(D.Decisions, "_live", forbidden)
    monkeypatch.setenv("OG_REVIEW_MODEL", "fixture/configured-only")


@pytest.fixture
def recording(tmp_path):
    b = (D.REPLAY / REL).read_bytes()
    assert hashlib.sha256(b).hexdigest() == PIN
    (tmp_path / REL).write_bytes(b)
    return json.loads(b)


def scope(d, suffix=""):
    _, _, intent, order = SET[0]
    return scope_check(MANDATE, order, intent + suffix, decisions=d)


@pytest.mark.parametrize("mode", ["replay", "record"])
def test_exact_archive_observed_on_single_read(mode, tmp_path, recording, monkeypatch):
    d = D.Decisions(mode=mode, replay_dir=tmp_path)
    original_read = Path.read_text
    reads = []
    def count(p, *args, **kw):
        reads.append(p)
        return original_read(p, *args, **kw)
    monkeypatch.setattr(Path, "read_text", count)
    result = scope(d)
    assert reads == [tmp_path / REL]
    source = result["advice"]["origin"]
    assert source == {"schema": "og.advice-origin/v1", "configured_model": "fixture/configured-only",
                      "route": "local_cache_read", "request_model": "typesafe/jev-1.14",
                      "cached_request_matches": True, "cached_declared_model": "typesafe/jev-1.14-20261014",
                      "cached_declared_provider": "TypeSafe", "live_model_inference_this_call": False,
                      "attested_served_revision": None}
    assert result["advice"]["model"] == source["configured_model"]


def test_identical_injected_answer_is_not_proven_live_or_cached(tmp_path, recording):
    saved = scope(D.Decisions(mode="replay", replay_dir=tmp_path))
    d = Fake(answers=recording["response"]["answers"])
    d.model, d.mode = "alleged/served", "replay"  # Caller-controlled metadata must not label the route.
    injected = scope(d)
    i = injected["advice"].pop("origin")
    saved["advice"].pop("origin")
    assert saved == injected
    assert i["route"] == "unverified_caller"
    assert i["request_model"] is i["live_model_inference_this_call"] is i["cached_declared_model"] is None


def test_missing_cache_and_injected_miss_keep_advice_identical(tmp_path):
    real = scope(D.Decisions(mode="replay", replay_dir=tmp_path))
    fake = scope(Fake(raises=ReplayMiss("simulated")))
    r = real["advice"].pop("origin")
    f = fake["advice"].pop("origin")
    assert real == fake and real["advice"]["error"] == "replay_miss" and real["suggested_action"] == "none"
    assert r["route"] == "local_replay_miss" and r["live_model_inference_this_call"] is False
    assert f["route"] == "unverified_caller" and f["live_model_inference_this_call"] is None


def test_legacy_cache_without_request_keeps_answer_not_declared_model(tmp_path, recording):
    # Read-only backwards compatibility: old-style response-only recording has no provenance binding.
    (tmp_path / REL).write_text(json.dumps({"response": recording["response"]}))
    result = scope(D.Decisions(mode="replay", replay_dir=tmp_path))
    origin = result["advice"]["origin"]
    assert result["advice"]["available"] and origin["route"] == "local_cache_read"
    assert origin["cached_request_matches"] is False and origin["cached_declared_model"] is None


def test_instance_override_remains_an_unverified_caller(tmp_path, recording, monkeypatch):
    d = D.Decisions(mode="replay", replay_dir=tmp_path)
    monkeypatch.setattr(d, "ask", lambda *_: recording["response"]["answers"])
    result = scope(d)
    assert result["advice"]["origin"]["route"] == "unverified_caller"


def test_per_request_state_on_a_shared_client_even_with_failure(tmp_path, recording):
    d = D.Decisions(mode="replay", replay_dir=tmp_path)
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
        results = list(pool.map(lambda s: scope(d, s)["advice"]["origin"], ["", "_miss"] * 8))
    assert [r["route"] for r in results] == ["local_cache_read", "local_replay_miss"] * 8
    assert all(r["cached_declared_model"] is None for r in results[1::2])
    assert len({id(r) for r in results}) == len(results)


def test_advice_uses_one_configuration_snapshot(monkeypatch, recording):
    def answer(*args):
        monkeypatch.setenv("OG_REVIEW_MODEL", "different/later")
        return recording["response"]["answers"]
    r = scope(Fake(answers=answer))
    assert r["advice"]["model"] == r["advice"]["origin"]["configured_model"] == "fixture/configured-only"
    assert advice.model_name() == "different/later"


def test_mocked_live_method_does_not_imply_provider_inference(tmp_path, recording, monkeypatch):
    d = D.Decisions(mode="live", replay_dir=tmp_path)
    monkeypatch.setattr(d, "_live", lambda body: recording["response"])
    result = scope(d)
    origin = result["advice"]["origin"]
    assert origin["route"] == "native_live_method_returned"
    assert origin["live_model_inference_this_call"] is origin["attested_served_revision"] is None
    assert origin["cached_declared_provider"] is None
