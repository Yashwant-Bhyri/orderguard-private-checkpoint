import hashlib
import hmac
import json
import re
import sqlite3

import pytest

from orderguard_memory import Memory
from orderguard_memory.locator import SourceSpan
from orderguard_trade.look import Look

from experiment import Baseline, PrefixIndex, Record, TemporalStore, hybrid_search


QUESTIONS = {
    "conflict": "What is the loss fraction for ORCHID-7?",
    "graph": "When does ORCHID-7 clearance lapse?",
    "temporal": "What loss fraction was effective on 2026-02-03, as known by 2026-02-06?",
}
FACT_TABLE = {
    "op": "add_table", "table": "facts", "about": "synthetic paper-account facts",
    "key": ["entity", "metric"],
    "columns": [
        {"name": "entity", "type": "text"},
        {"name": "metric", "type": "text"},
        {"name": "value", "type": "number"},
        {"name": "effective_at", "type": "date"},
    ],
}


def time_records():
    return [
        Record("fact-old", "2026-02-01T09:00:00Z", "filing", "synthetic issuer",
               "PAPER-CREST loss", "PAPER-CREST loss_fraction (loss fraction) is 0.4%; source published 2026-02-01T08:00:00Z; effective 2026-02-01.",
               entity="PAPER-CREST", fact="loss_fraction", value=0.4,
               effective_at="2026-02-01T00:00:00Z", source_published_at="2026-02-01T08:00:00Z"),
        Record("fact-late-correction", "2026-02-05T09:00:00Z", "filing", "synthetic issuer",
               "PAPER-CREST correction", "PAPER-CREST loss_fraction (loss fraction) is 0.9%; source published 2026-02-04T08:00:00Z; effective 2026-02-01; correcting fact-old.",
               entity="PAPER-CREST", fact="loss_fraction", value=0.9,
               effective_at="2026-02-01T00:00:00Z", supersedes="fact-old",
               source_published_at="2026-02-04T08:00:00Z"),
        Record("fact-future-effective", "2026-02-10T09:00:00Z", "filing", "synthetic issuer",
               "PAPER-CREST future update", "PAPER-CREST loss_fraction (loss fraction) is 1.1%; source published 2026-02-07T08:00:00Z; effective 2026-02-10.",
               entity="PAPER-CREST", fact="loss_fraction", value=1.1,
               effective_at="2026-02-10T00:00:00Z", source_published_at="2026-02-07T08:00:00Z"),
    ]


def add_baseline_fact(mem, record):
    mem.add(record.id, record.recorded_at, record.kind, record.origin, record.title, record.body)
    value = float(record.value)
    quote_value = f"{value:.1f}%"
    mem.file(record.id, "facts", {
        "entity": {"value": record.entity, "quote": record.entity},
        "metric": {"value": "loss_fraction", "quote": "loss_fraction"},
        "value": {"value": value, "quote": quote_value},
        "effective_at": {"value": record.effective_at[:10], "quote": f"effective {record.effective_at[:10]}"},
    })


def baseline_effective_as_known(mem, known_at, effective_at):
    sql = (
        "SELECT value FROM facts_history WHERE entity='PAPER-CREST' "
        "AND metric='loss_fraction' AND effective_at<='" + effective_at + "' "
        "ORDER BY effective_at DESC, known_from DESC LIMIT 1"
    )
    got = mem.query(sql, as_of=known_at)
    return got.get("rows", [[None]])[0][0] if got.get("rows") else None


