"""Reader-only candidate: no generator, scorer, graph or label dependencies."""
from bisect import bisect_right
from collections import Counter, defaultdict
import argparse
import json
import math
from pathlib import Path
import re


CAP = 1280
ARMS = ("lexical", "scoped")
TOKENS = re.compile(r"[^\W_]+(?:-[^\W_]+)*", re.UNICODE)


def wire(value):
    return (json.dumps(value, ensure_ascii=False, allow_nan=False, sort_keys=True,
                       separators=(",", ":")) + "\n").encode("utf-8")


def read(path):
    with path.open("rb") as f:
        for line in f:
            yield json.loads(line)


def terms(s):
    return set(TOKENS.findall(s.casefold()))


class Reader:
    def __init__(self, docs):
        self.docs = sorted(docs, key=lambda d: d["recorded_at"])
        self.cuts = [d["recorded_at"] for d in self.docs]
        self.post = defaultdict(list)
        for i, doc in enumerate(self.docs):
            for token in terms(doc["text"]):
                self.post[token].append(i)
        self.sizes = [len(wire(d))-1 for d in self.docs]

    def rank(self, query):
        # The metadata condition is never applied via query-string or gold matching.
        n = bisect_right(self.cuts, query["known_through"])
        scores = Counter()
        for term in sorted(terms(query["question"])):
            indices = self.post.get(term, ())
            df = bisect_right(indices, n-1)
            weight = math.log(1+(n-df+.5)/(df+.5))
            for i in indices:
                scores[i] += weight
        return sorted(scores, key=lambda i: (-scores[i], self.cuts[i], self.docs[i]["doc_id"]))

    def packet(self, query, ranking, arm, cap=CAP):
        if arm not in ARMS:
            raise ValueError("unknown arm")
        packet = dict(query_id=query["query_id"], disposition="WITHHOLD_ANSWER",
                      documents=[])
        remaining = cap-len(wire(packet))
        if remaining < 0:
            raise ValueError("budget cannot encode even an empty evidence packet")
        # Documents remain identifiable in their original scopes, even in the unsafe control.
        for i in ranking:
            d = self.docs[i]
            if arm == "scoped" and (d["scope"] != query["scope"] or d["subject"] != query["subject"]
                                    or d["recorded_at"] > query["known_through"]):
                continue
            added = self.sizes[i] + bool(packet["documents"])
            if added <= remaining:
                packet["documents"].append(d)
                remaining -= added
        raw = wire(packet)
        if len(raw) > cap:
            raise RuntimeError("exceeded wire budget")
        return raw


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("reader", type=Path)
    p.add_argument("out", type=Path, help="must not exist")
    a = p.parse_args()
    rd = Reader(read(a.reader/"documents.jsonl"))
    a.out.mkdir()
    with (a.out/"lexical.jsonl").open("xb") as x, (a.out/"scoped.jsonl").open("xb") as y:
        for q in read(a.reader/"queries.jsonl"):
            ranking = rd.rank(q)
            for arm, out in zip(ARMS, (x, y)):
                out.write(rd.packet(q, ranking, arm))
