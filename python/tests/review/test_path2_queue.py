from copy import deepcopy
import importlib.util
from pathlib import Path

import pytest

path = Path(__file__).resolve().parents[3] / "scripts/path2_queue.py"
spec = importlib.util.spec_from_file_location("path2_queue", path)
queue_module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(queue_module)


def task(slug, state, deps=()):
    result = {"id": slug, "state": state, "owner": "worker", "summary": slug, "depends_on": list(deps)}
    if state == "done":
        result["evidence"] = ["tests passed"]
    return result


def queue(*tasks):
    return {"schema_version": 1, "baseline": "a" * 40, "tasks": list(tasks)}


def test_running_is_never_assumed_or_redispatched_and_completion_releases_dependency():
    ledger = queue(task("export", "running"), task("review", "queued", ["export"]),
                   task("unseen", "waiting"), task("rubric", "queued"))
    stale = queue_module.inspect_queue(ledger)
    assert stale == {"ready": ["rubric"], "blocked": ["review", "unseen"],
                     "active": [], "reconcile": ["export"], "done": []}
    assert queue_module.inspect_queue(ledger, ["export"])["active"] == ["export"]
    ledger["tasks"][0] = task("export", "done")
    assert queue_module.inspect_queue(ledger)["ready"] == ["review", "rubric"]
    with pytest.raises(ValueError, match="observed"):
        queue_module.inspect_queue(ledger, ["export"])


@pytest.mark.parametrize("ledger, error", [
    (queue(task("a", "queued", ["b"]), task("b", "queued", ["a"])), "cycle"),
    (queue(task("a", "queued", ["missing"])), "unknown prerequisite"),
    (queue(task("a", "queued"), task("a", "queued")), "unique"),
    (queue(task("a", "queued"), task("b", "running", ["a"])), "before its prerequisites"),
])
def test_invalid_ledgers_fail_closed(ledger, error):
    with pytest.raises(ValueError, match=error):
        queue_module.inspect_queue(ledger)


def test_done_row_needs_evidence():
    ledger = queue(task("export", "done"))
    changed = deepcopy(ledger)
    del changed["tasks"][0]["evidence"]
    with pytest.raises(ValueError, match="completion requires evidence"):
        queue_module.inspect_queue(changed)