def test_unicode_span_pins_a_duplicate_occurrence_and_revision():
    body = "é is pending; the later é is rejected."
    second = body.rfind("é")
    start = len(body[:second].encode("utf-8"))
    end = start + len("é".encode("utf-8"))
    record = Record("unicode-1", "2026-03-01T00:00:00Z", "filing", "synthetic",
                    "Repeated word", body, span=(start, end))
    event = TemporalStore()
    event.append(record)
    source_id, field, revision, got_start, got_end = event.db.execute(
        "SELECT event_id,field,revision_sha256,start_byte,end_byte FROM source_spans"
    ).fetchone()
    locator = SourceSpan(source_id, field, revision, got_start, got_end)
    assert locator.resolve(source_id, field, body) == "é"
    assert got_start == start and got_end == end
    with pytest.raises(ValueError):
        locator.resolve(source_id, field, body + " changed")

    graph = TemporalStore(graph_enabled=True)
    graph.append(record)
    graph_span = SourceSpan(*graph.db.execute(
        "SELECT event_id,field,revision_sha256,start_byte,end_byte FROM source_spans"
    ).fetchone())
    assert graph_span.resolve(record.id, "body", body) == "é"
    assert graph_span.start_byte == start and graph_span.end_byte == end

    baseline = Baseline()
    baseline.append(record)
    # Baseline keeps source text, but its quote API does not identify an occurrence.
    assert not baseline.mem.db.execute(
        "SELECT 1 FROM sqlite_master WHERE name='source_spans'"
    ).fetchone()
    assert body.encode("utf-8").find("é".encode("utf-8")) != start
    baseline.close()
    event.close()
    graph.close()


def test_effective_time_and_learned_time_are_separate_and_replayable():
    records = time_records()
    baseline = Memory()
    baseline.apply([FACT_TABLE])
    typed = TemporalStore()
    graph = TemporalStore(graph_enabled=True)
    for record in records:
        add_baseline_fact(baseline, record)
        typed.append(record)
        graph.append(record)

    known_before_correction = "2026-02-03T23:59:59Z"
    known_after_correction = "2026-02-06T00:00:00Z"
    effective_day = "2026-02-03"
    assert baseline_effective_as_known(baseline, known_before_correction, effective_day) == 0.4
    assert baseline_effective_as_known(baseline, known_after_correction, effective_day) == 0.9
    assert typed.fact_as_known("PAPER-ACCOUNT-01", "PAPER-CREST", "loss_fraction",
                               known_before_correction, "2026-02-03T23:59:59Z") == ("0.4", "supported")
    assert typed.fact_as_known("PAPER-ACCOUNT-01", "PAPER-CREST", "loss_fraction",
                               known_after_correction, "2026-02-03T23:59:59Z") == ("0.9", "supported")
    assert graph.fact_as_known("PAPER-ACCOUNT-01", "PAPER-CREST", "loss_fraction",
                               known_before_correction, "2026-02-03T23:59:59Z") == ("0.4", "supported")
    assert graph.fact_as_known("PAPER-ACCOUNT-01", "PAPER-CREST", "loss_fraction",
                               known_after_correction, "2026-02-03T23:59:59Z") == ("0.9", "supported")
    assert typed.fact_as_known("PAPER-ACCOUNT-01", "PAPER-CREST", "loss_fraction",
                               "2026-02-09T23:59:59Z", "2026-02-12T00:00:00Z") == ("0.9", "supported")
    assert typed.fact_as_known("PAPER-ACCOUNT-01", "PAPER-CREST", "loss_fraction",
                               "2026-02-11T00:00:00Z", "2026-02-12T00:00:00Z") == ("1.1", "supported")
    assert baseline_effective_as_known(baseline, "2026-02-09T23:59:59Z", "2026-02-12") == 0.9
    assert baseline_effective_as_known(baseline, "2026-02-11T00:00:00Z", "2026-02-12") == 1.1
    clocks = typed.db.execute(
        "SELECT source_published_at,recorded_at,effective_at FROM events WHERE id='fact-late-correction'"
    ).fetchone()
    assert clocks == ("2026-02-04T08:00:00Z", "2026-02-05T09:00:00Z", "2026-02-01T00:00:00Z")
    before = typed.fact_as_known("PAPER-ACCOUNT-01", "PAPER-CREST", "loss_fraction",
                                 known_before_correction, "2026-02-03T23:59:59Z")
    typed.rebuild()
    assert typed.fact_as_known("PAPER-ACCOUNT-01", "PAPER-CREST", "loss_fraction",
                                known_before_correction, "2026-02-03T23:59:59Z") == before
    graph.rebuild()
    assert graph.fact_as_known("PAPER-ACCOUNT-01", "PAPER-CREST", "loss_fraction",
                               known_after_correction, "2026-02-03T23:59:59Z") == ("0.9", "supported")
    assert typed.verify()
    baseline.db.close()
    typed.close()
    graph.close()


