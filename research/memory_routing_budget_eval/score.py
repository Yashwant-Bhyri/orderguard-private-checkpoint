"""Offline scoring only; never imported by the candidate."""
from collections import Counter, defaultdict
import argparse
import hashlib
import json
from pathlib import Path
from retrieve import ARMS, CAP, read, wire


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def score(data, packets):
    qmap = {q["query_id"]: q for q in read(data/"reader/queries.jsonl")}
    docs = {d["doc_id"]: d for d in read(data/"reader/documents.jsonl")}
    gold = {g["query_id"]: g for g in read(data/"scorer/answers.jsonl")}
    meta = json.loads((data/"scorer/manifest.json").read_bytes())
    assert set(qmap) == set(gold)
    for key, path in [("documents", "reader/documents"), ("queries", "reader/queries"),
                      ("answers", "scorer/answers")]:
        assert sha((data/(path+".jsonl")).read_bytes()) == meta["sha256"][key]
    arms = {}
    pair = defaultdict(dict)
    for arm in ARMS:
        total, strata, seen, lengths = Counter(), defaultdict(Counter), set(), []
        packetpath = packets/(arm+".jsonl")
        with packetpath.open("rb") as f:
            for raw in f:
                packet = json.loads(raw)
                qid = packet["query_id"]
                q, g = qmap[qid], gold[qid]
                assert qid not in seen and raw == wire(packet) and len(raw) <= CAP
                seen.add(qid)
                assert packet["disposition"] == "WITHHOLD_ANSWER"
                ds = {d["doc_id"]: d for d in packet["documents"]}
                assert len(ds) == len(packet["documents"])
                assert all(d == docs[k] for k, d in ds.items())
                def has(span):
                    if span["doc_id"] not in ds:
                        return False
                    src = ds[span["doc_id"]]["text"].encode()
                    a, b = span["start_utf8"], span["end_utf8"]
                    assert 0 <= a < b <= len(src) and sha(src[a:b]) == span["span_sha256"]
                    return True
                req = g["required_spans"]
                hits = sum(map(has, req))
                complete = hits == len(req)
                missing = g["outcome"] == "abstain"
                counts = Counter(queries=1, required_spans=len(req), covered_spans=hits,
                                 complete_cases=int(complete), answerable=int(not missing),
                                 complete_answerable=int(not missing and complete),
                                 answerable_withheld=int(not missing), missing_withheld=int(missing),
                                 missing_withheld_with_withdrawal=int(missing and complete),
                                 empty_packets=int(not ds), documents=len(ds),
                                 wrong_scope_docs=sum(d["scope"] != q["scope"] for d in ds.values()),
                                 wrong_subject_docs=sum(d["subject"] != q["subject"] for d in ds.values()),
                                 future_docs=sum(d["recorded_at"] > q["known_through"] for d in ds.values()))
                for reason in ("foreign_scope", "future", "superseded"):
                    counts["forbidden_present_"+reason] = sum(has(s) for s in g["forbidden_as_current"] if s["reason"] == reason)
                total.update(counts)
                strata[g["stratum"]].update(counts)
                pair[qid][arm] = complete
                lengths.append(len(raw))
        assert seen == set(qmap)
        arms[arm] = dict(totals=dict(total), by_stratum=dict(sorted(strata.items())),
                         wire_bytes=dict(min=min(lengths), max=max(lengths), total=sum(lengths)),
                         packets_sha256=sha(packetpath.read_bytes()))
    cross = Counter("both" if o["lexical"] and o["scoped"] else "lexical_only" if o["lexical"]
                    else "scoped_only" if o["scoped"] else "neither" for o in pair.values())
    return dict(schema="orderguard.public-routing-evaluation/v1", budget_including_lf=CAP,
                source_hashes=meta["sha256"], strata=meta["queries_by_stratum"],
                arms=arms, paired_complete_cases=cross,
                graph_150="not evaluable: no independently declared decision roots, bindings or revision edges")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("data", type=Path)
    p.add_argument("packets", type=Path)
    a = p.parse_args()
    print(json.dumps(score(a.data, a.packets), sort_keys=True, indent=2))
