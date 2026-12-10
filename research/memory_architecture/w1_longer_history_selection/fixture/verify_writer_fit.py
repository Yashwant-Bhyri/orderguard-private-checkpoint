"""Validate only actual Memory writer compatibility; no timing, selection or certification."""
import argparse
from contextlib import closing
import json
from pathlib import Path
import tempfile

from orderguard_memory.store import Memory
from orderguard_memory.evidence_bundle import MAX_SNAPSHOT, MAX_VERSIONS, MAX_DOCUMENT, MAX_SPAN, MAX_DEPS


def check(root):
    catalogs = json.loads((root / "catalogs.json").read_bytes())
    with tempfile.TemporaryDirectory(prefix="og-scale-writer-fit-") as t:
        for tier in (1, 4, 12):
            rows = [json.loads(x) for x in (root / f"occurrences-{tier}x.jsonl").read_bytes().splitlines()]
            for book, catalog in catalogs.items():
                relevant = [x for x in rows if x["scope"] == catalog["scope"]]
                fit = Path(t) / f"{tier}-{book}.sqlite"
                mem = Memory(fit)
                body = json.dumps(catalog, sort_keys=True, ensure_ascii=False, separators=(",", ":"))
                with closing(mem.db):
                    for row in relevant:
                        mem.add(row["id"], row["seen_at"], row["kind"], row["scope"], row["title"], row["body"])
                    mem.add("catalog", "2042-12-31T00:00:00Z", "memory-evidence-catalog-v1", catalog["scope"], "catalog", body)
                    assert mem.verify()
                    assert mem.db.execute("select count(*) from log").fetchone()[0] == len(relevant) + 1
                assert len(body.encode()) <= MAX_DOCUMENT and len(catalog["revisions"]) <= MAX_VERSIONS
                assert all(r["pointer"]["end"] - r["pointer"]["start"] <= MAX_SPAN
                           and len(r["deps"]) <= MAX_DEPS for r in catalog["revisions"])
                assert 0 < fit.stat().st_size <= MAX_SNAPSHOT and fit.read_bytes()[18:20] == b"\x01\x01"
                assert all(not Path(str(fit) + s).exists() for s in ("-wal", "-shm", "-journal"))
                print(f"{tier}x {book}: {len(relevant)} occurrences + 1 catalog, "
                      f"{len(catalog['revisions'])} revisions, {len(body.encode())} catalog bytes, "
                      f"{fit.stat().st_size} SQLite bytes")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("generated", type=Path)
    args = p.parse_args()
    check(args.generated)