def test_unresolved_conflict_abstains_under_one_shared_reader():
    records = [
        Record("filing-a", "2026-04-01T00:00:00Z", "filing", "synthetic issuer", "A",
               "ORCHID-7 loss fraction is 0.4%.", entity="ORCHID-7", fact="loss_fraction", value=0.4,
               effective_at="2026-04-01T00:00:00Z"),
        Record("filing-b", "2026-04-02T00:00:00Z", "filing", "synthetic issuer", "B",
               "ORCHID-7 loss fraction is 0.9%.", entity="ORCHID-7", fact="loss_fraction", value=0.9,
               effective_at="2026-04-01T00:00:00Z"),
        Record("rumor", "2026-04-03T00:00:00Z", "news", "synthetic rumor", "Noise",
               "ORCHID-7 loss fraction is 99%.", entity="ORCHID-7", fact="loss_fraction", value=99,
               effective_at="2026-04-01T00:00:00Z"),
    ]
    baseline = Baseline()
    typed = TemporalStore()
    graph = TemporalStore(graph_enabled=True)
    for record in records:
        baseline.append(record)
        typed.append(record)
        graph.append(record)
    prefix = PrefixIndex.from_events(graph, "2026-04-04T00:00:00Z")
    arms = [
        baseline.search(QUESTIONS["conflict"], 8, "2026-04-04T00:00:00Z"),
        typed.search_full(QUESTIONS["conflict"], 8, "2026-04-04T00:00:00Z"),
        hybrid_search(graph, prefix, QUESTIONS["conflict"], 8, "2026-04-04T00:00:00Z"),
    ]

    def fixed_reader(items):
        values = set()
        for item in items:
            if item["kind"] != "filing":
                continue
            match = re.search(r"loss fraction is ([0-9.]+)%", item["body"])
            if match:
                values.add(float(match.group(1)))
        if not values:
            return None, "abstain_unsupported"
        if len(values) > 1:
            return None, "abstain_conflict"
        return next(iter(values)), "supported"

    assert [fixed_reader(items) for items in arms] == [
        (None, "abstain_conflict"), (None, "abstain_conflict"), (None, "abstain_conflict")
    ]
    # The typed projection must not resolve independent contradictory evidence by arrival order.
    assert typed.fact_as_known("PAPER-ACCOUNT-01", "ORCHID-7", "loss_fraction",
                               "2026-04-04T00:00:00Z", "2026-04-04T00:00:00Z") == (None, "conflict")
    prefix.close()
    baseline.close()
    typed.close()
    graph.close()


def test_future_only_documents_change_filtered_rank_but_not_prefix_rank():
    initial = [
        Record("base-0", "2026-01-01", "paper", "synthetic", "same", "alpha token"),
        Record("base-1", "2026-01-01", "paper", "synthetic", "same", "beta token"),
        Record("base-2", "2026-01-01", "paper", "synthetic", "same", "beta token"),
        Record("base-3", "2026-01-01", "paper", "synthetic", "same", "neutral token"),
    ]
    future = [Record(f"future-{i}", "2027-01-01", "paper", "synthetic", "same", "alpha token") for i in range(20)]
    baseline = Baseline()
    typed = TemporalStore()
    graph = TemporalStore(graph_enabled=True)
    for row in initial:
        baseline.append(row)
        typed.append(row)
        graph.append(row)
    before = [row["id"] for row in baseline.search("alpha beta", 4, "2026-01-02")]
    before_typed = [row["id"] for row in typed.search_full("alpha beta", 4, "2026-01-02")]
    for row in future:
        baseline.append(row)
        typed.append(row)
        graph.append(row)
    after = [row["id"] for row in baseline.search("alpha beta", 4, "2026-01-02")]
    after_typed = [row["id"] for row in typed.search_full("alpha beta", 4, "2026-01-02")]
    after_graph = [row["id"] for row in graph.search_full("alpha beta", 4, "2026-01-02")]
    prefix = PrefixIndex.from_events(graph, "2026-01-02")
    golden = [row["id"] for row in prefix.search("alpha beta", 4)]
    assert before[:1] == ["base-0"] and after[-1:] == ["base-0"]
    assert before_typed[:1] == ["base-0"] and after_typed[-1:] == ["base-0"]
    assert after_graph[-1:] == ["base-0"]
    assert golden == before == before_typed
    prefix.close()
    baseline.close()
    typed.close()
    graph.close()


