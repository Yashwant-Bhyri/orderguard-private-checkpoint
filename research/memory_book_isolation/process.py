"""Real independent publisher/writer entry points for the disposable two-book journey."""

from dataclasses import asdict
import json
from pathlib import Path
import sys

from ..memory_book_shards.entrypoints import publish_shard
from ..memory_book_shards.registry import load_layout, resolve
from ..memory_native_tool.server import Frontier
from ..memory_publication_race.process import receive, send
from ..memory_publication_race.runner import ROOT, append, frontier, writer


def books(t):
    return load_layout(Path(t["layout"]), t["layout_sha256"])


def change_and_rebind(service, scope, ceiling):
    append(service, scope, "note-v2", "load-ceiling", "revision",
           f"Café dispatch: ceiling {ceiling} loads.", target="note-v1")
    append(service, scope, "review-v2", ROOT, "decision",
           "Revised load review.", target="review-v1", requires=("note-v2",))


def book_publish(t):
    def barrier():
        send({"event": "before_replace", "book": t["shard"]})
        receive("replace")

    result = publish_shard(books(t), t["shard"], Frontier(**t["target"]),
                           expected_previous_sha256=t["previous"], initialize=t["previous"] is None,
                           before_replace=barrier if t["pause"] else None)
    send({"event": "publisher_result", **asdict(result)})
    return 0


def advance_independent(t):
    layout = books(t)
    binding = resolve(layout, t["shard"])
    scope = binding.enrollment.scope
    if asdict(scope) != t["scope"]:
        raise RuntimeError("wrong shard bound to the authoring worker")
    with writer(binding.db_path, scope) as service:
        change_and_rebind(service, scope, 70)
        committed = frontier(service, scope)
    if committed != t["target"]:
        raise RuntimeError("typed writer did not reach the separately planned book head")
    send({"event": "book_committed", **committed})
    result = publish_shard(layout, t["shard"], Frontier(**committed),
                           expected_previous_sha256=t["previous"])
    send({"event": "publisher_result", **asdict(result)})
    return 0


if __name__ == "__main__":
    fn = {"publisher": book_publish, "advance": advance_independent}[sys.argv[1]]
    raise SystemExit(fn(json.loads(sys.argv[2])))
