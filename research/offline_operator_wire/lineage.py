"""Read-only lineage witness for one enrolled offline synthetic book."""
import json
from pathlib import Path
import sys


def observed_prefix(store, routes, scope, tick, publisher):
    cut_seq, tail = store._last(scope)
    rows = store._prefix(routes.Cut(scope, cut_seq, tick, tail))
    sequence = publisher.committed_seq
    if not 1 <= sequence <= len(rows) or rows[sequence - 1]["head"] != publisher.head_sha256:
        raise ValueError("published head is not in the verified prefix")
    return cut_seq, tail


def observe(path):
    from research.memory_book_shards import registry, entrypoints
    from research.memory_native_tool import server

    p = json.loads(path.read_bytes())
    layout = registry.load_layout(path.parent / p["layout_path"], p["layout_sha256"])
    binding = registry.resolve(layout, p["shard"])
    enrolled = binding.enrollment
    validator = registry.snapshot_validator(layout, binding)
    published, digest = server.load_publication_record(binding.publication_path, enrolled)
    with server.ReadOnlyStore(binding.db_path) as store, store._transaction():
        if not validator(store):
            raise ValueError("shard snapshot is not enrolled")
        seq, head = observed_prefix(store, server.routes, enrolled.scope, enrolled.effective_tick, published)
    actual = entrypoints.read_shard(layout, p["shard"])
    packet = actual["packet"]
    return {"status":actual["status"], "packet_present": packet is not None,
            "writer_seq":seq, "writer_head":head, "published_seq":published.committed_seq,
            "published_head":published.head_sha256, "pointer_sha256":digest,
            "receipt_sha256":packet["receipt_sha256"] if packet is not None else None,
            "effective_tick":enrolled.effective_tick, "verified_prefix":True}


if __name__ == "__main__":
    print(json.dumps(observe(Path(sys.argv[1])), sort_keys=True))