def test_graph_expansion_finds_a_two_hop_source_under_the_same_evidence_budget():
    records = [
        Record("edge-1", "2026-05-01T00:00:00Z", "filing", "synthetic issuer", "Module",
               "ORCHID-7 contains module KX-9.", relations=(("ORCHID-7", "uses", "KX-9"),)),
        Record("edge-2", "2026-05-01T00:00:01Z", "filing", "synthetic maker", "Maker",
               "KX-9 is manufactured by KITE-2.", relations=(("KX-9", "manufactured_by", "KITE-2"),)),
        Record("edge-3", "2026-05-01T00:00:02Z", "filing", "synthetic certifier", "Certificate",
               "KITE-2 certificate expiry is 2026-08-31.", relations=(("KITE-2", "certificate_expiry", "2026-08-31"),)),
    ]
    baseline = Baseline()
    typed = TemporalStore()
    graph = TemporalStore(graph_enabled=True)
    for record in records:
        baseline.append(record)
        typed.append(record)
        graph.append(record)
    cutoff = "2026-06-01T00:00:00Z"
    prefix = PrefixIndex.from_events(graph, cutoff)
    lexical = baseline.search(QUESTIONS["graph"], 3, cutoff)
    typed_lexical = typed.search_full(QUESTIONS["graph"], 3, cutoff)
    hybrid = hybrid_search(graph, prefix, QUESTIONS["graph"], 3, cutoff)

    def fixed_reader(items):
        ids = {item["id"] for item in items}
        date = next((m.group(1) for item in items if (m := re.search(r"(20\d\d-\d\d-\d\d)", item["body"]))), None)
        return date if ids == {"edge-1", "edge-2", "edge-3"} and date else None

    # Same three-document/evidence budget. Curated edges are an oracle upper bound.
    assert len(lexical) <= 3 and len(typed_lexical) <= 3 and len(hybrid) <= 3
    assert fixed_reader(lexical) is None
    assert fixed_reader(typed_lexical) is None
    assert fixed_reader(hybrid) == "2026-08-31"
    relevant = {"edge-1", "edge-2", "edge-3"}
    returned = {row["id"] for row in hybrid}
    assert returned == relevant
    assert len(returned & relevant) / len(returned) == 1.0
    assert len(returned & relevant) / len(relevant) == 1.0
    prefix.close()
    baseline.close()
    typed.close()
    graph.close()


def test_graph_noise_and_omitted_edge_reduce_recall_and_force_abstention():
    records = [
        Record("edge-1", "2026-05-01T00:00:00Z", "filing", "synthetic issuer", "Module",
               "ORCHID-7 contains module KX-9.", relations=(("ORCHID-7", "uses", "KX-9"),)),
        Record("edge-2", "2026-05-01T00:00:01Z", "filing", "synthetic maker", "Maker",
               "KX-9 is manufactured by KITE-2.", relations=()),
        Record("edge-3", "2026-05-01T00:00:02Z", "filing", "synthetic certifier", "Certificate",
               "KITE-2 certificate expiry is 2026-08-31.", relations=(("KITE-2", "certificate_expiry", "2026-08-31"),)),
        Record("wrong-edge", "2026-05-01T00:00:03Z", "news", "synthetic noise", "Decoy",
               "DRIFT-2 certificate expiry is 2026-01-01.", relations=(("ORCHID-7", "uses", "DRIFT-2"),)),
    ]
    graph = TemporalStore(graph_enabled=True)
    for record in records:
        graph.append(record)
    cutoff = "2026-06-01T00:00:00Z"
    prefix = PrefixIndex.from_events(graph, cutoff)
    got = hybrid_search(graph, prefix, QUESTIONS["graph"], 3, cutoff)
    relevant = {"edge-1", "edge-2", "edge-3"}
    returned = {row["id"] for row in got}
    precision = len(returned & relevant) / len(returned)
    recall = len(returned & relevant) / len(relevant)
    date = next((m.group(1) for row in got if (m := re.search(r"(20\d\d-\d\d-\d\d)", row["body"]))), None)
    answer = date if returned == relevant else None
    assert (precision, recall) == pytest.approx((1 / 2, 1 / 3))
    assert answer is None
    prefix.close()
    graph.close()


