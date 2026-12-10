"""One functional contract demonstration; no 150-case answer key or inferred authority."""
import hashlib
import json
from pathlib import Path
import sys
import tempfile
from retrieve import CAP, Reader, wire

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent/"decision_memory_routes"))
from routes import Request, Scope, Store


def run():
    raw = (HERE/"fictional_producer.json").read_bytes()
    fixture = json.loads(raw)
    scope = Scope(*fixture["scope"])
    events = fixture["events"]
    rows = [dict(doc_id=e["id"], recorded_at=i, subject=fixture["subject"],
                 scope=scope.book, text=e["text"]) for i, e in enumerate(events, 1)]
    # Lexical control sees the identical actual documents and enrolled scope/time,
    # but deliberately not the producer's revision identities or named references.
    reader = Reader(rows)
    observations = []
    with tempfile.TemporaryDirectory() as t, Store(Path(t)/"ledger.sqlite") as store:
        refs = {}
        for e in events:
            refs[e["id"]] = store.append(scope, e["id"], e["key"], e["text"],
                                         supersedes=refs[e["supersedes"]] if "supersedes" in e else None,
                                         requires=tuple(refs[k] for k in e.get("requires", ())))
        for i, expected_ids in [(5, ["paper-900","slip-302"]), (6, []),
                                (7, ["paper-788","slip-810"])]:
            cut = store.capture(scope, fixture["effective_tick"], i)
            q = dict(query_id="review", scope=scope.book, subject=fixture["subject"],
                     known_through=i, question=fixture["question"])
            lexical = reader.packet(q, reader.rank(q), "scoped")
            packet = store.route(Request(cut, (fixture["decision_root"],), q["question"],
                                         byte_budget=CAP-1, optional_limit=1))
            typed = wire(packet)
            assert len(typed) <= CAP and len(lexical) <= CAP and not packet["authorizes_action"]
            assert [rows[s["seq"]-1]["doc_id"] for s in packet["required"]] == expected_ids
            for item in packet["required"]:
                doc = rows[item["seq"]-1]["text"].encode()
                assert item["quote"].encode() == doc[item["start"]:item["end"]]
                assert hashlib.sha256(doc).hexdigest() == item["source_sha256"]
            if i == 6:
                assert packet["status"] == "REQUIRED_UNAVAILABLE" and not packet["optional"]
                assert packet["reason"] == "SUPERSEDED_REQUIRED_DEPENDENCY"
            else:
                assert packet["status"] == "RESOLVED"
            lexical_ids = [d["doc_id"] for d in json.loads(lexical)["documents"]]
            assert not set(expected_ids).intersection(lexical_ids)
            observations.append(dict(cut=i, status=packet["status"], reason=packet.get("reason"),
                                     lexical_candidate_ids=lexical_ids, graph_required_ids=expected_ids,
                                     lexical_wire_bytes=len(lexical), graph_wire_bytes=len(typed),
                                     graph_wire_sha256=hashlib.sha256(typed).hexdigest()))
    return dict(fictional_source_sha256=hashlib.sha256(raw).hexdigest(), checks=observations)


if __name__ == "__main__":
    print(json.dumps(run(), sort_keys=True, indent=2))
