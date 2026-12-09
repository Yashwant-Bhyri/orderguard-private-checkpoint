"""Development-set accounting through the real scope check, CLI and models report, without any provider."""
import hashlib
import importlib.util
import json
from pathlib import Path

import pytest

from orderguard_guard.decisions import Decisions, REPLAY
from orderguard_review import cli, evaluate
from orderguard_review.scope_report import readback

ROOT = Path(__file__).resolve().parents[3]
REL = "516d64c7f53ace273618d3bf122d60a0.json"  # Original public c01 recording, not a newly labelled example.
SPEC = importlib.util.spec_from_file_location("scope_models_builder", ROOT / "scripts/build_site_data.py")
BUILDER = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(BUILDER)


@pytest.fixture(autouse=True)
def offline(monkeypatch):
    def forbidden(*_):
        pytest.fail("scope report test tried to reach a provider")
    monkeypatch.setattr(Decisions, "_live", forbidden)
    monkeypatch.setenv("OG_REVIEW_MODEL", "dev/config-label")


def models_decision(report):
    class Reader(BUILDER.Reader):
        def json(self, rel):
            return report if rel == "results/review/scope.json" else super().json(rel)
    return BUILDER.models(Reader())["decision"]


def test_missing_class_through_the_evaluator_local_cli_and_models(monkeypatch, tmp_path, capsys):
    # A deterministic availability failure, intentionally not a model benchmark.
    class Scripted:
        calls = 0
        def ask(self, *_):
            self.calls += 1
            if self.calls <= 12:
                raise ValueError("unavailable")
            return {"match": {"noul": 0.01}}
    double = Scripted()
    monkeypatch.setattr(evaluate, "Decisions", lambda model: double)
    out = tmp_path / "partial.json"
    assert cli.main(["scope", "--out", str(out)]) == 0
    capsys.readouterr()
    data = json.loads(out.read_text())
    assert data["coverage"]["matching"] == {"submitted": 12, "scored": 0, "no_advice": 12,
                    "correct": 0, "incorrect": 0, "holds": 0, "warnings_or_holds": 0}
    assert data["coverage"]["overall"]["correct"] == 12 and data["accuracy"] == 1
    assert data["coverage"]["mismatching"]["holds"] == 12
    assert data["auc"] is data["hold_rate_on_matching"] is data["warn_or_hold_rate_on_matching"] is None
    assert cli.main(["scope-report", str(out)]) == 0 and double.calls == 24
    text = capsys.readouterr().out.strip()
    assert "12/24 submitted cases scored" in text and "Correct among scored: 12/12" in text
    assert "Hold recommendations on matching: not measured (0/12" in text and "AUC: not measured" in text
    assert "unverified_caller (24 calls; live inference: unverified)" in text
    view = models_decision(data)
    assert view["scope_readback"]["text"] == text
    assert (view["scope_false"]["text"], view["scope_held"]["text"], view["scope_auc"]["text"]) == ("Not measured","100%","Not measured")
    # Pre-v2 reports encoded no opportunity as a scalar zero. A formatter must not resurrect it.
    old = {k: v for k, v in data.items() if k not in ("schema", "coverage", "observed_routes")}
    old["hold_rate_on_matching"] = 0.0
    fact = models_decision(old)["scope_false"]
    assert fact["value"] is None and fact["ptr"] == "/rows"
    assert "not recorded" in models_decision(old)["scope_readback"]["text"]


def test_all_missing_and_one_recorded_zero_are_different(tmp_path):
    d = Decisions(mode="replay", replay_dir=tmp_path)
    missing = evaluate.evaluate_scope(d, workers=3)
    assert missing["accuracy"] is missing["auc"] is None
    assert "Correct among scored: not measured" in "\n".join(readback(missing))
    assert models_decision(missing)["scope_false"]["value"] is None
    data = (REPLAY / REL).read_bytes()
    assert hashlib.sha256(data).hexdigest() == "d72879ef8a5b453c6057cf6bfdc0f8708636791b69df8024fe0524d806fdd352"
    (tmp_path / REL).write_bytes(data)
    one = evaluate.evaluate_scope(d, workers=4)
    assert one["coverage"]["matching"]["scored"] == 1 and one["hold_rate_on_matching"] == 0
    assert one["coverage"]["mismatching"]["scored"] == 0 and one["hold_rate_on_mismatching"] is None
    assert {r["route"]: r["calls"] for r in one["observed_routes"]} == {"local_cache_read": 1, "local_replay_miss": 23}
    assert all(r["live_inference_this_call"] is False and r["request_model"] != r["configured_model"] for r in one["observed_routes"])
    view = models_decision(one)
    assert view["scope_false"]["text"] == "0%" and "Hold recommendations on matching: 0/1 scored cases" in view["scope_readback"]["text"]
    assert view["scope_held"]["value"] is None and view["scope_auc"]["value"] is None


def test_archived_evidence_is_read_only_and_old_site_values_survive():
    archive = ROOT / "results/review/scope.json"
    data = json.loads(archive.read_text())
    assert hashlib.sha256(archive.read_bytes()).hexdigest() == "ea553232633d878684aec37139c07ef05302d0702687ec1e6d732b7eef31f8c4"
    archived_models = json.loads((ROOT / "site/data.json").read_text())["models"]["decision"]
    assert models_decision(data) == archived_models
    text = "\n".join(readback(data))
    assert "23/24" in text and "11/12" in text and "0/12" in text and "not recorded" in text


def test_inconsistent_coverage_is_refused(tmp_path, capsys):
    report = evaluate.evaluate_scope(Decisions(mode="replay", replay_dir=tmp_path))
    report["coverage"]["matching"]["scored"] = 12
    p = tmp_path / "bad.json"
    p.write_text(json.dumps(report))
    assert cli.main(["scope-report", str(p)]) == 2 and "does not match rows" in capsys.readouterr().err