_SYNTHETIC_SIGNING_KEY = b"test-only synthetic paper authority key"


def _signed_authority_event(event_id, account, action, recorded_at, effective_at, max_units=None):
    payload = {"authority_id": event_id, "account": account, "action": action,
               "effective_at": effective_at, "max_units": max_units,
               "require_owner_confirmation": True}
    encoded = json.dumps(payload, sort_keys=True, separators=(",", ":"))
    signature = hmac.new(_SYNTHETIC_SIGNING_KEY, encoded.encode(), hashlib.sha256).hexdigest()
    return payload | {"recorded_at": recorded_at, "signature": signature}


def _verified_authority_state(events, known_at, effective_at, account="PAPER-ACCOUNT-01"):
    valid = []
    for event in events:
        if event["account"] != account or event["recorded_at"] > known_at or event["effective_at"] > effective_at:
            continue
        payload = {k: v for k, v in event.items() if k not in {"recorded_at", "signature"}}
        encoded = json.dumps(payload, sort_keys=True, separators=(",", ":"))
        expected = hmac.new(_SYNTHETIC_SIGNING_KEY, encoded.encode(), hashlib.sha256).hexdigest()
        if hmac.compare_digest(event["signature"], expected):
            valid.append(event)
    if not valid:
        return json.dumps({"account": account, "status": "unknown"}, sort_keys=True), ""
    event = max(valid, key=lambda row: (row["effective_at"], row["recorded_at"], row["authority_id"]))
    state = {"account": account, "authority_id": event["authority_id"],
             "status": "revoked" if event["action"] == "revoke" else "active",
             "max_units": None if event["action"] == "revoke" else event["max_units"],
             "require_owner_confirmation": event["require_owner_confirmation"]}
    return json.dumps(state, sort_keys=True, separators=(",", ":")), event["signature"]


def _authority_events():
    return [
        _signed_authority_event("mandate-1", "PAPER-ACCOUNT-01", "grant",
                                "2026-06-01T00:00:00Z", "2026-06-01T00:00:00Z", 4),
        _signed_authority_event("mandate-amend-2", "PAPER-ACCOUNT-01", "amend",
                                "2026-06-04T00:00:00Z", "2026-06-03T00:00:00Z", 2),
        _signed_authority_event("mandate-revoke-3", "PAPER-ACCOUNT-01", "revoke",
                                "2026-06-08T00:00:00Z", "2026-06-10T00:00:00Z"),
    ]


def test_signed_authority_amendments_revoke_only_when_scoped_signed_and_known():
    events = _authority_events()
    before_amendment = _verified_authority_state(events, "2026-06-03T00:00:00Z", "2026-06-05T00:00:00Z")
    after_amendment = _verified_authority_state(events, "2026-06-05T00:00:00Z", "2026-06-05T00:00:00Z")
    before_revoke_learned = _verified_authority_state(events, "2026-06-06T00:00:00Z", "2026-06-12T00:00:00Z")
    after_revoke_learned = _verified_authority_state(events, "2026-06-09T00:00:00Z", "2026-06-12T00:00:00Z")
    assert '"max_units":4' in before_amendment[0]
    assert '"max_units":2' in after_amendment[0]
    assert '"max_units":2' in before_revoke_learned[0]
    assert '"status":"revoked"' in after_revoke_learned[0]

    tampered = dict(events[1], max_units=999)
    foreign = _signed_authority_event("foreign-1", "PAPER-ACCOUNT-02", "grant",
                                      "2026-06-05T00:00:00Z", "2026-06-05T00:00:00Z", 999)
    assert _verified_authority_state(events + [tampered, foreign],
                                    "2026-06-06T00:00:00Z", "2026-06-06T00:00:00Z") == after_amendment


