"""Out-of-band stock observer of this disposable enrolled book (not a pickup or an operator decision)."""
import json,sys
from pathlib import Path
from ..memory_book_shards import registry,entrypoints
from ..memory_native_tool import server

def observe(path):
    p=json.loads(path.read_bytes())
    layout=registry.load_layout(path.parent/p["layout_path"],p["layout_sha256"])
    binding=registry.resolve(layout,p["shard"])
    pub,digest=server.load_publication_record(binding.publication_path,binding.enrollment)
    with server.ReadOnlyStore(binding.db_path) as store,store._transaction():
        seq,head=store._last(binding.enrollment.scope)
    actual=entrypoints.read_shard(layout,p["shard"])
    return {"status":actual["status"],"packet_present":actual["packet"] is not None,"published_seq":pub.committed_seq,
            "published_head":pub.head_sha256,"pointer_sha256":digest,"writer_seq":seq,"writer_head":head,
            "receipt_sha256":actual["packet"]["receipt_sha256"] if actual["packet"] is not None else None}

if __name__=="__main__": print(json.dumps(observe(Path(sys.argv[1])),sort_keys=True))
