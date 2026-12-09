"""First-party historical read with a deliberately closed, operator-enrolled synthetic export."""
import hashlib
import json
import os
from pathlib import Path
import socket
import sqlite3
import subprocess
import sys

import pytest
from orderguard_memory.store import Memory
from orderguard_trade import historical_read as h

SEEN = "2026-03-02T00:00:00Z"
BOOK = "synthetic/tenant/book"
QUERY = dict(scope=BOOK, known_through=4, seen_through=SEEN, query="reserve covenant")


@pytest.fixture
def configured(tmp_path, monkeypatch):
    # Fictional **operator**, distinct from the query. The runtime has no functions to author approvals.
    def nonet(*_, **__):
        raise AssertionError("no network")
    monkeypatch.setattr(socket.socket, "connect", nonet)
    monkeypatch.setattr(socket, "getaddrinfo", nonet)
    db = sqlite3.connect(":memory:")
    mem = Memory(db=db)
    for id, kind, seen, body in [
        ("a-note", "owner", SEEN, "Visible owner note."),
        ("a-late", "owner", "2026-03-03T00:00:00Z", "Future-dated owner words."),
        ("foreign", "owner", SEEN, "Unrelated book words."),
        ("source", "memo", SEEN, "The reserve covenant is citable here."),
        ("added-later", "owner", "2026-02-27T00:00:00Z", "Late backfill words.")]:
        mem.add(id, seen, kind, "fictional", "paper", body)
    labels = {"a-note":BOOK, "a-late":BOOK, "source":BOOK, "foreign":"different-book"}
    head = db.execute("SELECT hash FROM log WHERE n=4").fetchone()[0]
    pin = dict(scope=BOOK, through_n=4, through_hash=head, as_of=SEEN, membership=labels)
    image = db.serialize(); db.close()
    source = tmp_path / "export.sqlite"; source.write_bytes(image)
    monkeypatch.setenv("OG_HISTORY_CLOSED_EXPORT", str(source))
    monkeypatch.setenv("OG_HISTORY_EXPORT_SHA256", hashlib.sha256(image).hexdigest())
    def configure(body):
        data = json.dumps(body).encode()
        p = tmp_path / "operator.json"; p.write_bytes(data)
        monkeypatch.setenv("OG_HISTORY_POLICY_FILE", str(p))
        monkeypatch.setenv("OG_HISTORY_POLICY_SHA256", hashlib.sha256(data).hexdigest())
    configure(pin)
    return pin, configure, source


def test_real_look_preamble_search_and_direct_open_share_the_operator_cut(configured):
    got = h.historical_read(**QUERY)
    assert got["status"] == "reported_evidence" and [x["id"] for x in got["items"]] == ["source"]
    assert got["owner_context"] == ["2026-03-02 00:00: Visible owner note."]
    assert len(got["rendered_prompt_sha256"]) == 64 and not got["model_ran"] and not got["may_act"]
    for id in ("foreign","a-late","added-later","absent"):
        got = h.historical_read(**{**QUERY,"query":None,"open_id":id})
        assert got["items"] == [] and got["status"] == "no_matching_visible_evidence" and not got["may_act"]
        assert "backfill words." not in json.dumps(got)


@pytest.mark.parametrize("change", [{"scope":"different-book"}, {"known_through":3}, {"known_through":5},
                                    {"seen_through":"2026-02-28T00:00:00Z"}, {"seen_through":"2026-03-03T00:00:00Z"}])
def test_wrong_scope_or_either_cut_refused_before_any_render(configured, change, monkeypatch):
    monkeypatch.setattr(h.Look, "check", lambda *args: pytest.fail("must refuse before Look/preamble"))
    with pytest.raises(h.Unavailable, match="scope_or_cut_not_enrolled"):
        h.historical_read(**{**QUERY,**change})


def test_incorrect_issuer_frontier_and_incomplete_membership_are_not_silently_repaired(configured):
    pin, configure, _ = configured
    configure({**pin, "through_hash":"b"*64})
    with pytest.raises(h.Unavailable, match="acknowledged_prefix_mismatch"):
        h.historical_read(**QUERY)
    configure({**pin, "membership": {k:v for k,v in pin["membership"].items() if k != "foreign"}})
    with pytest.raises(h.Unavailable, match="incomplete_membership"):
        h.historical_read(**QUERY)


def test_packaged_cli_refuses_missing_trust_even_if_an_export_path_is_known(configured, tmp_path):
    env = {k:v for k,v in os.environ.items() if k != "OG_HISTORY_POLICY_SHA256"}
    env["PYTHONPATH"] = str(Path(h.__file__).resolve().parents[1])
    p = subprocess.run([sys.executable, "-B", "-m", "orderguard_trade.historical_read", "--scope", BOOK,
                        "--known-through","4","--seen-through",SEEN,"--query","reserve"], cwd=tmp_path,
                       env=env, capture_output=True, check=False)
    got = json.loads(p.stdout)
    assert p.returncode == 2 and got["reason"] == "independent_operator_enrollment_required"
    assert got["items"] == got["owner_context"] == [] and not got["may_act"]


def test_export_change_and_sidecar_refused(configured, monkeypatch):
    _, _, source = configured
    monkeypatch.setenv("OG_HISTORY_EXPORT_SHA256","0"*64)
    with pytest.raises(h.Unavailable, match="operator_digest_mismatch"):
        h.historical_read(**QUERY)
    Path(str(source)+"-wal").write_bytes(b"incomplete")
    with pytest.raises(h.Unavailable, match="standalone_export_required"):
        h.historical_read(**QUERY)