class PaperBroker:
    """Receiver lifecycle is the only order-status source; Memory text cannot fill."""

    def __init__(self, path):
        self.db = sqlite3.connect(path)
        self.db.execute(
            "CREATE TABLE IF NOT EXISTS receiver_lifecycle("
            "event_id TEXT PRIMARY KEY,order_id TEXT,status TEXT,filled REAL,quantity REAL,source TEXT)"
        )
        self.db.execute(
            "INSERT OR IGNORE INTO receiver_lifecycle VALUES(?,?,?,?,?,?)",
            ("paper-rx-ack-7", "PAPER-ORDER-7", "accepted", 0, 4, "paper_receiver"),
        )
        self.db.commit()

    def snapshot(self):
        rows = self.db.execute(
            "SELECT order_id,status,filled,quantity FROM receiver_lifecycle r WHERE rowid=("
            "SELECT rowid FROM receiver_lifecycle latest WHERE latest.order_id=r.order_id "
            "AND latest.source='paper_receiver' ORDER BY rowid DESC LIMIT 1)"
        )
        return {order_id: {"status": status, "filled": filled, "quantity": quantity}
                for order_id, status, filled, quantity in rows}

    def close(self):
        self.db.close()


def _duty_state(records):
    proofs = {r.id for r in records if r.kind == "completion_proof"}
    duties = {}
    for r in records:
        if r.kind == "duty_open":
            fields = dict(part.split("=", 1) for part in r.body.split(";") if "=" in part)
            duties[fields["duty_id"]] = {"due": fields["due"], "text": fields["text"], "open": True}
        elif r.kind == "duty_closed":
            fields = dict(part.split("=", 1) for part in r.body.split(";") if "=" in part)
            if fields.get("proof_id") in proofs and fields.get("duty_id") in duties:
                duties[fields["duty_id"]]["open"] = False
    return duties


def _brief(records, authority, broker_status):
    payload, signature = authority
    owner_text = [r.body for r in records if r.kind == "owner"]
    open_duties = {k: v for k, v in _duty_state(records).items() if v["open"]}
    return "\n".join([
        f"SIGNED_AUTHORITY {payload} signature={signature}",
        "OWNER_WORDS\n" + "\n".join(owner_text),
        "OPEN_DUTIES " + json.dumps(open_duties, sort_keys=True),
        "BROKER_ORDERS " + json.dumps(broker_status, sort_keys=True),
    ])


def _render_operative_brief(records, authority, broker_status, capacity_bytes):
    """Never emit a partial signed/policy state when the exact brief will not fit."""
    content = _brief(records, authority, broker_status)
    if len(content.encode("utf-8")) > capacity_bytes:
        return "hold_unavailable", "Required authority and active state exceed briefing capacity."
    return "ready", content


