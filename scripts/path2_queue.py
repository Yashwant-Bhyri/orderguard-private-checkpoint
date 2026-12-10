#!/usr/bin/env python3
"""Validate the Path 2 handoff and list eligible work; never dispatch an agent."""
from __future__ import annotations

import argparse
from graphlib import CycleError, TopologicalSorter
import json
from pathlib import Path
import re

STATES = {"queued", "running", "waiting", "done"}


def inspect_queue(queue, confirmed_active=()):
    if queue.get("schema_version") != 1:
        raise ValueError("unsupported queue schema")
    baseline = queue.get("baseline")
    if not isinstance(baseline, str) or not re.fullmatch(r"[a-f0-9]{40}", baseline):
        raise ValueError("a full Git baseline SHA is required")
    if not isinstance(queue.get("tasks"), list):
        raise ValueError("tasks must be a list")

    rows = {}
    for task in queue["tasks"]:
        if not isinstance(task, dict):
            raise ValueError("tasks must be objects")
        key = task.get("id")
        if not isinstance(key, str) or not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", key) or key in rows:
            raise ValueError("task IDs must be unique slugs")
        if task.get("state") not in STATES:
            raise ValueError(f"{key}: invalid state")
        for field in ("owner", "summary"):
            if not isinstance(task.get(field), str) or not task[field].strip():
                raise ValueError(f"{key}: missing {field}")
        deps = task.get("depends_on")
        if not isinstance(deps, list) or any(not isinstance(dep, str) for dep in deps) or len(set(deps)) != len(deps):
            raise ValueError(f"{key}: invalid dependencies")
        evidence = task.get("evidence", [])
        if not isinstance(evidence, list) or any(not isinstance(item, str) or not item.strip() for item in evidence):
            raise ValueError(f"{key}: invalid evidence")
        if task["state"] == "done" and not evidence:
            raise ValueError(f"{key}: completion requires evidence")
        rows[key] = task

    graph = {k: row["depends_on"] for k, row in rows.items()}
    for k, deps in graph.items():
        if any(dep not in rows for dep in deps):
            raise ValueError(f"{k}: unknown prerequisite")
    try:
        list(TopologicalSorter(graph).static_order())
    except CycleError as exc:
        raise ValueError("work queue has a dependency cycle") from exc

    active = set(confirmed_active)
    if any(k not in rows or rows[k]["state"] != "running" for k in active):
        raise ValueError("observed running tasks must match current running rows")
    out = {"ready": [], "blocked": [], "active": [], "reconcile": [], "done": []}
    for key, row in rows.items():
        outstanding = [dep for dep in graph[key] if rows[dep]["state"] != "done"]
        state = row["state"]
        if state in {"running", "done"} and outstanding:
            raise ValueError(f"{key}: started before its prerequisites finished")
        if state == "done":
            out["done"].append(key)
        elif state == "running":
            # A stale Git claim is not a heartbeat or a free slot.
            out["active" if key in active else "reconcile"].append(key)
        elif state == "waiting" or outstanding:
            out["blocked"].append(key)
        else:
            out["ready"].append(key)
    return out


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("queue", nargs="?", type=Path, default=Path("worker-notes/QUEUE.json"))
    parser.add_argument("--active", action="append", default=[], metavar="TASK_ID",
                        help="task with an agent observed running in this session; repeat as needed")
    args = parser.parse_args(argv)
    try:
        queue = json.loads(args.queue.read_text(encoding="utf-8"))
        if not isinstance(queue, dict):
            raise ValueError("queue must be an object")
        result = inspect_queue(queue, args.active)
    except (OSError, TypeError, ValueError) as exc:
        parser.exit(2, f"path2 queue: {exc}\n")
    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