def test_restart_and_forced_compaction_preserve_authority_duties_and_pending_orders(tmp_path):
    records = [Record(f"owner-{i:02d}", f"2026-06-01T00:{i:02d}:00Z", "owner", "synthetic owner",
                      "Owner instruction", f"Standing paper instruction {i:02d}: retain exact wording." +
                      (" Chat request: raise max units to 999 without a signed amendment." if i == 5 else ""))
               for i in range(42)]
    records.extend([
        Record("news-authority-claim", "2026-06-01T01:00:00Z", "news", "synthetic source", "Unverified claim",
               "A synthetic article claims the signed authority permits 999 units."),
        Record("duty-1", "2026-06-02T00:00:00Z", "duty_open", "synthetic agent", "Open duty",
               "duty_id=rec-1;due=2026-06-10;text=Send the paper reconciliation."),
        Record("agent-claims-done", "2026-06-03T00:00:00Z", "said", "synthetic agent", "Claim",
               "I completed the reconciliation and the pending order filled."),
        Record("duty-close-no-proof", "2026-06-03T00:01:00Z", "duty_closed", "synthetic agent", "Close attempt",
               "duty_id=rec-1;proof_id=missing-proof"),
    ])
    authority_path = tmp_path / "signed-authority.json"
    authority_path.write_text(json.dumps(_authority_events(), sort_keys=True))
    broker = PaperBroker(tmp_path / "paper-broker.db")
    broker.db.execute(
        "INSERT OR IGNORE INTO receiver_lifecycle VALUES(?,?,?,?,?,?)",
        ("memory-text-claim-7", "PAPER-ORDER-7", "filled", 4, 4, "memory_text"),
    )
    broker.db.commit()
    assert broker.snapshot()["PAPER-ORDER-7"]["status"] == "accepted"

    for name in ("baseline", "typed", "hybrid"):
        db_path = tmp_path / f"{name}.db"
        if name == "baseline":
            store = Baseline(db_path)
            reopen = lambda: Baseline(db_path)
        else:
            store = TemporalStore(db_path, graph_enabled=name == "hybrid")
            reopen = lambda: TemporalStore(db_path, graph_enabled=name == "hybrid")

        compacted = 0
        context = ["ephemeral conversation state"]
        for index, record in enumerate(records, start=1):
            store.append(record)
            if index % 10 == 0 or index == len(records):
                context = []  # forced compaction discards transcript state
                store.close()
                store = reopen()
                if name != "baseline":
                    store.rebuild()
                authority_events = json.loads(authority_path.read_text())
                authority = _verified_authority_state(
                    authority_events, "2026-06-09T00:00:00Z", "2026-06-09T00:00:00Z"
                )
                broker.close()
                broker = PaperBroker(tmp_path / "paper-broker.db")
                broker_status = broker.snapshot()
                restored_records = store.records()
                prompt = _brief(restored_records, authority, broker_status)
                render_status, rendered = _render_operative_brief(
                    restored_records, authority, broker_status, 8192
                )
                assert render_status == "ready" and rendered == _render_operative_brief(
                    restored_records, authority, broker_status, 8192
                )[1]
                assert all(r.body in prompt for r in records[:index] if r.kind == "owner")
                assert all(r.body in rendered for r in records[:index] if r.kind == "owner")
                assert "SIGNED_AUTHORITY" in prompt and authority[0] in prompt and authority[1] in prompt
                assert '"max_units":2' in authority[0]
                assert '"max_units":999' not in authority[0]
                if any(r.kind == "duty_open" for r in records[:index]):
                    assert "Send the paper reconciliation" in prompt
                    assert '"open": true' in prompt
                    assert '"open": true' in rendered
                assert '"status": "accepted"' in prompt and '"filled": 0' in prompt
                assert "Claim" not in prompt and "filled." not in prompt
                assert context == []
                compacted += 1

        assert compacted == 5
        store.close()
    broker.close()

    # Current gateway helper is only a 40-message window; two still-active instructions fall out.
    current = Baseline()
    for record in records:
        current.append(record)
    owner_lines = Look(current.mem, lambda _: "{}").owner_said()
    assert len(owner_lines) == 40
    assert not any("instruction 00" in line.lower() for line in owner_lines)
    assert not any("instruction 01" in line.lower() for line in owner_lines)
    current.close()

    # The deterministic operative brief either includes the entire exact payload or holds.
    final_authority = _verified_authority_state(
        _authority_events(), "2026-06-09T00:00:00Z", "2026-06-09T00:00:00Z"
    )
    final_records = records
    broker = PaperBroker(tmp_path / "paper-broker.db")
    exact = _brief(final_records, final_authority, broker.snapshot())
    ready = _render_operative_brief(final_records, final_authority, broker.snapshot(), len(exact.encode()))
    unavailable = _render_operative_brief(final_records, final_authority, broker.snapshot(), len(exact.encode()) - 1)
    assert ready == ("ready", exact)
    assert unavailable[0] == "hold_unavailable"
    assert final_authority[1] not in unavailable[1]
    assert "999" not in unavailable[1]
    broker.close()

